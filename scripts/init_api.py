import os
import sys
import pickle

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.search.bm25_index import BM25Index


def load_bm25_index(bm25_index_path: str = "data/bm25_index.pkl") -> BM25Index:
    """Load BM25 index from disk"""
    
    if not os.path.exists(bm25_index_path):
        raise FileNotFoundError(f"BM25 index not found at {bm25_index_path}. Run index_data.py first.")
    
    with open(bm25_index_path, 'rb') as f:
        bm25_index = pickle.load(f)
    
    print(f"BM25 index loaded from {bm25_index_path}")
    return bm25_index


if __name__ == "__main__":
    # Test loading
    try:
        bm25_index = load_bm25_index()
        print("BM25 index loaded successfully")
        print(f"Number of documents: {len(bm25_index.documents)}")
    except Exception as e:
        print(f"Error loading BM25 index: {e}")
