---
title: Shopee Smart Search
emoji: 🛍️
colorFrom: blue
colorTo: purple
sdk: streamlit
sdk_version: 1.28.0
app_file: app.py
pinned: false
license: mit
---

# Shopee Smart Search

Hệ thống tìm kiếm sản phẩm Shopee thông minh với AI.

## Tính năng
- Hybrid Search (BM25 + Vector Search)
- AI Summary với OpenAI GPT-3.5
- Re-ranking với CrossEncoder
- Relevance Detection

## Cách sử dụng
1. Nhập từ khóa tìm kiếm
2. Xem kết quả với AI summary
3. Click vào link Shopee để mua

## Tech Stack
- Streamlit
- FastAPI
- Qdrant
- BAAI/bge-m3
- OpenAI GPT-3.5
