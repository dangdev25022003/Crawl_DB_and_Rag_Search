from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class FinalRanker:
    """Combine retrieval score and popularity score for final ranking"""
    
    def __init__(self, retrieval_weight: float = 0.70, popularity_weight: float = 0.30):
        """
        Initialize final ranker
        
        Args:
            retrieval_weight: Weight for retrieval score (default 0.70)
            popularity_weight: Weight for popularity score (default 0.30)
        """
        self.retrieval_weight = retrieval_weight
        self.popularity_weight = popularity_weight
    
    def rank(self, products: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Calculate final score combining retrieval and popularity
        
        Args:
            products: List of products with rrf_score and popularity_score
            
        Returns:
            List of products sorted by final_score
        """
        logger.info(f"Calculating final scores for {len(products)} products")
        
        # Calculate final score
        for product in products:
            retrieval_score = product.get('rrf_score', 0)
            popularity_score = product.get('popularity_score', 0)
            
            # Normalize retrieval score to [0, 1] range
            # RRF scores are typically small, so we normalize them
            normalized_retrieval = min(retrieval_score * 10, 1.0) if retrieval_score > 0 else 0
            
            # Calculate final score
            final_score = (self.retrieval_weight * normalized_retrieval + 
                         self.popularity_weight * popularity_score)
            
            product['final_score'] = float(final_score)
        
        # Sort by final score
        sorted_products = sorted(products, key=lambda x: x['final_score'], reverse=True)
        
        logger.info(f"Final ranking complete. Top score: {sorted_products[0]['final_score']:.4f}")
        return sorted_products


if __name__ == "__main__":
    # Example usage
    ranker = FinalRanker()
    
    # Sample products
    sample_products = [
        {
            'rrf_score': 0.05,
            'popularity_score': 0.8,
            'metadata': {'name': 'Product A'}
        },
        {
            'rrf_score': 0.08,
            'popularity_score': 0.6,
            'metadata': {'name': 'Product B'}
        },
        {
            'rrf_score': 0.03,
            'popularity_score': 0.9,
            'metadata': {'name': 'Product C'}
        }
    ]
    
    ranked = ranker.rank(sample_products)
    
    print("Final ranking:")
    for i, product in enumerate(ranked):
        print(f"  {i+1}. {product['metadata']['name']}")
        print(f"     Final Score: {product['final_score']:.4f}")
        print(f"     RRF: {product['rrf_score']:.4f}, Popularity: {product['popularity_score']:.4f}")
