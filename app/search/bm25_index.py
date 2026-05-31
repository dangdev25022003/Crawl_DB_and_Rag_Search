from typing import List, Dict, Any, Tuple
import logging
from rank_bm25 import BM25Okapi
import jieba

logger = logging.getLogger(__name__)


class BM25Index:
    """BM25 index for lexical search"""
    
    def __init__(self):
        self.bm25 = None
        self.documents = []
        self.tokenized_corpus = []
    
    def build_index(self, documents: List[Dict[str, Any]]):
        """
        Build BM25 index from documents
        
        Args:
            documents: List of document dictionaries with 'text' and 'metadata'
        """
        logger.info(f"Building BM25 index for {len(documents)} documents")
        
        self.documents = documents
        
        # Tokenize documents (using jieba for Vietnamese)
        self.tokenized_corpus = []
        for doc in documents:
            text = doc.get('text', '')
            tokens = list(jieba.cut(text))
            self.tokenized_corpus.append(tokens)
        
        # Build BM25 index
        self.bm25 = BM25Okapi(self.tokenized_corpus)
        logger.info("BM25 index built successfully")
    
    def search(self, query: str, top_k: int = 50) -> List[Tuple[int, float]]:
        """
        Search using BM25
        
        Args:
            query: Search query
            top_k: Number of top results to return
            
        Returns:
            List of (doc_index, score) tuples
        """
        if not self.bm25:
            raise ValueError("BM25 index not built. Call build_index() first.")
        
        # Tokenize query
        tokenized_query = list(jieba.cut(query))
        
        # Get scores
        scores = self.bm25.get_scores(tokenized_query)
        
        # Get top k indices
        top_indices = scores.argsort()[-top_k:][::-1]
        
        # Format results
        results = [(int(idx), float(scores[idx])) for idx in top_indices]
        
        logger.info(f"BM25 search returned {len(results)} results")
        return results
    
    def get_document(self, index: int) -> Dict[str, Any]:
        """
        Get document by index
        
        Args:
            index: Document index
            
        Returns:
            Document dictionary
        """
        if 0 <= index < len(self.documents):
            return self.documents[index]
        raise IndexError(f"Document index {index} out of range")


if __name__ == "__main__":
    # Example usage
    index = BM25Index()
    
    # Sample documents
    sample_docs = [
        {
            'text': 'Áo thun nam chất liệu cotton thoáng mát',
            'metadata': {'itemid': '1', 'name': 'Áo thun cotton'}
        },
        {
            'text': 'Quần jean baggy form rộng thời trang',
            'metadata': {'itemid': '2', 'name': 'Quần jean baggy'}
        },
        {
            'text': 'Giày sneaker trắng thể thao năng động',
            'metadata': {'itemid': '3', 'name': 'Giày sneaker'}
        }
    ]
    
    # Build index
    index.build_index(sample_docs)
    
    # Search
    query = "áo thun"
    results = index.search(query, top_k=3)
    
    print(f"Search results for '{query}':")
    for idx, score in results:
        doc = index.get_document(idx)
        print(f"  Score: {score:.4f}, Doc: {doc['metadata']['name']}")
