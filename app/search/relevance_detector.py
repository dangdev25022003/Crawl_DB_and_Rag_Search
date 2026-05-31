from typing import List, Dict, Any
import logging
import re

logger = logging.getLogger(__name__)


class RelevanceDetector:
    """Detect if search results are relevant to the query"""
    
    def __init__(self, min_relevance_ratio: float = 0.3, min_avg_score: float = 0.6):
        """
        Initialize relevance detector
        
        Args:
            min_relevance_ratio: Minimum ratio of relevant results (default 0.3 = 30%)
            min_avg_score: Minimum average score to consider results relevant (default 0.6)
        """
        self.min_relevance_ratio = min_relevance_ratio
        self.min_avg_score = min_avg_score
    
    def is_relevant(self, query: str, results: List[Dict[str, Any]]) -> bool:
        """
        Check if search results are relevant to the query
        
        Args:
            query: User search query
            results: Search results with metadata
            
        Returns:
            True if results are relevant enough, False otherwise
        """
        if not results:
            logger.warning("No results found - query may not match any products")
            return False
        
        # Extract keywords from query
        query_keywords = self._extract_keywords(query)
        
        if not query_keywords:
            # No clear keywords, assume results are relevant
            return True
        
        # Count relevant results
        relevant_count = 0
        for result in results:
            metadata = result.get('metadata', {})
            name = metadata.get('name', '').lower()
            
            # Check if any query keyword appears in product name
            if any(keyword in name for keyword in query_keywords):
                relevant_count += 1
        
        relevance_ratio = relevant_count / len(results)
        
        # Also check average score - very low scores indicate poor relevance
        avg_score = sum(result.get('rerank_score', result.get('score', 0)) for result in results) / len(results)
        
        logger.info(f"Relevance check: {relevant_count}/{len(results)} results relevant ({relevance_ratio:.2%}), avg score: {avg_score:.4f}")
        
        # Consider results irrelevant if:
        # 1. Less than min_relevance_ratio of results contain query keywords
        # 2. Average score is very low (< min_avg_score)
        if relevance_ratio < self.min_relevance_ratio or avg_score < self.min_avg_score:
            logger.warning(f"Results not relevant enough (ratio: {relevance_ratio:.2%}, avg_score: {avg_score:.4f})")
            return False
        
        return True
    
    def _extract_keywords(self, query: str) -> List[str]:
        """
        Extract meaningful keywords from query
        
        Args:
            query: User search query
            
        Returns:
            List of keywords
        """
        # Convert to lowercase
        query = query.lower()
        
        # Remove common stop words (Vietnamese)
        stop_words = {
            'tìm', 'kiếm', 'cho', 'tôi', 'muốn', 'cần', 'thấy', 'nhưng', 'và', 
            'hoặc', 'với', 'là', 'có', 'không', 'được', 'để', 'đang', 'sẽ', 'đã'
        }
        
        # Split into words
        words = re.findall(r'\b\w+\b', query)
        
        # Filter out stop words and short words
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        
        return keywords
    
    def should_crawl(self, query: str, results: List[Dict[str, Any]]) -> bool:
        """
        Determine if we should trigger crawler based on result quality
        
        Args:
            query: User search query
            results: Search results
            
        Returns:
            True if crawler should be triggered, False otherwise
        """
        # No results at all
        if not results:
            logger.info("Triggering crawler: No results found")
            return True
        
        # Check relevance
        is_relevant = self.is_relevant(query, results)
        
        if not is_relevant:
            logger.info("Triggering crawler: Results not relevant enough")
            return True
        
        return False
