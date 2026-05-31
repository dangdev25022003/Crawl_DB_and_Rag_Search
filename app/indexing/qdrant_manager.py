from typing import List, Dict, Any, Optional
import logging
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue

logger = logging.getLogger(__name__)


class QdrantManager:
    """Manage Qdrant vector database for product search"""
    
    def __init__(self, url: str = "http://localhost:6333", 
                 collection_name: str = "products",
                 vector_size: int = 1024):
        """
        Initialize Qdrant manager
        
        Args:
            url: Qdrant server URL
            collection_name: Name of the collection
            vector_size: Dimension of vectors
        """
        self.url = url
        self.collection_name = collection_name
        self.vector_size = vector_size
        self.client = QdrantClient(url=url)
    
    def create_collection(self, recreate: bool = False):
        """
        Create collection for products
        
        Args:
            recreate: If True, delete and recreate collection
        """
        if recreate:
            self.delete_collection()
        
        # Check if collection exists
        collections = self.client.get_collections().collections
        collection_names = [c.name for c in collections]
        
        if self.collection_name in collection_names:
            logger.info(f"Collection {self.collection_name} already exists")
            return
        
        # Create collection
        self.client.create_collection(
            collection_name=self.collection_name,
            vectors_config=VectorParams(
                size=self.vector_size,
                distance=Distance.COSINE
            )
        )
        logger.info(f"Created collection {self.collection_name}")
    
    def delete_collection(self):
        """Delete collection if exists"""
        try:
            self.client.delete_collection(self.collection_name)
            logger.info(f"Deleted collection {self.collection_name}")
        except Exception as e:
            logger.warning(f"Could not delete collection: {e}")
    
    def index_documents(self, documents: List[Dict[str, Any]], 
                       embeddings: List[List[float]],
                       batch_size: int = 100):
        """
        Index documents with embeddings
        
        Args:
            documents: List of document dictionaries with metadata
            embeddings: List of embedding vectors
            batch_size: Batch size for upsert
        """
        if len(documents) != len(embeddings):
            raise ValueError("Documents and embeddings must have same length")
        
        logger.info(f"Indexing {len(documents)} documents")
        
        # Prepare points
        points = []
        for idx, (doc, embedding) in enumerate(zip(documents, embeddings)):
            point = PointStruct(
                id=idx,
                vector=embedding,
                payload=doc['metadata']
            )
            points.append(point)
        
        # Upsert in batches
        for i in range(0, len(points), batch_size):
            batch = points[i:i + batch_size]
            self.client.upsert(
                collection_name=self.collection_name,
                points=batch
            )
            logger.info(f"Upserted batch {i//batch_size + 1}/{(len(points)-1)//batch_size + 1}")
        
        logger.info(f"Indexed {len(points)} documents total")
    
    def search(self, query_embedding: List[float], 
               limit: int = 10,
               score_threshold: Optional[float] = None) -> List[Dict[str, Any]]:
        """
        Search for similar documents
        
        Args:
            query_embedding: Query vector
            limit: Number of results to return
            score_threshold: Minimum score threshold
            
        Returns:
            List of search results with score and payload
        """
        # Try the newer API first
        try:
            results = self.client.query_points(
                collection_name=self.collection_name,
                query=query_embedding,
                limit=limit,
                score_threshold=score_threshold
            )
        except AttributeError:
            # Fall back to older API
            try:
                results = self.client.search_points(
                    collection_name=self.collection_name,
                    query_vector=query_embedding,
                    limit=limit,
                    score_threshold=score_threshold
                )
            except AttributeError:
                # Try the original search method
                results = self.client.search(
                    collection_name=self.collection_name,
                    query_vector=query_embedding,
                    limit=limit,
                    score_threshold=score_threshold
                )
        
        # Format results - handle different return formats
        formatted_results = []
        for result in results:
            # Check if result is a tuple (some APIs return tuples)
            if isinstance(result, tuple):
                # Try to extract score and payload from tuple
                if len(result) >= 2:
                    score = result[0] if isinstance(result[0], (int, float)) else None
                    payload = result[1] if isinstance(result[1], dict) else None
                    if score is not None and payload is not None:
                        formatted_results.append({'score': score, 'payload': payload})
            else:
                # Object format
                formatted_results.append({
                    'score': result.score,
                    'payload': result.payload
                })
        
        logger.info(f"Found {len(formatted_results)} results")
        return formatted_results
    
    def get_collection_info(self) -> Dict[str, Any]:
        """Get collection information"""
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                'name': info.config.params.vectors.size,
                'vector_size': info.config.params.vectors.size,
                'points_count': info.points_count
            }
        except Exception as e:
            logger.error(f"Could not get collection info: {e}")
            return {}


if __name__ == "__main__":
    # Example usage
    manager = QdrantManager(vector_size=1024)
    
    # Create collection
    manager.create_collection(recreate=True)
    
    # Test indexing
    sample_docs = [
        {
            'text': 'Sample product',
            'metadata': {
                'itemid': '123',
                'name': 'Test Product',
                'price': 100000
            }
        }
    ]
    
    sample_embeddings = [[0.1] * 1024]
    manager.index_documents(sample_docs, sample_embeddings)
    
    # Test search
    query_embedding = [0.1] * 1024
    results = manager.search(query_embedding, limit=5)
    print(results)
