from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import logging
import os
import pickle

from app.search.hybrid_search import HybridSearch
from app.search.bm25_index import BM25Index
from app.search.vector_search import VectorSearch
from app.search.relevance_detector import RelevanceDetector
from app.ranking.popularity_ranker import PopularityRanker
from app.ranking.final_ranker import FinalRanker
from app.ranking.reranker import Reranker
from app.rag.product_recommender import ProductRecommender
from app.ingestion.crawler_trigger import CrawlerTrigger
from app.ingestion.data_cleaner import DataCleaner
from app.ingestion.document_builder import DocumentBuilder
from app.indexing.embedder import Embedder
from app.indexing.qdrant_manager import QdrantManager

logger = logging.getLogger(__name__)

app = FastAPI(title="Shopee Smart Search API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global instances (initialized on startup)
hybrid_search = None
popularity_ranker = None
final_ranker = None
reranker = None
recommender = None
relevance_detector = None
crawler_trigger = None


class SearchRequest(BaseModel):
    query: str
    top_k: Optional[int] = 10


class SearchResponse(BaseModel):
    query: str
    summary: str
    products: List[dict]


@app.on_event("startup")
async def startup_event():
    """Initialize search components on startup"""
    global hybrid_search, popularity_ranker, final_ranker, reranker, recommender, relevance_detector, crawler_trigger
    
    logger.info("Initializing search components...")
    
    try:
        # Initialize BM25 index (load from disk if exists)
        bm25_index_path = os.getenv("BM25_INDEX_PATH", "data/bm25_index.pkl")
        if os.path.exists(bm25_index_path):
            with open(bm25_index_path, 'rb') as f:
                bm25_index = pickle.load(f)
            logger.info(f"BM25 index loaded from {bm25_index_path}")
        else:
            logger.warning(f"BM25 index not found at {bm25_index_path}, using empty index")
            bm25_index = BM25Index()
        
        # Initialize vector search
        vector_search = VectorSearch(
            qdrant_url=os.getenv("QDRANT_URL", "http://localhost:6333"),
            collection_name=os.getenv("QDRANT_COLLECTION", "products")
        )
        
        # Initialize hybrid search
        hybrid_search = HybridSearch(bm25_index, vector_search)
        
        # Initialize rankers
        popularity_ranker = PopularityRanker()
        final_ranker = FinalRanker()
        reranker = Reranker()
        
        # Initialize recommender
        recommender = ProductRecommender(
            api_key=os.getenv("OPENAI_API_KEY"),
            model=os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")
        )
        
        # Initialize relevance detector
        relevance_detector = RelevanceDetector(min_relevance_ratio=0.3, min_avg_score=0.6)
        
        # Initialize crawler trigger
        crawler_trigger = CrawlerTrigger(crawler_path="Shopee_Crawler/main.py")
        
        logger.info("Search components initialized successfully")
        
    except Exception as e:
        logger.error(f"Error initializing search components: {e}")
        raise


async def reindex_new_data():
    """Re-index new data after crawling"""
    global hybrid_search
    
    try:
        logger.info("Re-indexing new data...")
        
        # Load new data from CSV
        data_path = "Shopee_Crawler/data/pdp_detail.csv"
        if not os.path.exists(data_path):
            logger.error(f"Data file not found: {data_path}")
            return False
        
        import pandas as pd
        df = pd.read_csv(data_path)
        logger.info(f"Loaded {len(df)} products from CSV")
        
        # Clean data
        cleaner = DataCleaner()
        df_cleaned = cleaner.clean(df)
        logger.info(f"Cleaned to {len(df_cleaned)} products")
        
        # Build documents
        builder = DocumentBuilder()
        documents = builder.build_documents(df_cleaned)
        
        # Embed documents
        embedder = Embedder(model_name="BAAI/bge-m3")
        embeddings = embedder.embed_batch([doc['text'] for doc in documents])
        
        # Index to Qdrant
        qdrant_manager = QdrantManager(
            url=os.getenv("QDRANT_URL", "http://localhost:6333"),
            collection_name=os.getenv("QDRANT_COLLECTION", "products")
        )
        
        # Delete old collection and create new one
        qdrant_manager.delete_collection()
        qdrant_manager.create_collection(vector_size=embedder.get_dimension())
        
        # Index documents
        qdrant_manager.index_documents(documents, embeddings)
        logger.info("Indexed documents to Qdrant")
        
        # Rebuild BM25 index
        bm25_index = BM25Index()
        bm25_index.build_index([doc['text'] for doc in documents])
        
        # Save BM25 index
        bm25_index_path = os.getenv("BM25_INDEX_PATH", "data/bm25_index.pkl")
        with open(bm25_index_path, 'wb') as f:
            pickle.dump(bm25_index, f)
        logger.info(f"BM25 index saved to {bm25_index_path}")
        
        # Re-initialize hybrid search with new index
        vector_search = VectorSearch(
            qdrant_url=os.getenv("QDRANT_URL", "http://localhost:6333"),
            collection_name=os.getenv("QDRANT_COLLECTION", "products")
        )
        hybrid_search = HybridSearch(bm25_index, vector_search)
        
        logger.info("Re-indexing completed successfully")
        return True
        
    except Exception as e:
        logger.error(f"Error during re-indexing: {e}")
        return False


@app.post("/search", response_model=SearchResponse)
async def search(request: SearchRequest):
    """
    Search for products using hybrid RAG approach
    
    Args:
        request: Search request with query and top_k
        
    Returns:
        Search response with summary and products
    """
    try:
        logger.info(f"Search request: query='{request.query}', top_k={request.top_k}")
        
        # Step 1: Hybrid search (BM25 + Vector)
        hybrid_results = hybrid_search.search(request.query, top_k=50)
        logger.info(f"Hybrid search returned {len(hybrid_results)} results")
        
        # Check if results are relevant, if not trigger crawler
        logger.info("Running relevance check...")
        should_trigger = relevance_detector.should_crawl(request.query, hybrid_results)
        logger.info(f"Relevance check result: should_trigger={should_trigger}")
        
        # Note: Auto-crawl disabled for Docker environment (browser automation not supported)
        # To enable: Configure crawler to work without browser or use headless browser setup
        if should_trigger:
            logger.warning("Results not relevant, but auto-crawl is disabled in Docker environment")
            logger.warning("To enable auto-crawl, run crawler manually: python Shopee_Crawler/main.py")
            # Uncomment below to enable auto-crawl (requires browser setup)
            # logger.info("Results not relevant, triggering crawler...")
            # crawl_success = crawler_trigger.trigger_auto_find_crawl(request.query)
            # if crawl_success:
            #     logger.info("Crawl successful, re-indexing data...")
            #     reindex_success = await reindex_new_data()
            #     if reindex_success:
            #         logger.info("Re-indexing successful, re-running search...")
            #         hybrid_results = hybrid_search.search(request.query, top_k=50)
            #         logger.info(f"Re-search returned {len(hybrid_results)} results")
            #     else:
            #         logger.warning("Re-indexing failed, using old results")
            # else:
            #     logger.warning("Crawl failed, using old results")
        
        if not hybrid_results:
            return SearchResponse(
                query=request.query,
                summary=f"Không tìm thấy sản phẩm phù hợp cho '{request.query}'.",
                products=[]
            )
        
        # Step 2: Popularity ranking
        ranked_by_popularity = popularity_ranker.rank(hybrid_results)
        
        # Step 3: Final ranking (retrieval + popularity)
        final_ranked = final_ranker.rank(ranked_by_popularity)
        
        # Step 4: Take top 20 for reranking
        top_20 = final_ranked[:20]
        
        # Step 5: Rerank
        reranked = reranker.rerank(request.query, top_20, top_k=10)
        
        # Step 6: Generate AI summary
        summary = recommender.generate_summary(request.query, reranked)
        
        # Format products for response
        formatted_products = []
        for product in reranked:
            metadata = product.get('metadata', {})
            formatted_products.append({
                'itemid': metadata.get('itemid'),
                'shopid': metadata.get('shopid'),
                'name': metadata.get('name'),
                'image_url': metadata.get('image_url'),
                'price': metadata.get('price'),
                'rating': metadata.get('rating'),
                'sold': metadata.get('sold'),
                'score': product.get('rerank_score', 0)
            })
        
        return SearchResponse(
            query=request.query,
            summary=summary,
            products=formatted_products
        )
        
    except Exception as e:
        logger.error(f"Error during search: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "components_initialized": hybrid_search is not None}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
