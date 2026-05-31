from typing import List, Dict, Any
import logging
from app.indexing.qdrant_manager import QdrantManager
from app.indexing.embedder import Embedder

logger = logging.getLogger(__name__)


class VectorSearch:
    """Vector search using Qdrant"""
    
    def __init__(self, qdrant_url: str = "http://localhost:6333",
                 collection_name: str = "products",
                 model_name: str = "BAAI/bge-m3"):
        """
        Initialize vector search
        
        Args:
            qdrant_url: Qdrant server URL
            collection_name: Name of the collection
            model_name: Embedding model name
        """
        self.qdrant_manager = QdrantManager(url=qdrant_url, collection_name=collection_name)
        self.embedder = Embedder(model_name=model_name)
    
    def search(self, query: str, top_k: int = 50,
               score_threshold: float = None) -> List[Dict[str, Any]]:
        """
        Search using vector similarity
        
        Args:
            query: Search query
            top_k: Number of results to return
            score_threshold: Minimum score threshold
            
        Returns:
            List of search results with score and payload
        """
        logger.info(f"Vector search for query: '{query}'")
        
        # Embed query
        query_embedding = self.embedder.embed_query(query)
        
        # Search in Qdrant
        results = self.qdrant_manager.search(
            query_embedding=query_embedding,
            limit=top_k,
            score_threshold=score_threshold
        )
        
        logger.info(f"Vector search returned {len(results)} results")
        return results


if __name__ == "__main__":
    # Example usage
    searcher = VectorSearch()
    
    # Test search
    query = "áo hoodie màu đen"
    results = searcher.search(query, top_k=5)
    
    print(f"Search results for '{query}':")
    for result in results:
        print(f"  Score: {result['score']:.4f}")
        print(f"  Product: {result['payload']['name']}")
