# Shopee Smart Search - Hybrid RAG Product Discovery System

Hệ thống tìm kiếm sản phẩm Shopee thông minh sử dụng Hybrid Search + RAG.

## 🎯 Mục tiêu

Xây dựng hệ thống tìm kiếm sản phẩm Shopee với khả năng:
- Tìm kiếm ngữ nghĩa (Semantic Search)
- Tìm kiếm từ khóa (Lexical Search)
- Kết hợp cả hai phương pháp (Hybrid Search)
- Reranking với AI
- Tóm tắt và đề xuất sản phẩm với AI

## 🏗️ Kiến trúc

```
CSV Data
    ↓
Data Cleaning
    ↓
Document Builder
    ↓
Embedding (BAAI/bge-m3)
    ↓
Qdrant Index
    ↓
User Query
    ↓
BM25 Search + Vector Search
    ↓
Hybrid Fusion (RRF)
    ↓
Popularity Ranking
    ↓
Reranker (BAAI/bge-reranker-v2-m3)
    ↓
Top 10 Products
    ↓
LLM Summary
    ↓
API Response
```

## 🚀 Cài đặt

### Cài đặt dependencies

```bash
pip install -r requirements.txt
```

### Cấu hình môi trường

Tạo file `.env`:

```bash
QDRANT_URL=http://localhost:6333
QDRANT_COLLECTION=products
OPENAI_API_KEY=your_openai_api_key
OPENAI_MODEL=gpt-3.5-turbo
```

### Khởi động Qdrant

```bash
docker run -p 6333:6333 qdrant/qdrant:latest
```

Hoặc sử dụng docker-compose:

```bash
docker-compose up qdrant
```

## 📊 Index dữ liệu

Chạy script index dữ liệu:

```bash
python scripts/index_data.py
```

Script này sẽ:
1. Đọc dữ liệu từ `Shopee_Crawler/data/pdp_detail.csv`
2. Làm sạch dữ liệu
3. Xây dựng documents
4. Embedding với BAAI/bge-m3
5. Index vào Qdrant
6. Xây dựng BM25 index

## 🔍 Chạy hệ thống

### Chạy FastAPI Backend

```bash
uvicorn app.api.main:app --host 0.0.0.0 --port 8000 --reload
```

### Chạy Streamlit UI

```bash
streamlit run app/ui/streamlit_app.py
```

### Hoặc sử dụng Docker

```bash
docker-compose up
```

## 📡 API Endpoint

### POST /search

Tìm kiếm sản phẩm.

**Request:**
```json
{
  "query": "áo hoodie boxy màu đen",
  "top_k": 10
}
```

**Response:**
```json
{
  "query": "áo hoodie boxy màu đen",
  "summary": "AI-generated summary...",
  "products": [
    {
      "itemid": "123",
      "name": "ZIP HOODIE BOXY",
      "image_url": "https://...",
      "price": 250000,
      "rating": 4.8,
      "sold": 10000,
      "score": 0.95
    }
  ]
}
```

## 📁 Cấu trúc dự án

```
.
├── app/
│   ├── api/              # FastAPI backend
│   │   └── main.py
│   ├── ingestion/        # Data processing
│   │   ├── data_cleaner.py
│   │   └── document_builder.py
│   ├── indexing/         # Vector indexing
│   │   ├── embedder.py
│   │   └── qdrant_manager.py
│   ├── search/           # Search modules
│   │   ├── bm25_index.py
│   │   ├── vector_search.py
│   │   └── hybrid_search.py
│   ├── ranking/          # Ranking modules
│   │   ├── popularity_ranker.py
│   │   ├── final_ranker.py
│   │   └── reranker.py
│   ├── rag/              # RAG generation
│   │   └── product_recommender.py
│   ├── ui/               # Streamlit UI
│   │   └── streamlit_app.py
│   ├── models/           # Data models
│   └── utils/            # Utilities
├── Shopee_Crawler/       # Shopee crawler
├── data/                 # Data directory
├── scripts/              # Indexing scripts
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## 🔧 Tech Stack

- **Backend:** Python, FastAPI
- **Search:** Qdrant, Rank-BM25, Sentence Transformers
- **Embedding Model:** BAAI/bge-m3
- **Reranker:** BAAI/bge-reranker-v2-m3
- **Frontend:** Streamlit
- **Container:** Docker

## 📝 Modules

### Data Cleaning
- Loại bỏ duplicate
- Chuẩn hóa price, sold, rating
- Xử lý missing values

### Document Builder
- Tạo searchable documents
- Thêm metadata cho retrieval

### Embedding
- Batch embedding với BAAI/bge-m3
- Hỗ trợ GPU

### Qdrant Manager
- Quản lý vector database
- Index và search vectors

### BM25 Index
- Lexical search với rank-bm25
- Tokenization với jieba

### Hybrid Search
- Kết hợp BM25 + Vector Search
- Reciprocal Rank Fusion (RRF)

### Popularity Ranking
- Tính popularity score
- Normalize với MinMaxScaler

### Final Ranking
- Kết hợp retrieval + popularity
- Weighted scoring

### Reranker
- Rerank với BAAI/bge-reranker-v2-m3
- Cải thiện relevance

### RAG Generation
- Tóm tắt với OpenAI GPT
- Giải thích lý do lựa chọn

## 🎨 UI

Streamlit UI với:
- Search box
- AI Summary
- Top 10 sản phẩm
- Hình ảnh, giá, rating, sold
- Link đến Shopee

## 🚀 Deployment

### Docker

```bash
docker-compose up -d
```

### Manual

1. Khởi động Qdrant
2. Index dữ liệu
3. Chạy FastAPI backend
4. Chạy Streamlit UI

## 📈 Performance

- Hybrid search kết hợp semantic và lexical
- Reranking cải thiện accuracy
- Popularity ranking boost sản phẩm hot
- AI summary giúp người dùng quyết định

## 🤝 Contributing

1. Fork dự án
2. Tạo branch feature
3. Commit changes
4. Push to branch
5. Create Pull Request

## 📄 License

MIT License
