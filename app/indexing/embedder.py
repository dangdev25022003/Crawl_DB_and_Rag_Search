from typing import List, Optional
import logging
import torch
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)


class Embedder:
    """Embed documents using BAAI/bge-m3 model"""
    
    def __init__(self, model_name: str = "BAAI/bge-m3", device: Optional[str] = None):
        """
        Initialize embedder
        
        Args:
            model_name: HuggingFace model name
            device: Device to use (cuda/cpu/auto)
        """
        self.model_name = model_name
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load the embedding model"""
        logger.info(f"Loading model {self.model_name} on {self.device}")
        self.model = SentenceTransformer(self.model_name, device=self.device)
        logger.info("Model loaded successfully")
    
    def embed_texts(self, texts: List[str], batch_size: int = 32, 
                    show_progress: bool = True) -> List[List[float]]:
        """
        Embed a list of texts
        
        Args:
            texts: List of text strings
            batch_size: Batch size for embedding
            show_progress: Show progress bar
            
        Returns:
            List of embedding vectors
        """
        logger.info(f"Embedding {len(texts)} texts")
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress,
            convert_to_numpy=True
        )
        logger.info(f"Embedding complete. Shape: {embeddings.shape}")
        return embeddings.tolist()
    
    def embed_query(self, query: str) -> List[float]:
        """
        Embed a single query
        
        Args:
            query: Query string
            
        Returns:
            Embedding vector
        """
        embedding = self.model.encode(query, convert_to_numpy=True)
        return embedding.tolist()
    
    def get_embedding_dim(self) -> int:
        """Get the dimension of embeddings"""
        return self.model.get_sentence_embedding_dimension()


if __name__ == "__main__":
    # Example usage
    embedder = Embedder()
    
    # Test embedding
    texts = [
        "Áo thun nam chất liệu cotton",
        "Quần jean baggy form rộng",
        "Giày sneaker trắng thể thao"
    ]
    
    embeddings = embedder.embed_texts(texts)
    print(f"Embedded {len(embeddings)} texts")
    print(f"Embedding dimension: {embedder.get_embedding_dim()}")
    
    # Test query embedding
    query = "áo hoodie màu đen"
    query_embedding = embedder.embed_query(query)
    print(f"Query embedding dimension: {len(query_embedding)}")
