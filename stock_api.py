import requests
import pandas as pd
import os
from datetime import datetime, timedelta
import streamlit as st

# Try to load from .env file if available
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # dotenv not installed, skip
    pass

class StockDataFetcher:
    def __init__(self):
        """Initialize the stock data fetcher with API key from environment"""
        self.api_key = os.getenv("TWELVE_DATA_API_KEY", "demo")
        self.base_url = "https://api.twelvedata.com"
        
        # Rate limiting settings
        self.requests_per_minute = 8  # Free tier limit
        self.last_request_time = None
        
    def _make_request(self, endpoint, params):
        """Make a rate-limited request to the API"""
        # Simple rate limiting
        if self.last_request_time:
            time_since_last = datetime.now() - self.last_request_time
            if time_since_last.total_seconds() < 8:  # Wait at least 8 seconds between requests
                import time
                time.sleep(8 - time_since_last.total_seconds())
        
        url = f"{self.base_url}/{endpoint}"
        params['apikey'] = self.api_key
        
        try:
            response = requests.get(url, params=params, timeout=10)
            self.last_request_time = datetime.now()
            
            if response.status_code == 200:
                data = response.json()
                
                # Check for API errors
                if 'status' in data and data['status'] == 'error':
                    raise Exception(f"API Error: {data.get('message', 'Unknown error')}")
                
                return data
            else:
                raise Exception(f"HTTP Error {response.status_code}: {response.text}")
                
        except requests.exceptions.Timeout:
            raise Exception("Request timeout. Please try again.")
        except requests.exceptions.ConnectionError:
            raise Exception("Connection error. Please check your internet connection.")
        except requests.exceptions.RequestException as e:
            raise Exception(f"Request failed: {str(e)}")
    
    def get_current_price(self, symbol):
        """Get current stock price and basic info"""
        params = {
            'symbol': symbol,
            'interval': '1min',
            'outputsize': 1
        }
        
        try:
            data = self._make_request('time_series', params)
            
            if 'values' in data and len(data['values']) > 0:
                latest = data['values'][0]
                
                # Calculate change and percent change
                current_price = float(latest['close'])
                open_price = float(latest['open'])
                change = current_price - open_price
                percent_change = (change / open_price) * 100 if open_price != 0 else 0
                
                return {
                    'close': current_price,
                    'high': float(latest['high']),
                    'low': float(latest['low']),
                    'volume': int(latest['volume']) if latest['volume'] else None,
                    'change': change,
                    'percent_change': percent_change,
                    'datetime': latest['datetime']
                }
            else:
                return None
                
        except Exception as e:
            st.error(f"Error fetching current price: {str(e)}")
            return None
    
    def get_company_info(self, symbol):
        """Get company name and basic information"""
        params = {
            'symbol': symbol
        }
        
        try:
            data = self._make_request('profile', params)
            
            if 'name' in data:
                return data['name']
            else:
                return None
                
        except Exception:
            # Don't show error for company info as it's not critical
            return None
    
    def get_time_series(self, symbol, interval='1day', outputsize=10):  # Get 10 days to ensure we have 7 trading days
        """Get historical time series data for last 7 trading days"""
        params = {
            'symbol': symbol,
            'interval': interval,
            'outputsize': outputsize
        }
        
        try:
            data = self._make_request('time_series', params)
            
            if 'values' in data and len(data['values']) > 0:
                # Convert to DataFrame
                df = pd.DataFrame(data['values'])
                
                # Convert data types
                df['datetime'] = pd.to_datetime(df['datetime'])
                for col in ['open', 'high', 'low', 'close']:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
                
                df['volume'] = pd.to_numeric(df['volume'], errors='coerce')
                
                # Sort by datetime (oldest first for proper chart display)
                df = df.sort_values('datetime').reset_index(drop=True)
                
                # Filter to trading days only (Monday=0 to Friday=4)
                df = df[df['datetime'].dt.dayofweek < 5]
                
                # Take only the last 7 trading days
                df = df.tail(7).reset_index(drop=True)
                
                return df
            else:
                return pd.DataFrame()
                
        except Exception as e:
            st.error(f"Error fetching time series: {str(e)}")
            return pd.DataFrame()
    
    def get_stock_data(self, symbol):
        """Get complete stock data including current price, company info, and time series"""
        if not symbol:
            raise Exception("Stock symbol is required")
        
        # Validate symbol format
        if not symbol.replace('.', '').replace('-', '').isalnum():
            raise Exception("Invalid stock symbol format")
        
        try:
            # Get current price data
            current_data = self.get_current_price(symbol)
            if not current_data:
                raise Exception(f"No current price data found for symbol '{symbol}'. Please verify the symbol is correct.")
            
            # Get company name (optional)
            company_name = self.get_company_info(symbol)
            
            # Get historical data
            df = self.get_time_series(symbol)
            if df.empty:
                raise Exception(f"No historical data found for symbol '{symbol}'. Please verify the symbol is correct.")
            
            return df, current_data, company_name
            
        except Exception as e:
            # Re-raise with more context
            if "symbol" in str(e).lower() and "not found" in str(e).lower():
                raise Exception(f"Stock symbol '{symbol}' not found. Please check if it's a valid ticker symbol.")
            else:
                raise e
