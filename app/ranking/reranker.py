from typing import List, Dict, Any
import logging
import torch
from sentence_transformers import CrossEncoder

logger = logging.getLogger(__name__)


class Reranker:
    """Rerank candidates using CrossEncoder"""
    
    def __init__(self, model_name: str = "BAAI/bge-reranker-v2-m3", 
                 device: str = None):
        """
        Initialize reranker
        
        Args:
            model_name: HuggingFace model name
            device: Device to use (cuda/cpu/auto)
        """
        self.model_name = model_name
        self.device = device or ('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load the reranker model"""
        logger.info(f"Loading reranker model {self.model_name} on {self.device}")
        self.model = CrossEncoder(self.model_name, device=self.device)
        logger.info("Reranker model loaded successfully")
    
    def rerank(self, query: str, candidates: List[Dict[str, Any]], 
               top_k: int = 10) -> List[Dict[str, Any]]:
        """
        Rerank candidates based on query relevance
        
        Args:
            query: Search query
            candidates: List of candidate products with metadata
            top_k: Number of top results to return
            
        Returns:
            List of reranked products
        """
        logger.info(f"Reranking {len(candidates)} candidates for query: '{query}'")
        
        # Prepare pairs for reranking
        pairs = []
        for candidate in candidates:
            metadata = candidate.get('metadata', {})
            product_name = metadata.get('name', '')
            product_text = candidate.get('text', '')
            
            # Use product name and text for reranking
            document = f"{product_name}. {product_text}"
            pairs.append([query, document])
        
        # Compute reranking scores
        scores = self.model.predict(pairs)
        
        # Add scores to candidates
        for i, candidate in enumerate(candidates):
            candidate['rerank_score'] = float(scores[i])
        
        # Sort by rerank score
        reranked = sorted(candidates, key=lambda x: x['rerank_score'], reverse=True)
        
        # Return top k
        top_results = reranked[:top_k]
        
        logger.info(f"Reranking complete. Top score: {top_results[0]['rerank_score']:.4f}")
        return top_results


if __name__ == "__main__":
    # Example usage
    reranker = Reranker()
    
    # Sample candidates
    query = "áo hoodie màu đen"
    candidates = [
        {
            'text': 'Áo thun nam chất liệu cotton',
            'metadata': {'name': 'Áo thun cotton', 'price': 150000}
        },
        {
            'text': 'ZIP HOODIE BOXY - Áo khoác ZIP dây kéo dập nổi màu đen',
            'metadata': {'name': 'Hoodie đen', 'price': 250000}
        },
        {
            'text': 'Quần jean baggy form rộng',
            'metadata': {'name': 'Quần jean', 'price': 300000}
        }
    ]
    
    reranked = reranker.rerank(query, candidates, top_k=3)
    
    print(f"Reranked results for '{query}':")
    for i, product in enumerate(reranked):
        print(f"  {i+1}. {product['metadata']['name']}")
        print(f"     Rerank Score: {product['rerank_score']:.4f}")
