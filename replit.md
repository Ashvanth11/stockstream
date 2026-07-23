# Stock Price Tracker Application

## Overview

This is a Streamlit-based stock price tracker application that provides real-time stock data visualization using interactive charts. The application fetches stock data from the Twelve Data API and displays it in a user-friendly web interface with caching mechanisms for improved performance. The app specifically shows the last 7 trading days (excluding weekends and holidays) rather than calendar days.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

The application follows a simple two-tier architecture:

1. **Frontend Layer**: Streamlit web interface for user interaction and data visualization
2. **Data Layer**: External API integration with Twelve Data for stock market data

The system is designed as a standalone web application without a traditional backend database, relying on session-based caching and external API calls for data retrieval.

## Key Components

### Frontend (app.py)
- **Technology**: Streamlit framework for rapid web app development
- **Visualization**: Plotly for interactive candlestick charts
- **Metrics Display**: Comprehensive metrics showing current price, company info, and 7-day summary statistics
- **Caching**: Session-based caching with configurable TTL (5 minutes default)
- **Layout**: Wide layout configuration optimized for chart display

### Data Fetcher (stock_api.py)
- **API Integration**: Twelve Data API for stock market data
- **Trading Days Focus**: Filters data to show only trading days (Monday-Friday), excluding weekends
- **Rate Limiting**: Built-in rate limiting (8 requests per minute) to comply with free tier limits
- **Error Handling**: Comprehensive error handling for network issues and API errors
- **Request Management**: Timeout handling and connection error recovery

### Session State Management
- **Caching Strategy**: In-memory caching using Streamlit's session state
- **Cache Validation**: Time-based cache invalidation (5-minute TTL)
- **Data Persistence**: Session-scoped data persistence for improved user experience

## Data Flow

1. **User Input**: User selects stock symbol through Streamlit interface
2. **Cache Check**: Application checks if valid cached data exists for the symbol
3. **API Call**: If cache miss or expired, fetches fresh data from Twelve Data API
4. **Data Processing**: Raw API response is processed into pandas DataFrame and filtered to show only trading days
5. **Trading Day Filter**: Removes weekends (Saturday/Sunday) and takes the last 7 trading days
6. **Visualization**: Processed data is rendered as interactive Plotly candlestick chart
7. **Caching**: Fresh data is cached with timestamp for future requests

## External Dependencies

### Core Libraries
- **Streamlit**: Web application framework
- **Plotly**: Interactive charting library
- **Pandas**: Data manipulation and analysis
- **Requests**: HTTP library for API calls

### External Services
- **Twelve Data API**: Primary data source for stock market information
  - Free tier: 8 requests per minute limit
  - Requires API key (configurable via environment variable)
  - Fallback to demo mode if API key not provided

### Environment Configuration
- `TWELVE_DATA_API_KEY`: API key for Twelve Data service (optional, defaults to "demo")

## Deployment Strategy

### Development Environment
- **Local Development**: Direct Streamlit execution (`streamlit run app.py`)
- **Dependencies**: Requirements managed through standard Python packaging

### Production Considerations
- **Environment Variables**: API key configuration through environment variables
- **Rate Limiting**: Built-in API rate limiting to prevent quota exhaustion
- **Error Resilience**: Graceful error handling for network and API failures
- **Caching**: Session-based caching to reduce API calls and improve performance

### Scalability Limitations
- **Session-based Caching**: Limited to single-user sessions, not shared across users
- **API Rate Limits**: Free tier restrictions may limit concurrent users
- **No Persistent Storage**: Data is not stored persistently, requiring fresh API calls on app restart

The application is designed for simplicity and rapid deployment, making it ideal for personal use or small-scale demonstrations. For production use with multiple users, consider upgrading to a paid API tier and implementing persistent caching solutions.