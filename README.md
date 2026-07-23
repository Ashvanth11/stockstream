# Stock Price Tracker

A Streamlit web application that displays real-time stock price data and 7-day trading charts using the Twelve Data API.

## Features

- 📈 Real-time stock price tracking
- 📊 Interactive 7-day trading charts (excludes weekends)
- 💼 Comprehensive metrics including current price, 7-day highs/lows, and volume
- 🔄 Smart caching to reduce API calls
- 📱 Responsive design

## Setup Instructions

### 1. Install Dependencies

```bash
pip install streamlit plotly pandas requests
```

### 2. Get Your Free API Key

1. Visit [Twelve Data](https://twelvedata.com/pricing)
2. Click "Get Free API Key"
3. Sign up with your email
4. Copy your API key

### 3. Set Up Your API Key

Choose one of these methods:

#### Option A: Environment Variable (Recommended)

**Windows:**
```cmd
set TWELVE_DATA_API_KEY=your_api_key_here
streamlit run app.py
```

**Mac/Linux:**
```bash
export TWELVE_DATA_API_KEY=your_api_key_here
streamlit run app.py
```

#### Option B: .env File

1. Create a `.env` file in the project directory:
```
TWELVE_DATA_API_KEY=your_api_key_here
```

2. Install python-dotenv:
```bash
pip install python-dotenv
```

3. The app will automatically load the key from the .env file

#### Option C: Direct in Terminal

**Windows:**
```cmd
set TWELVE_DATA_API_KEY=your_api_key_here && streamlit run app.py
```

**Mac/Linux:**
```bash
TWELVE_DATA_API_KEY=your_api_key_here streamlit run app.py
```

### 4. Run the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## Usage

1. Enter a stock symbol (e.g., AAPL, GOOGL, TSLA) in the sidebar
2. View current price and daily change
3. Analyze 7-day summary metrics
4. Explore the interactive trading chart
5. Use popular stock buttons for quick access

## API Limits

The free Twelve Data API provides:
- 800 API calls per day
- 8 requests per minute
- Access to all major stock exchanges

## Troubleshooting

- **"API Error: demo key"**: You need to set up your own API key (see setup instructions)
- **"No data found"**: Check if the stock symbol is valid
- **Rate limit errors**: Wait a few seconds between requests

## Files

- `app.py`: Main Streamlit application
- `stock_api.py`: API integration and data fetching
- `.streamlit/config.toml`: Streamlit configuration