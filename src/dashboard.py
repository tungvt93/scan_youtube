import streamlit as st
import pandas as pd
import json
from src.database import SessionLocal
from src.models import Video, Channel
from src.config import REGION_CODES, CATEGORY_IDS
from src.manual_scanner import run_manual_scan

# Must be the first streamlit command
st.set_page_config(
    page_title="Antigravity Trending Dashboard",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Premium Dark Mode UI
st.markdown("""
<style>
    /* Main Background & Text */
    .stApp {
        background-color: #0d1117;
        color: #c9d1d9;
    }
    
    /* Headings */
    h1, h2, h3 {
        color: #58a6ff !important;
        font-family: 'Inter', sans-serif;
    }
    
    /* KPI Metric Cards */
    div[data-testid="stMetricValue"] {
        color: #3fb950;
        font-size: 2.5rem;
        font-weight: bold;
    }
    
    /* DataFrame Styling */
    .stDataFrame {
        border-radius: 8px;
        overflow: hidden;
        border: 1px solid #30363d;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #161b22;
        border-right: 1px solid #30363d;
    }
    [data-testid="stSidebar"] label, [data-testid="stSidebar"] p, [data-testid="stSidebar"] span, [data-testid="stSidebar"] div {
        color: #c9d1d9 !important;
    }
    /* Ngoại trừ chữ bên trong nút bấm (button) hoặc text input của Streamlit để giữ nguyên nền trắng chữ đen */
    [data-testid="stSidebar"] input {
        color: #000000 !important;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=300) # Cache data for 5 minutes to reduce DB load
def load_data():
    db = SessionLocal()
    try:
        # Join Video and Channel
        videos = db.query(Video).all()
        data = []
        for v in videos:
            data.append({
                "video_id": v.id,
                "title": v.title,
                "channel_name": v.channel.title if v.channel else "Unknown",
                "subscriber_count": v.channel.subscriber_count if v.channel else 0,
                "avg_upload_interval_hours": v.channel.avg_upload_interval_hours if v.channel else None,
                "views": v.views,
                "likes": v.likes,
                "comments": v.comments,
                "ai_score": v.ai_score or 0,
                "published_at": v.published_at,
                "region": v.region or "Unknown",
                "search_keyword": v.search_keyword or "Organic",
                "ai_keywords": json.dumps(v.ai_keywords) if v.ai_keywords else ""
            })
        df = pd.DataFrame(data)
        return df
    finally:
        db.close()

def main():
    st.title("🚀 YouTube Trending & AI Analysis Dashboard")
    st.markdown("Monitor high-performing videos discovered by AI-driven deep search.")

    df = load_data()
    
    if df.empty:
        st.warning("No data found in the database. Please wait for the scheduler to finish its first run.")
        
    # --- SIDEBAR: MANUAL SCAN ---
    st.sidebar.header("⚡ Quét Thủ Công")
    with st.sidebar.expander("Cấu hình & Quét", expanded=False):
        with st.form("manual_scan_form"):
            scan_regions = st.multiselect("Quốc gia", options=REGION_CODES, default=["US"])
            scan_categories_names = st.multiselect("Danh mục", options=list(CATEGORY_IDS.keys()), default=["Gaming", "Entertainment"])
            scan_min_views = st.number_input("Min Views", min_value=0, value=100000, step=10000)
            scan_max_subs = st.number_input("Max Followers", min_value=0, value=500000, step=10000)
            scan_days_ago = st.number_input("Tối đa (Ngày) trước", min_value=1, value=7, step=1)
            scan_use_ai = st.checkbox("Sử dụng AI phân tích (Tiêu tốn API & Chậm hơn)", value=False)
            
            submit_scan = st.form_submit_button("Bắt đầu Scan 🚀")
            
        if submit_scan:
            if not scan_regions:
                st.warning("Vui lòng chọn ít nhất 1 quốc gia!")
            elif not scan_categories_names:
                st.warning("Vui lòng chọn ít nhất 1 danh mục!")
            else:
                # Convert selected category names to category IDs
                selected_cat_ids = [CATEGORY_IDS[name] for name in scan_categories_names]
                
                with st.spinner(f"Đang quét dữ liệu cho {len(scan_regions)} quốc gia và {len(selected_cat_ids)} danh mục..."):
                    try:
                        processed, saved = run_manual_scan(
                            regions=scan_regions,
                            categories=selected_cat_ids,
                            min_views=scan_min_views,
                            max_subs=scan_max_subs,
                            days_ago=scan_days_ago,
                            use_ai=scan_use_ai
                        )
                        st.success(f"Hoàn tất! Xử lý {processed} video, nạp {saved} video thoả mãn vào DB.")
                        load_data.clear() # Clear cache to show new data
                        st.rerun()
                    except Exception as e:
                        st.error(f"Lỗi: {e}")

    # --- SIDEBAR FILTERS ---
    st.sidebar.header("🔍 Filters")
    
    min_views = st.sidebar.slider(
        "Lượng Views Tối Thiểu", 
        min_value=0, 
        max_value=int(df['views'].max()) if not df.empty else 1000000, 
        value=100000,
        step=50000
    )
    
    min_ai_score = st.sidebar.slider(
        "Điểm AI Tối Thiểu", 
        min_value=0, 
        max_value=100, 
        value=0,
        step=5
    )
    
    # Region filter
    regions = df['region'].unique().tolist()
    selected_regions = st.sidebar.multiselect(
        "Khu vực (Region)",
        options=regions,
        default=regions
    )
    
    # Filter Data
    filtered_df = df[(df['views'] >= min_views) & (df['ai_score'] >= min_ai_score) & (df['region'].isin(selected_regions))]
    
    # --- KPI CARDS ---
    st.markdown("### 📊 Tổng quan (KPIs)")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric(label="Tổng số Video đã quét", value=f"{len(df):,}")
    with col2:
        st.metric(label="Video đạt tiêu chí lọc", value=f"{len(filtered_df):,}")
    with col3:
        avg_score = filtered_df['ai_score'].mean() if not filtered_df.empty else 0
        st.metric(label="Điểm AI trung bình (Lọc)", value=f"{avg_score:.1f}")

    st.markdown("---")
    
    # --- CHARTS ---
    st.markdown("### 📈 Biểu đồ Lượng View Top Videos")
    if not filtered_df.empty:
        # Sort by views and take top 20
        top_videos = filtered_df.sort_values(by='views', ascending=False).head(20)
        # Create a chart mapping Title to Views
        st.bar_chart(data=top_videos, x='title', y='views', color='#58a6ff', use_container_width=True)
    else:
        st.info("Không có dữ liệu để vẽ biểu đồ.")

    # --- DATA TABLE ---
    st.markdown("### 📑 Dữ liệu chi tiết")
    if not filtered_df.empty:
        # Format columns for display
        display_df = filtered_df[['title', 'channel_name', 'subscriber_count', 'avg_upload_interval_hours', 'views', 'likes', 'published_at', 'region']].copy()
        
        # Đảm bảo kiểu dữ liệu là số nguyên
        display_df['views'] = pd.to_numeric(display_df['views']).fillna(0).astype(int)
        display_df['likes'] = pd.to_numeric(display_df['likes']).fillna(0).astype(int)
        display_df['subscriber_count'] = pd.to_numeric(display_df['subscriber_count']).fillna(0).astype(int)
        display_df['avg_upload_interval_hours'] = pd.to_numeric(display_df['avg_upload_interval_hours']).fillna(0.0)
        
        # Add clickable link
        display_df['link'] = "https://youtube.com/watch?v=" + filtered_df['video_id']
        
        # Định dạng phân cách hàng nghìn (dấu phẩy) nhưng vẫn giữ được khả năng Sort
        styled_df = display_df.style.format({
            'views': '{:,}',
            'likes': '{:,}',
            'subscriber_count': '{:,}',
            'avg_upload_interval_hours': '{:.1f}'
        })
        
        st.dataframe(
            styled_df,
            column_config={
                "link": st.column_config.LinkColumn("Watch URL"),
                "avg_upload_interval_hours": st.column_config.NumberColumn("Upload Interval (Hrs)")
            },
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Chưa có video nào thỏa mãn tiêu chí.")

if __name__ == "__main__":
    main()
