import streamlit as st
import requests
import os

# Page config
st.set_page_config(
    page_title="Shopee Smart Search",
    page_icon="🔍",
    layout="wide"
)

# API endpoint
API_URL = os.getenv("API_URL", "http://localhost:8000")

def main():
    st.title("🔍 Shopee Smart Search")
    st.markdown("Tìm kiếm sản phẩm Shopee thông minh với AI")
    
    # Initialize session state
    if "query_value" not in st.session_state:
        st.session_state.query_value = ""
    
    # Search box
    query = st.text_input(
        "Nhập từ khóa tìm kiếm:",
        placeholder="Ví dụ: áo hoodie boxy màu đen, quần jean baggy nam...",
        value=st.session_state.query_value,
        key="search_query"
    )
    
    col1, col2 = st.columns([1, 4])
    with col1:
        top_k = st.slider("Số kết quả:", min_value=5, max_value=20, value=10, key="top_k")
    with col2:
        search_button = st.button("Tìm kiếm", type="primary", use_container_width=True)
    
    if search_button and query:
        with st.spinner("Đang tìm kiếm..."):
            try:
                response = requests.post(
                    f"{API_URL}/search",
                    json={"query": query, "top_k": top_k},
                    timeout=30
                )
                
                if response.status_code == 200:
                    data = response.json()
                    display_results(data)
                else:
                    st.error(f"Lỗi: {response.status_code} - {response.text}")
                    
            except requests.exceptions.RequestException as e:
                st.error(f"Lỗi kết nối API: {str(e)}")
    
    # Example queries
    st.markdown("---")
    st.markdown("### Ví dụ tìm kiếm:")
    example_queries = [
        "áo hoodie boxy màu đen",
        "quần jean baggy nam",
        "áo khoác form rộng",
        "giày sneaker trắng",
        "áo thun nam cotton"
    ]
    
    cols = st.columns(len(example_queries))
    for i, example in enumerate(example_queries):
        if cols[i].button(example, key=f"example_{i}"):
            st.session_state.query_value = example
            st.rerun()

def display_results(data):
    """Display search results"""
    
    # AI Summary
    st.markdown("### 🤖 AI Summary")
    st.markdown(data.get("summary", ""))
    
    # Products
    products = data.get("products", [])
    
    if not products:
        st.warning("Không tìm thấy sản phẩm phù hợp.")
        return
    
    st.markdown(f"### 📦 Tìm thấy {len(products)} sản phẩm")
    
    # Display products in grid
    cols_per_row = 2
    for i in range(0, len(products), cols_per_row):
        cols = st.columns(cols_per_row)
        
        for j in range(cols_per_row):
            idx = i + j
            if idx >= len(products):
                break
                
            product = products[idx]
            with cols[j]:
                display_product_card(product)

def display_product_card(product):
    """Display a single product card"""
    
    # Image
    image_url = product.get("image_url", "")
    if image_url:
        st.image(image_url, width=300)
    else:
        st.image("https://via.placeholder.com/300x300?text=No+Image", width=300)
    
    # Name
    name = product.get("name", "N/A")
    st.markdown(f"**{name}**")
    
    # Price
    price = product.get("price", 0)
    # Price might be normalized, try to denormalize
    if price > 1000000:  # Likely normalized value
        price = price / 100000  # Rough denormalization
    st.markdown(f"💰 {price:,.0f} VNĐ")
    
    # Rating and sold
    rating = product.get("rating", 0)
    sold = product.get("sold", 0)
    # Rating should be 1-5, sold should be reasonable
    if rating > 5:
        rating = rating / 10  # Rough denormalization
    if sold > 100000:
        sold = sold / 100  # Rough denormalization
    st.markdown(f"⭐ {rating:.1f}/5 | 🛒 {int(sold):,} đã bán")
    
    # Score
    score = product.get("score", 0)
    st.caption(f"Điểm phù hợp: {score:.4f}")
    
    # Link to Shopee (construct URL)
    itemid = product.get("itemid")
    shopid = product.get("shopid")
    name = product.get("name", "")
    if itemid and shopid and name:
        # Create simple slug from name
        slug = name.replace(" ", "-").replace("/", "-").replace("\\", "-")[:50]
        shopee_url = f"https://shopee.vn/{slug}-i.{shopid}.{itemid}"
        st.link_button("🔗 Xem trên Shopee", shopee_url, use_container_width=True)
    elif itemid and shopid:
        shopee_url = f"https://shopee.vn/i.{shopid}.{itemid}"
        st.link_button("🔗 Xem trên Shopee", shopee_url, use_container_width=True)
    elif itemid:
        shopee_url = f"https://shopee.vn/product-{itemid}"
        st.link_button("🔗 Xem trên Shopee", shopee_url, use_container_width=True)

if __name__ == "__main__":
    main()
