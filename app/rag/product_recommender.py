from typing import List, Dict, Any
import logging
from openai import OpenAI

logger = logging.getLogger(__name__)


class ProductRecommender:
    """Generate AI recommendations using RAG"""
    
    def __init__(self, api_key: str = None, model: str = "gpt-3.5-turbo"):
        """
        Initialize product recommender
        
        Args:
            api_key: OpenAI API key (or set OPENAI_API_KEY env var)
            model: OpenAI model to use
        """
        self.client = OpenAI(api_key=api_key)
        self.model = model
    
    def generate_summary(self, query: str, products: List[Dict[str, Any]]) -> str:
        """
        Generate AI summary for search results
        
        Args:
            query: User search query
            products: List of retrieved products
            
        Returns:
            AI-generated summary in markdown format
        """
        logger.info(f"Generating summary for query: '{query}' with {len(products)} products")
        
        # Build product descriptions
        product_descriptions = self._build_product_descriptions(products)
        
        # Build prompt
        prompt = self._build_prompt(query, product_descriptions)
        
        # Generate response
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "Bạn là chuyên gia tư vấn mua sắm trên Shopee. Hãy cung cấp lời khuyên hữu ích và khách quan."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.7,
                max_tokens=1000
            )
            
            summary = response.choices[0].message.content
            logger.info("Summary generated successfully")
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary: {e}")
            return self._generate_fallback_summary(query, products)
    
    def _build_product_descriptions(self, products: List[Dict[str, Any]]) -> str:
        """Build formatted product descriptions"""
        descriptions = []
        
        for i, product in enumerate(products[:10], 1):
            metadata = product.get('metadata', {})
            
            # Denormalize price and sold values
            price = metadata.get('price', 0)
            if price > 1000000:  # Likely normalized value
                price = price / 100000  # Rough denormalization
            
            sold = metadata.get('sold', 0)
            if sold > 100000:  # Likely normalized value
                sold = sold / 100  # Rough denormalization
            
            rating = metadata.get('rating', 0)
            if rating > 5:  # Likely normalized value
                rating = rating / 10  # Rough denormalization
            
            desc = f"""
{i}. {metadata.get('name', 'N/A')}
   - Giá: {price:,.0f} VNĐ
   - Đã bán: {int(sold):,}
   - Đánh giá: {rating:.1f}/5
   - Số bình luận: {metadata.get('comments', 0):,}
   - Giảm giá: {metadata.get('discount', 0)}%
   - Shop chính hãng: {'Có' if metadata.get('official_shop') else 'Không'}
"""
            descriptions.append(desc)
        
        return "\n".join(descriptions)
    
    def _build_prompt(self, query: str, product_descriptions: str) -> str:
        """Build the prompt for AI"""
        num_products = len(product_descriptions.split('\n\n'))
        prompt = f"""
Người dùng đang tìm kiếm: "{query}"

Dưới đây là danh sách {num_products} sản phẩm phù hợp nhất:

{product_descriptions}

Dựa trên danh sách sản phẩm trên, hãy:
1. Tóm tắt ngắn gọn các sản phẩm phù hợp nhất với nhu cầu tìm kiếm
2. Giải thích lý do tại sao các sản phẩm này được chọn
3. Nêu ưu điểm nổi bật của từng sản phẩm
4. Đề xuất sản phẩm đáng mua nhất và lý do

Trả lời bằng tiếng Việt, định dạng markdown, ngắn gọn và dễ hiểu.
"""
        return prompt
    
    def _generate_fallback_summary(self, query: str, products: List[Dict[str, Any]]) -> str:
        """Generate fallback summary if API fails"""
        if not products:
            return f"Không tìm thấy sản phẩm phù hợp cho '{query}'."
        
        top_product = products[0]['metadata']
        
        # Denormalize price and sold values
        price = top_product.get('price', 0)
        if price > 1000000:  # Likely normalized value
            price = price / 100000  # Rough denormalization
        
        sold = top_product.get('sold', 0)
        if sold > 100000:  # Likely normalized value
            sold = sold / 100  # Rough denormalization
        
        rating = top_product.get('rating', 0)
        if rating > 5:  # Likely normalized value
            rating = rating / 10  # Rough denormalization
        
        summary = f"""
## Tìm kiếm: {query}

Tìm thấy {len(products)} sản phẩm phù hợp.

### Sản phẩm đáng mua nhất:
**{top_product.get('name', 'N/A')}**
- Giá: {price:,.0f} VNĐ
- Đã bán: {int(sold):,}
- Đánh giá: {rating:.1f}/5

### Đề xuất:
Sản phẩm này có lượng bán cao và đánh giá tốt, phù hợp với nhu cầu tìm kiếm của bạn.
"""
        return summary


if __name__ == "__main__":
    # Example usage
    recommender = ProductRecommender()
    
    # Sample products
    query = "áo hoodie màu đen"
    products = [
        {
            'metadata': {
                'name': 'ZIP HOODIE BOXY - Áo khoác ZIP dây kéo dập nổi',
                'price': 250000,
                'sold': 10000,
                'rating': 4.8,
                'comments': 500,
                'discount': 20,
                'official_shop': False
            }
        }
    ]
    
    summary = recommender.generate_summary(query, products)
    print(summary)
