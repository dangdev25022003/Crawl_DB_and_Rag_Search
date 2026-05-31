import pandas as pd
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class DocumentBuilder:
    """Build search documents from product data"""
    
    def __init__(self):
        pass
    
    def build_documents(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Convert DataFrame rows to search documents"""
        documents = []
        
        for _, row in df.iterrows():
            doc = self._build_single_document(row)
            documents.append(doc)
        
        logger.info(f"Built {len(documents)} documents")
        return documents
    
    def _build_single_document(self, row: pd.Series) -> Dict[str, Any]:
        """Build a single document from product row"""
        
        # Extract product info
        name = row.get('name', '')
        sold = row.get('historical_sold', row.get('sold', 0))
        rating = row.get('rating_star_avg', 0)
        comments = row.get('cmt_count', 0)
        discount = row.get('show_discount', 0)
        is_official = row.get('is_official_shop', False)
        price = row.get('price', 0)
        
        # Build document text for search
        document_text = self._build_document_text(
            name=name,
            sold=sold,
            rating=rating,
            comments=comments,
            discount=discount,
            is_official=is_official
        )
        
        # Build metadata
        metadata = {
            'itemid': str(row.get('itemid', '')),
            'shopid': str(row.get('shopid', '')),
            'name': name,
            'image_url': row.get('image_url', ''),
            'price': float(price) if pd.notna(price) else 0,
            'sold': int(sold) if pd.notna(sold) else 0,
            'historical_sold': int(sold) if pd.notna(sold) else 0,
            'rating': float(rating) if pd.notna(rating) else 0,
            'likes': int(row.get('liked_count', 0)) if pd.notna(row.get('liked_count')) else 0,
            'comments': int(comments) if pd.notna(comments) else 0,
            'discount': int(discount) if pd.notna(discount) else 0,
            'official_shop': bool(is_official)
        }
        
        return {
            'text': document_text,
            'metadata': metadata
        }
    
    def _build_document_text(self, name: str, sold: int, rating: float, 
                           comments: int, discount: int, is_official: bool) -> str:
        """Build searchable document text"""
        
        parts = []
        
        # Product name
        if name:
            parts.append(f"Tên sản phẩm: {name}")
        
        # Sales info
        if sold > 0:
            parts.append(f"Đã bán: {sold:,}")
        
        # Rating
        if rating > 0:
            parts.append(f"Đánh giá: {rating}/5")
        
        # Comments
        if comments > 0:
            parts.append(f"Số bình luận: {comments:,}")
        
        # Discount
        if discount > 0:
            parts.append(f"Giảm giá: {discount}%")
        
        # Official shop
        if is_official:
            parts.append("Shop chính hãng")
        
        # Infer product type from name (simple heuristic)
        product_type = self._infer_product_type(name)
        if product_type:
            parts.append(f"Loại: {product_type}")
        
        return ". ".join(parts)
    
    def _infer_product_type(self, name: str) -> str:
        """Infer product type from name"""
        if not name:
            return ""
        
        name_lower = name.lower()
        
        # Common product types
        product_types = {
            'áo thun': 'Áo thun',
            'hoodie': 'Hoodie',
            'áo khoác': 'Áo khoác',
            'quần jean': 'Quần jean',
            'quần': 'Quần',
            'giày': 'Giày',
            'sneaker': 'Giày sneaker',
            'điện thoại': 'Điện thoại',
            'laptop': 'Laptop',
            'đầm': 'Đầm',
            'váy': 'Váy',
            'túi': 'Túi',
            'balo': 'Balo',
            'mũ': 'Mũ',
            'kính': 'Kính'
        }
        
        for keyword, product_type in product_types.items():
            if keyword in name_lower:
                return product_type
        
        return ""


if __name__ == "__main__":
    # Example usage
    builder = DocumentBuilder()
    
    # Test with sample data
    sample_df = pd.DataFrame([
        {
            'itemid': 123,
            'shopid': 456,
            'name': 'ZIP HOODIE BOXY - Áo khoác ZIP dây kéo dập nổi',
            'historical_sold': 100000,
            'rating_star_avg': 4.8,
            'cmt_count': 15584,
            'show_discount': 47,
            'is_official_shop': False,
            'price': 250000,
            'image_url': 'https://example.com/image.jpg',
            'liked_count': 5000
        }
    ])
    
    docs = builder.build_documents(sample_df)
    print(docs[0]['text'])
    print(docs[0]['metadata'])
