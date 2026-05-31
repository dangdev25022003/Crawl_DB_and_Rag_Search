from typing import List, Dict, Any
import logging
import numpy as np
from sklearn.preprocessing import MinMaxScaler

logger = logging.getLogger(__name__)


class PopularityRanker:
    """Rank products by popularity score"""
    
    def __init__(self):
        self.scaler = MinMaxScaler()
    
    def rank(self, products: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Calculate popularity score for products
        
        Args:
            products: List of product dictionaries with metadata
            
        Returns:
            List of products with added popularity_score
        """
        logger.info(f"Calculating popularity scores for {len(products)} products")
        
        # Extract features
        features = []
        for product in products:
            metadata = product.get('metadata', {})
            
            # Normalize features
            sold = self._normalize_sold(metadata.get('sold', 0))
            rating = self._normalize_rating(metadata.get('rating', 0))
            comments = self._normalize_comments(metadata.get('comments', 0))
            likes = self._normalize_likes(metadata.get('likes', 0))
            official = 1.0 if metadata.get('official_shop', False) else 0.0
            
            features.append([sold, rating, comments, likes, official])
        
        # Scale features
        if features:
            features_scaled = self.scaler.fit_transform(features)
        else:
            features_scaled = []
        
        # Calculate popularity score
        # Formula: 0.40*sold + 0.25*rating + 0.15*comments + 0.10*likes + 0.10*official
        weights = [0.40, 0.25, 0.15, 0.10, 0.10]
        
        for i, product in enumerate(products):
            if i < len(features_scaled):
                popularity_score = sum(f * w for f, w in zip(features_scaled[i], weights))
                product['popularity_score'] = float(popularity_score)
            else:
                product['popularity_score'] = 0.0
        
        logger.info("Popularity scores calculated")
        return products
    
    def _normalize_sold(self, sold: float) -> float:
        """Normalize sold count (log scale)"""
        return np.log1p(sold)
    
    def _normalize_rating(self, rating: float) -> float:
        """Normalize rating to [0, 1]"""
        return rating / 5.0 if rating > 0 else 0
    
    def _normalize_comments(self, comments: float) -> float:
        """Normalize comments count (log scale)"""
        return np.log1p(comments)
    
    def _normalize_likes(self, likes: float) -> float:
        """Normalize likes count (log scale)"""
        return np.log1p(likes)


if __name__ == "__main__":
    # Example usage
    ranker = PopularityRanker()
    
    # Sample products
    sample_products = [
        {
            'metadata': {
                'sold': 100000,
                'rating': 4.8,
                'comments': 15584,
                'likes': 5000,
                'official_shop': False
            }
        },
        {
            'metadata': {
                'sold': 50000,
                'rating': 4.5,
                'comments': 8000,
                'likes': 3000,
                'official_shop': True
            }
        }
    ]
    
    ranked = ranker.rank(sample_products)
    
    print("Popularity scores:")
    for product in ranked:
        print(f"  Score: {product['popularity_score']:.4f}")
        print(f"  Sold: {product['metadata']['sold']}, Rating: {product['metadata']['rating']}")
