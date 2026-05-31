import os
import sys
import logging
import pickle

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.ingestion.data_cleaner import DataCleaner
from app.ingestion.document_builder import DocumentBuilder
from app.indexing.embedder import Embedder
from app.indexing.qdrant_manager import QdrantManager
from app.search.bm25_index import BM25Index

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def index_data():
    """Main indexing pipeline"""
    
    # Paths
    input_csv = "Shopee_Crawler/data/pdp_detail.csv"
    cleaned_csv = "data/clean_products.csv"
    bm25_index_path = "data/bm25_index.pkl"
    
    # Step 1: Clean data
    logger.info("=" * 50)
    logger.info("Step 1: Cleaning data")
    logger.info("=" * 50)
    
    cleaner = DataCleaner(input_csv, cleaned_csv)
    df = cleaner.clean()
    logger.info(f"Cleaned data: {len(df)} rows")
    
    # Step 2: Build documents
    logger.info("=" * 50)
    logger.info("Step 2: Building documents")
    logger.info("=" * 50)
    
    doc_builder = DocumentBuilder()
    documents = doc_builder.build_documents(df)
    logger.info(f"Built {len(documents)} documents")
    
    # Step 3: Initialize embedder
    logger.info("=" * 50)
    logger.info("Step 3: Initializing embedder")
    logger.info("=" * 50)
    
    embedder = Embedder(model_name="BAAI/bge-m3")
    embedding_dim = embedder.get_embedding_dim()
    logger.info(f"Embedding dimension: {embedding_dim}")
    
    # Step 4: Initialize Qdrant
    logger.info("=" * 50)
    logger.info("Step 4: Initializing Qdrant")
    logger.info("=" * 50)
    
    qdrant_url = os.getenv("QDRANT_URL", "http://localhost:6333")
    collection_name = os.getenv("QDRANT_COLLECTION", "products")
    
    qdrant_manager = QdrantManager(url=qdrant_url, collection_name=collection_name, vector_size=embedding_dim)
    qdrant_manager.create_collection(recreate=True)
    logger.info(f"Qdrant collection '{collection_name}' created")
    
    # Step 5: Embed documents
    logger.info("=" * 50)
    logger.info("Step 5: Embedding documents")
    logger.info("=" * 50)
    
    texts = [doc['text'] for doc in documents]
    embeddings = embedder.embed_texts(texts, batch_size=32, show_progress=True)
    logger.info(f"Embedded {len(embeddings)} documents")
    
    # Step 6: Index to Qdrant
    logger.info("=" * 50)
    logger.info("Step 6: Indexing to Qdrant")
    logger.info("=" * 50)
    
    qdrant_manager.index_documents(documents, embeddings, batch_size=100)
    logger.info("Qdrant indexing complete")
    
    # Step 7: Build BM25 index
    logger.info("=" * 50)
    logger.info("Step 7: Building BM25 index")
    logger.info("=" * 50)
    
    bm25_index = BM25Index()
    bm25_index.build_index(documents)
    
    # Save BM25 index
    os.makedirs("data", exist_ok=True)
    with open(bm25_index_path, 'wb') as f:
        pickle.dump(bm25_index, f)
    logger.info(f"BM25 index saved to {bm25_index_path}")
    
    # Step 8: Verify
    logger.info("=" * 50)
    logger.info("Step 8: Verification")
    logger.info("=" * 50)
    
    collection_info = qdrant_manager.get_collection_info()
    logger.info(f"Qdrant collection info: {collection_info}")
    
    logger.info("=" * 50)
    logger.info("Indexing complete!")
    logger.info("=" * 50)


if __name__ == "__main__":
    index_data()
