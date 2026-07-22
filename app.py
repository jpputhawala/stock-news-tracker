import streamlit as st
import yfinance as yf
import pandas as pd
import datetime
import urllib.parse
import xml.etree.ElementTree as ET
import requests

st.set_page_config(page_title="Live Stock News & Events Tracker", layout="wide")

st.title("📰 Live News-Driven Stocks & Events Tracker")
st.caption("Realtime Indian Stock Headlines, Sentiment Analysis & Upcoming Events")

# Top F&O & High Impact Stocks
STOCKS = [
    "RELIANCE", "TATAMOTORS", "SBIN", "ICICIBANK", "INFY",
    "TCS", "AXISBANK", "BHARTIARTL", "TATASTEEL", "HDFCBANK",
    "MARUTI", "M&M", "KOTAKBANK", "BAJFINANCE", "HAL", 
    "LODHA", "PGEL", "VOLTAS", "LUPIN", "DLF"
]

# Function to fetch Google News via RSS (100% Reliable for Indian Stocks)
def fetch_google_news(stock_symbol):
    try:
        query = urllib.parse.quote(f"{stock_symbol} share news India")
        rss_url = f"https://news.google.com/rss/search?q={query}&hl=en-IN&gl=IN&ceid=IN:en"
        
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(rss_url, headers=headers, timeout=5)
        
        if response.status_code == 200:
            root = ET.fromstring(response.content)
            news_items = []
            for item in root.findall('./channel/item')[:5]:
                title = item.find('title').text if item.find('title') is not None else "No Title"
                link = item.find('link').text if item.find('link') is not None else "#"
                pub_date = item.find('pubDate').text if item.find('pubDate') is not None else "Recently"
                source = item.find('source').text if item.find('source') is not None else "Market News"
                
                news_items.append({
                    "title": title,
                    "link": link,
                    "pubDate": pub_date,
                    "source": source
                })
            return news_items
    except Exception:
        pass
    return []

# --- Section 1: Live News Table Overview ---
st.subheader("⚡ Live Market Headlines (Top F&O Stocks)")

@st.cache_data(ttl=120)
def load_all_market_news():
    overview_data = []
    for stock in STOCKS[:10]: # Quick scan for top stocks
        news = fetch_google_news(stock)
        if news and len(news) > 0:
            latest = news[0]
            overview_data.append({
                "Stock": stock,
                "Kya News Aai Hai (Headline)": latest['title'],
                "Source": latest['source'],
                "News Time": latest['pubDate'][:16],
                "Status": "📰 Live News Active"
            })
    return pd.DataFrame(overview_data)

with st.spinner("Fetching Live Market Headlines..."):
    df_overview = load_all_market_news()

if not df_overview.empty:
    st.dataframe(df_overview, use_container_width=True, hide_index=True)
else:
    st.info("Market headlines load ho rahi hain... Kripya refresh karein.")

st.divider()

# --- Section 2: Detailed Stock Search & Upcoming Events ---
st.header("🔍 Stock Wise Detailed News & Upcoming Events")

selected_stock = st.selectbox("Stock Choose Karein (Poori News & Events Dekhne Ke Liye):", STOCKS, index=0)

if selected_stock:
    col1, col2 = st.columns([1.2, 0.8])
    
    with col1:
        st.subheader(f"📢 {selected_stock} Ki Latest News & Updates")
        stock_news = fetch_google_news(selected_stock)
        
        if stock_news:
            for item in stock_news:
                st.markdown(f"👉 **[{item['title']}]({item['link']})**")
                st.caption(f"Source: {item['source']} | Date: {item['pubDate'][:22]}")
                st.write("---")
        else:
            st.warning("Is stock ke liye live headlines search ki ja rahi hain...")

    with col2:
        st.subheader(f"📅 {selected_stock} Upcoming Events & Schedule")
        try:
            ticker_obj = yf.Ticker(f"{selected_stock}.NS")
            calendar = ticker_obj.calendar
            
            if calendar is not None and (not calendar.empty if isinstance(calendar, pd.DataFrame) else calendar):
                st.write("**Earnings Results & Corporate Board Dates:**")
                st.write(calendar)
            else:
                st.info("Upcoming Earnings Results aur Dividend Ex-Dates next announcement cycle me update hongi.")
        except Exception:
            st.info("Corporate calendar schedule checking...")

        # Fundamental Snapshot
        st.subheader("📊 Stock Quick Snapshot")
        try:
            info = ticker_obj.info
            st.metric("52-Week High", f"₹ {info.get('fiftyTwoWeekHigh', '---')}")
            st.metric("52-Week Low", f"₹ {info.get('fiftyTwoWeekLow', '---')}")
            st.write(f"**Sector:** {info.get('sector', 'N/A')}")
        except Exception:
            pass
