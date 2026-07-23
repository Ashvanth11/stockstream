import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime, timedelta
import time
from stock_api import StockDataFetcher

# Configure page
st.set_page_config(
    page_title="Stock Price Tracker",
    page_icon="📈",
    layout="wide"
)

# Initialize session state
if 'last_fetch_time' not in st.session_state:
    st.session_state.last_fetch_time = {}
if 'cached_data' not in st.session_state:
    st.session_state.cached_data = {}

def is_cache_valid(symbol, cache_duration_minutes=5):
    """Check if cached data is still valid"""
    if symbol not in st.session_state.last_fetch_time:
        return False
    
    last_fetch = st.session_state.last_fetch_time[symbol]
    return (datetime.now() - last_fetch).total_seconds() < cache_duration_minutes * 60

def get_cached_data(symbol):
    """Get cached data if available and valid"""
    if is_cache_valid(symbol) and symbol in st.session_state.cached_data:
        return st.session_state.cached_data[symbol]
    return None

def cache_data(symbol, data):
    """Cache the fetched data"""
    st.session_state.cached_data[symbol] = data
    st.session_state.last_fetch_time[symbol] = datetime.now()

def create_stock_chart(df, symbol):
    """Create an interactive stock price chart using Plotly"""
    fig = go.Figure()
    
    # Add candlestick chart
    fig.add_trace(go.Candlestick(
        x=df['datetime'],
        open=df['open'],
        high=df['high'],
        low=df['low'],
        close=df['close'],
        name=f"{symbol} Price",
        increasing_line_color='#00C851',
        decreasing_line_color='#FF4444'
    ))
    
    # Update layout
    fig.update_layout(
        title=f"{symbol} - Last 7 Trading Days",
        title_font_size=20,
        xaxis_title="Date",
        yaxis_title="Price (USD)",
        template="plotly_white",
        height=500,
        showlegend=False,
        xaxis_rangeslider_visible=False
    )
    
    # Format x-axis
    fig.update_xaxes(
        tickformat="%m/%d",
        tickmode="auto",
        nticks=7
    )
    
    return fig

def display_stock_metrics(current_data, df, company_name, symbol):
    """Display key stock metrics including current price and 7-day summary"""
    # Current Price Section
    st.markdown("#### Current Price")
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.metric(
            label=f"{company_name} ({symbol})" if company_name else symbol,
            value=f"${current_data['close']:.2f}",
            delta=f"{current_data['change']:.2f} ({current_data['percent_change']:.2f}%)"
        )
    
    # 7-Day Summary Section
    st.markdown("#### 7-Day Summary")
    
    if len(df) > 0:
        # Calculate 7-day metrics
        seven_day_high = df['high'].max()
        seven_day_low = df['low'].min()
        
        # Calculate 7-day change (current price vs 7 days ago)
        oldest_close = df.iloc[0]['close']  # First row is oldest due to sorting
        seven_day_change = current_data['close'] - oldest_close
        seven_day_change_percent = (seven_day_change / oldest_close) * 100 if oldest_close != 0 else 0
        
        # Calculate average volume
        avg_volume = df['volume'].mean() if not df['volume'].isna().all() else None
        
        # Display metrics in columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                label="7-Day High",
                value=f"${seven_day_high:.2f}"
            )
        
        with col2:
            st.metric(
                label="7-Day Low", 
                value=f"${seven_day_low:.2f}"
            )
        
        with col3:
            st.metric(
                label="7-Day Change",
                value=f"${seven_day_change:.2f}",
                delta=f"{seven_day_change_percent:.2f}%"
            )
        
        with col4:
            st.metric(
                label="Avg Volume",
                value=f"{avg_volume:,.0f}" if avg_volume else "N/A"
            )
    else:
        st.warning("No 7-day data available for summary metrics.")

def main():
    # App header
    st.title("📈 Stock Price Tracker")
    st.markdown("Get real-time stock prices and 7-day charts powered by Twelve Data API")
    
    # Initialize the stock data fetcher
    fetcher = StockDataFetcher()
    
    # Sidebar for input
    with st.sidebar:
        st.header("Stock Symbol")
        symbol = st.text_input(
            "Enter stock symbol:",
            value="AAPL",
            placeholder="e.g., AAPL, GOOGL, TSLA",
            help="Enter a valid stock ticker symbol"
        ).upper().strip()
        
        st.markdown("---")
        
        # Popular symbols for quick access
        st.subheader("Popular Stocks")
        popular_symbols = ["AAPL", "GOOGL", "MSFT", "AMZN", "TSLA", "META", "NVDA", "NFLX"]
        
        cols = st.columns(2)
        for i, pop_symbol in enumerate(popular_symbols):
            col = cols[i % 2]
            if col.button(pop_symbol, key=f"btn_{pop_symbol}"):
                symbol = pop_symbol
                st.rerun()
        
        st.markdown("---")
        st.markdown("💡 **Tip:** Data is cached for 5 minutes to improve performance")
    
    # Main content area
    if symbol:
        # Check for cached data first
        cached_result = get_cached_data(symbol)
        
        if cached_result:
            st.info("📋 Using cached data (refreshes every 5 minutes)")
            df, current_data, company_name = cached_result
        else:
            # Show loading spinner
            with st.spinner(f"Fetching data for {symbol}..."):
                try:
                    # Fetch stock data
                    df, current_data, company_name = fetcher.get_stock_data(symbol)
                    
                    if df is not None and current_data is not None:
                        # Cache the successful result
                        cache_data(symbol, (df, current_data, company_name))
                        st.success(f"✅ Data fetched successfully for {symbol}")
                        
                        # Small delay to show success message
                        time.sleep(0.5)
                    else:
                        st.error("❌ Failed to fetch stock data. Please check the symbol and try again.")
                        return
                        
                except Exception as e:
                    st.error(f"❌ Error fetching data: {str(e)}")
                    st.info("💡 Please check your internet connection and API key configuration.")
                    return
        
        # Display metrics
        st.markdown("### Key Metrics")
        display_stock_metrics(current_data, df, company_name, symbol)
        
        st.markdown("---")
        
        # Display chart
        st.markdown("### Last 7 Trading Days Chart")
        
        if len(df) > 0:
            # Create and display the chart
            fig = create_stock_chart(df, symbol)
            st.plotly_chart(fig, use_container_width=True)
            
            # Display data table (expandable)
            with st.expander("📊 View Raw Data"):
                # Format the dataframe for display
                display_df = df.copy()
                display_df['datetime'] = pd.to_datetime(display_df['datetime']).dt.strftime('%Y-%m-%d')
                display_df = display_df.round(2)
                
                st.dataframe(
                    display_df,
                    use_container_width=True,
                    hide_index=True
                )
        else:
            st.warning("⚠️ No chart data available for the selected period.")
        
        # API info
        st.markdown("---")
        st.markdown("*Data provided by [Twelve Data API](https://twelvedata.com/)*")
        
    else:
        # Welcome message when no symbol is entered
        st.info("👈 Enter a stock symbol in the sidebar to get started!")
        
        st.markdown("### How to use:")
        st.markdown("""
        1. **Enter a stock symbol** (e.g., AAPL, GOOGL, TSLA) in the sidebar
        2. **View real-time metrics** including current price, high, low, and volume
        3. **Analyze the last 7 trading days** with interactive candlestick visualization
        4. **Click popular stocks** for quick access to trending symbols
        """)
        
        st.markdown("### Features:")
        st.markdown("""
        - 📈 **Real-time stock data** from Twelve Data API
        - 🕐 **Last 7 trading days** with candlestick charts
        - 📊 **Key metrics** display with price changes
        - 🔄 **Smart caching** to reduce API calls
        - 📱 **Responsive design** that works on all devices
        """)

if __name__ == "__main__":
    main()
