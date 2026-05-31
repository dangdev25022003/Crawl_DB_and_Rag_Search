# Shopee Smart Search - Báo cáo dự án

## 1. Tư duy làm sản phẩm

### Vấn đề
Shopee có hàng triệu sản phẩm, người dùng khó tìm được sản phẩm phù hợp với nhu cầu thực tế. Search cơ bản chỉ trả về kết quả dựa trên từ khóa, không hiểu ngữ nghĩa và không gợi ý thông minh.

### Giải pháp
Xây dựng hệ thống tìm kiếm thông minh sử dụng:
- **Hybrid Search**: Kết hợp BM25 (tìm kiếm từ khóa) và Vector Search (tìm kiếm ngữ nghĩa)
- **RAG (Retrieval-Augmented Generation)**: Tóm tắt kết quả bằng AI
- **Re-ranking**: Sắp xếp lại kết quả theo độ phù hợp
- **Auto-crawl**: Tự động thu thập dữ liệu mới khi kết quả không phù hợp

### Mục tiêu
- Tìm kiếm chính xác hơn dựa trên ngữ nghĩa
- Tóm tắt kết quả bằng AI để người dùng dễ ra quyết định
- Tự động mở rộng dữ liệu khi cần thiết

---

## 2. Công cụ sử dụng

### Backend
- **FastAPI**: Framework API Python
- **Qdrant**: Vector database cho semantic search
- **BAAI/bge-m3**: Embedding model cho tiếng Việt
- **BAAI/bge-reranker-v2-m3**: Reranking model
- **Rank-BM25**: BM25 algorithm
- **OpenAI GPT-3.5-turbo**: AI summary generation

### Frontend
- **Streamlit**: UI framework Python
- **Lucide Icons**: Icon library

### Infrastructure
- **Docker**: Containerization
- **Docker Compose**: Orchestration
- **Qdrant (Docker)**: Vector database

### Crawler
- **Shopee Crawler**: Custom crawler thu thập dữ liệu Shopee
  - **Python Pipeline**: Async API calls cho shop details, browser automation cho products
  - **Chrome Extension**: Crawl reviews bằng extension riêng để tránh bị chặn
  - **DrissionPage**: Browser automation library
  - **Auto-find Shops**: Tự động tìm shop từ keywords
  - **Resume Capability**: Hỗ trợ tiếp tục crawl từ điểm dừng

---

## 3. Cách thức hoạt động

### 3.1 Kiến trúc hệ thống

```
User Query → Streamlit UI → FastAPI API
                              ↓
                    Hybrid Search (BM25 + Vector)
                              ↓
                    Popularity Ranking
                              ↓
                    Final Ranking
                              ↓
                    Reranking (CrossEncoder)
                              ↓
                    AI Summary (OpenAI)
                              ↓
                    Return Results
```

### 3.2 Quy trình tìm kiếm

1. **Hybrid Search**
   - BM25: Tìm kiếm dựa trên từ khóa exact match
   - Vector Search: Tìm kiếm dựa trên ngữ nghĩa (embedding)
   - RRF (Reciprocal Rank Fusion): Kết hợp kết quả từ 2 phương pháp

2. **Ranking**
   - Popularity Ranking: Sắp xếp theo độ phổ biến (sold, rating)
   - Final Ranking: Kết hợp retrieval score và popularity score
   - Reranking: Sử dụng CrossEncoder để rerank top 20 kết quả

3. **AI Summary**
   - Gửi top 10 sản phẩm cho OpenAI GPT-3.5
   - AI tóm tắt sản phẩm phù hợp nhất
   - Gợi lý do chọn và ưu điểm nổi bật

4. **Relevance Detection**
   - Kiểm tra độ phù hợp của kết quả
   - Nếu avg_score < 0.6 → Trigger crawler (đã tắt trong Docker)

### 3.3 Indexing dữ liệu

1. **Data Cleaning**: Làm sạch dữ liệu từ CSV
2. **Document Building**: Xây dựng document với metadata
3. **Embedding**: Chuyển text thành vector dùng BAAI/bge-m3
4. **Qdrant Indexing**: Lưu vector vào Qdrant
5. **BM25 Indexing**: Xây dựng BM25 index

### 3.4 Auto-crawl (Optional)

Khi kết quả không phù hợp:
1. Trigger Shopee Crawler với query
2. Crawler thu thập dữ liệu mới
3. Reindex dữ liệu
4. Rerun search với dữ liệu mới

---

## 3.5 Shopee Crawler - Công nghệ thu thập dữ liệu

### 3.5.1 Kiến trúc Crawler

Shopee Crawler sử dụng kiến trúc 3-phase để thu thập dữ liệu toàn diện:

```
Phase 1: Python Pipeline
├── Shop Crawler (Async API)
│   ├── Gọi API Shopee lấy thông tin shop
│   ├── Async, tối đa 3 request đồng thời
│   └── Output: shop_detail.csv
├── Product Crawler (Browser Automation)
│   ├── Mở Chrome, lắng nghe API
│   ├── Scroll để trigger load thêm sản phẩm
│   └── Output: pdp_detail.csv

Phase 2: Chrome Extension
├── Load pdp_detail.csv
├── Extension tự mở từng trang sản phẩm
├── Scrape review 1-5 sao bằng API nội bộ
└── Output: shopee_reviews_batch_*.csv

Phase 3: Merge Reviews
├── Gom tất cả file CSV review
├── Loại trùng theo rating_id
└── Output: merged_reviews.csv
```

### 3.5.2 Công nghệ sử dụng

- **DrissionPage**: Browser automation library cho Python
- **Async API**: Async calls cho shop details (tối đa 3 concurrent)
- **Chrome Extension**: Crawl reviews bằng extension riêng để tránh bị chặn
- **Auto-find Shops**: Tự động tìm shop từ keywords
- **Resume Capability**: Hỗ trợ tiếp tục crawl từ điểm dừng
- **CAPTCHA Handling**: Giải CAPTCHA thủ công khi cần

### 3.5.3 Flow tóm tắt

```
shops.txt ──► shop_detail.csv ──► pdp_detail.csv ──► [Extension] ──► merged_reviews.csv
  (shop)        (chi tiết shop)     (sản phẩm)       (review 1-5★)    (review gộp)
```

### 3.5.4 Cách sử dụng

```bash
# Phase 1: Crawl shop và sản phẩm
cd Shopee_Crawler
python main.py

# Phase 2: Crawl reviews bằng Chrome Extension
# 1. Mở Chrome → chrome://extensions/ → Bật Developer mode
# 2. Click "Load unpacked" → chọn shopee-review-extension/
# 3. Load pdp_detail.csv và start scraping

# Phase 3: Gộp reviews
python merge_reviews.py --input-dir . --output data/all_reviews_merged.csv
```

### 3.5.5 Output Files

| File | Nội dung | Cột chính |
|------|----------|-----------|
| `data/shop_detail.csv` | Thông tin shop | `shopid`, `name`, `follower_count`, `rating_star` |
| `data/pdp_detail.csv` | Chi tiết sản phẩm | `shopid`, `itemid`, `name`, `price`, `sold`, `rating` |
| `data/all_reviews_merged.csv` | Tất cả review đã gộp | `rating_id`, `rating_star`, `comment` |

---

## 4. Cài đặt và chạy

### 4.1 Yêu cầu
- Docker và Docker Compose
- OpenAI API Key

### 4.2 Cài đặt

```bash
# Clone repository
cd crawl

# Copy environment file
cp .env.example .env
# Edit .env và thêm OPENAI_API_KEY

# Build và chạy Docker containers
docker compose build
docker compose up -d
```

### 4.3 Index dữ liệu

```bash
# Chạy indexing script trong container
docker compose exec api python scripts/index_data.py
```

### 4.4 Truy cập

- **API**: http://localhost:8000
- **UI**: http://localhost:8501
- **Qdrant Dashboard**: http://localhost:6333/dashboard

---

## 5. Demo

### 5.1 Tìm kiếm sản phẩm

1. Mở UI tại http://localhost:8501
2. Nhập từ khóa tìm kiếm (ví dụ: "quần áo nam", "giày chạy bộ")
3. Nhấn "Tìm kiếm"
4. Xem kết quả với AI summary

### 5.2 API Endpoint

**POST /search**

```json
{
  "query": "quần áo nam",
  "top_k": 10
}
```

**Response**

```json
{
  "query": "quần áo nam",
  "summary": "AI-generated summary...",
  "products": [
    {
      "itemid": "123456789",
      "name": "Product name",
      "image_url": "https://...",
      "price": 150000,
      "rating": 4.8,
      "sold": 5000,
      "shopid": "987654321",
      "score": 0.85
    }
  ]
}
```

---

## 6. Kết quả đạt được

- ✅ Tìm kiếm chính xác hơn với hybrid search
- ✅ Tóm tắt kết quả bằng AI
- ✅ UI thân thiện với Streamlit
- ✅ Scalable với Docker
- ✅ Relevance detection
- ✅ Auto-crawl capability (đã tắt trong Docker)

---

## 7. Hạn chế và cải tiến

### Hạn chế
- Auto-crawl không hoạt động trong Docker (cần browser automation)
- Dữ liệu giới hạn theo crawler hiện có
- AI summary phụ thuộc vào OpenAI API

### Cải tiến tương lai
- Implement headless browser cho auto-crawl
- Thêm user feedback loop
- Caching cho AI summary
- Multi-language support

---

## 8. Link demo

- **GitHub Repository**: [Link repo của bạn]
- **Live Demo**: https://6935-171-236-51-129.ngrok-free.app (ngrok tunnel)
- **Local Demo**: http://localhost:8501 (chạy local với Docker)
- **API Documentation**: http://localhost:8000/docs
- **Video Demo**: [Đính kèm video quay màn hình]

---

## 9. Video demo

[Đính kèm video quay màn hình khi sử dụng hệ thống]

---

## 10. Kết luận

Shopee Smart Search là hệ thống tìm kiếm thông minh kết hợp hybrid search, RAG, và AI để cung cấp kết quả tìm kiếm chính xác và tóm tắt hữu ích cho người dùng. Hệ thống được xây dựng với kiến trúc scalable, dễ deploy với Docker.
