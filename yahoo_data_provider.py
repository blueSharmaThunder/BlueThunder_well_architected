#!/usr/bin/env python3
"""
Yahoo Finance Data Provider - Free market data source implementation
"""

import pandas as pd
from typing import Optional, Dict
import yfinance as yf
from datetime import datetime

from data_provider import MarketDataProvider


class YahooDataProvider(MarketDataProvider):
    """Yahoo Finance data provider implementation"""
    
    def __init__(self):
        self._last_fetch_time = None
        self._last_error = None
        
    def get_historical_data(self, symbol: str, period: str) -> Optional[pd.DataFrame]:
        """Get historical data from Yahoo Finance"""
        try:
            # Convert period format to yfinance format
            period_map = {
                '3 M': '3mo',
                '6 M': '6mo',
                '1 Y': '1y',
                '2 Y': '2y',
                '3 Y': '3y',
                '5 Y': '5y'
            }
            yf_period = period_map.get(period, '1y')
            
            # Fetch data
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=yf_period)
            
            if df.empty:
                self._last_error = f"No data returned for {symbol}"
                return None
            
            # Standardize column names to lowercase
            df.columns = [col.lower() for col in df.columns]
            
            # Select and rename columns to match standard format
            standard_df = pd.DataFrame({
                'open': df['open'],
                'high': df['high'],
                'low': df['low'],
                'close': df['close'],
                'volume': df['volume']
            }, index=df.index)
            
            # Ensure index is datetime
            standard_df.index = pd.to_datetime(standard_df.index)
            standard_df.index.name = 'date'
            
            self._last_fetch_time = datetime.now()
            self._last_error = None
            
            return standard_df
            
        except Exception as e:
            self._last_error = str(e)
            print(f"Error getting Yahoo data for {symbol}: {e}")
            return None
    
    def get_connection_status(self) -> Dict:
        """Get Yahoo Finance connection status"""
        # Yahoo Finance doesn't require connection, always available
        return {
            'connected': True,
            'provider': self.provider_name,
            'data_source': 'Yahoo Finance API',
            'last_fetch': self._last_fetch_time.isoformat() if self._last_fetch_time else None,
            'last_error': self._last_error,
            'rate_limit': 'No official limit, be respectful'
        }
    
    def is_connected(self) -> bool:
        """Yahoo Finance is always available (internet permitting)"""
        return True
    
    @property
    def provider_name(self) -> str:
        """Provider name"""
        return "Yahoo Finance"