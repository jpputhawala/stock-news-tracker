import streamlit as st
import yfinance as yf
import pandas as pd
import datetime

st.set_page_config(page_title="Stock News & Events Tracker", layout="wide")

st.title("📰 News-Driven Stocks & Corporate Events Hub")
st.caption("Track live news, stock headlines & upcoming earnings/corporate events")

# Major F&O & News Stocks List
NEWS_STOCKS = [
    "RELIANCE.NS", "TATAMOTORS.NS", "SBIN.NS", "ICICIBANK.NS", "INFY.NS",
    "TCS.NS", "AXISBANK.NS", "BHARTIARTL.NS", "TATASTEEL.NS", "HDFCBANK.NS",
    "MARUTI.NS", "M&M.NS", "KOTAKBANK.NS", "BAJFINANCE.NS", "HAL.NS", 
    "LODHA.NS", "PGEL.NS", "VOLTAS.NS", "LUPIN.NS", "DLF.NS"
]

# Section 1: Overview Table of All News Stocks
st.subheader("⚡ Quick Overview: Stocks with Active News")

@st.cache_data(ttl=300)
def fetch_all_stock_news():
    news_summary = []
    for stock in NEWS_STOCKS:
        try:
            stk_obj = yf.Ticker(stock)
            n_list = stk_obj.news
            if n_list and len(n_list) > 0:
                top_item = n_list[0]
                headline = top_item.get('title', 'Headline available')
                pub_by = top_item.get('publisher', 'News Source')
                pub_time = top_item.get('providerPublishTime', None)
                
                time_str = datetime.datetime.fromtimestamp(pub_time).strftime('%d %b, %I:%M %p') if pub_time else "Recently"
                
                news_summary.append({
                    "Stock": stock.replace(".NS", ""),
                    "Latest News Headline": headline,
                    "Source": pub_by,
                    "Published Time": time_str,
                    "Status": "📰 Active News"
                })
        except Exception:
            continue
    return pd.DataFrame(news_summary)

df_news_all = fetch_all_stock_news()
if not df_news_all.empty:
    st.dataframe(df_news_all, use_container_width=True, hide_index=True)
else:
    st.info("News data load ho raha hai...")

st.divider()

# Section 2: Detailed News & Event Tracker for Selected Stock
st.header("🔍 Stock-Specific News & Upcoming Events Detector")

selected_symbol = st.selectbox("Stock Select Karein (News & Events Dekhne Ke Liye):", [s.replace(".NS", "") for s in NEWS_STOCKS])

if selected_symbol:
    ticker = f"{selected_symbol}.NS"
    t_obj = yf.Ticker(ticker)

    col1, col2 = st.columns([1, 1])

    with col1:
        st.markdown(f"### 📢 Kya News Aai Hai ({selected_symbol})")
        try:
            news_items = t_obj.news
            if news_items and len(news_items) > 0:
                for item in news_items[:6]:
                    title = item.get('title', 'No Headline')
                    publisher = item.get('publisher', 'Market Source')
                    link = item.get('link', '#')
                    pub_time = item.get('providerPublishTime', None)
                    
                    time_str = datetime.datetime.fromtimestamp(pub_time).strftime('%d %b, %I:%M %p') if pub_time else "Recently"

                    st.markdown(f"👉 **[{title}]({link})**")
                    st.caption(f"Source: {publisher} | Time: {time_str}")
                    st.write("---")
            else:
                st.info("Is stock ke liye abhi koi fresh news headlines nahi mili.")
        except Exception:
            st.error("News fetch karne me dikkat hui.")

    with col2:
        st.markdown(f"### 📅 Aage Kya Events/News Aane Wali Hai")
        try:
            calendar = t_obj.calendar
            if calendar is not None and (not calendar.empty if isinstance(calendar, pd.DataFrame) else calendar):
                st.write("**Upcoming Earnings & Board Meeting Dates:**")
                st.write(calendar)
            else:
                st.info(f"Upcoming Earnings Results ya Dividend Ex-Dates announcement queue me hain.")
        except Exception:
            st.info("Event details fetch ho rahi hain.")
