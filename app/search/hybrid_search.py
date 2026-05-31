from typing import List, Dict, Any, Tuple
import logging
from collections import defaultdict
from app.search.bm25_index import BM25Index
from app.search.vector_search import VectorSearch

logger = logging.getLogger(__name__)


class HybridSearch:
    """Hybrid search combining BM25 and Vector Search with RRF"""
    
    def __init__(self, bm25_index: BM25Index, vector_search: VectorSearch, k: int = 60):
        """
        Initialize hybrid search
        
        Args:
            bm25_index: BM25 index instance
            vector_search: Vector search instance
            k: RRF constant (typically 60)
        """
        self.bm25_index = bm25_index
        self.vector_search = vector_search
        self.k = k
    
    def search(self, query: str, top_k: int = 50) -> List[Dict[str, Any]]:
        """
        Hybrid search using RRF
        
        Args:
            query: Search query
            top_k: Number of results to return
            
        Returns:
            List of search results with RRF score and metadata
        """
        logger.info(f"Hybrid search for query: '{query}'")
        
        # Get BM25 results
        bm25_results = self.bm25_index.search(query, top_k=top_k)
        logger.info(f"BM25 returned {len(bm25_results)} results")
        
        # Get Vector results
        vector_results = self.vector_search.search(query, top_k=top_k)
        logger.info(f"Vector search returned {len(vector_results)} results")
        
        # Apply RRF
        rrf_scores = self._reciprocal_rank_fusion(bm25_results, vector_results)
        
        # Sort by RRF score and get top results
        sorted_results = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)
        top_results = sorted_results[:top_k]
        
        # Format results
        formatted_results = []
        for doc_idx, rrf_score in top_results:
            doc = self.bm25_index.get_document(doc_idx)
            formatted_results.append({
                'rrf_score': rrf_score,
                'metadata': doc['metadata']
            })
        
        logger.info(f"Hybrid search returned {len(formatted_results)} results")
        return formatted_results
    
    def _reciprocal_rank_fusion(self, 
                                bm25_results: List[Tuple[int, float]],
                                vector_results: List[Dict[str, Any]],
                                k: int = None) -> Dict[int, float]:
        """
        Apply Reciprocal Rank Fusion
        
        Args:
            bm25_results: List of (doc_index, score) from BM25
            vector_results: List of {score, payload} from vector search
            k: RRF constant
            
        Returns:
            Dictionary mapping doc_index to RRF score
        """
        k = k or self.k
        rrf_scores = defaultdict(float)
        
        # Process BM25 results
        for rank, (doc_idx, score) in enumerate(bm25_results):
            rrf_scores[doc_idx] += 1.0 / (k + rank + 1)
        
        # Process Vector results
        # Note: Vector results need to be mapped to doc indices
        # For now, we'll use itemid as the key
        for rank, result in enumerate(vector_results):
            itemid = result['payload'].get('itemid')
            if itemid:
                # Convert itemid to string for consistency
                rrf_scores[itemid] += 1.0 / (k + rank + 1)
        
        return dict(rrf_scores)


if __name__ == "__main__":
    # Example usage
    from app.search.bm25_index import BM25Index
    from app.search.vector_search import VectorSearch
    
    # Initialize components
    bm25 = BM25Index()
    vector = VectorSearch()
    
    # Build BM25 index (need documents first)
    sample_docs = [
        {
            'text': 'Áo thun nam chất liệu cotton',
            'metadata': {'itemid': '1', 'name': 'Áo thun cotton'}
        }
    ]
    bm25.build_index(sample_docs)
    
    # Initialize hybrid search
    hybrid = HybridSearch(bm25, vector)
    
    # Search
    query = "áo thun"
    results = hybrid.search(query, top_k=5)
    
    print(f"Hybrid search results for '{query}':")
    for result in results:
        print(f"  RRF Score: {result['rrf_score']:.4f}")
        print(f"  Product: {result['metadata']['name']}")
