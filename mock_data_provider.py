#!/usr/bin/env python3
"""Mock Data Provider for testing when IBKR is not available"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional, Dict

from data_provider import MarketDataProvider

class MockDataProvider(MarketDataProvider):
    """Mock data provider for testing"""
    
    def __init__(self):
        self.mock_prices = {
            'AAPL': 180.0,
            'MSFT': 400.0,
            'GOOGL': 150.0,
            'NVDA': 850.0,
            'TSLA': 250.0,
            'SPY': 450.0,
            'QQQ': 380.0,
            'META': 480.0,
            'AMZN': 170.0
        }
    
    def get_historical_data(self, symbol: str, period: str) -> Optional[pd.DataFrame]:
        """Generate mock historical data"""
        base_price = self.mock_prices.get(symbol, 100.0)
        
        # Generate dates
        end_date = datetime.now()
        days = 252 if '1Y' in period else 63 if '3M' in period else 126
        dates = pd.date_range(end=end_date, periods=days, freq='D')
        
        # Generate mock OHLCV data
        np.random.seed(hash(symbol) % 1000)  # Consistent data for same symbol
        returns = np.random.normal(0.0005, 0.02, days)
        prices = base_price * np.exp(np.cumsum(returns))
        
        data = {
            'date': dates,
            'open': prices * (1 + np.random.uniform(-0.01, 0.01, days)),
            'high': prices * (1 + np.abs(np.random.uniform(0, 0.02, days))),
            'low': prices * (1 - np.abs(np.random.uniform(0, 0.02, days))),
            'close': prices,
            'volume': np.random.uniform(10000000, 50000000, days).astype(int)
        }
        
        df = pd.DataFrame(data)
        df.set_index('date', inplace=True)
        
        return df
    
    def get_connection_status(self) -> Dict:
        """Get mock connection status"""
        return {
            'connected': True,
            'provider': 'Mock Data Provider',
            'message': 'Using mock data for testing'
        }
    
    def is_connected(self) -> bool:
        """Always connected"""
        return True
    
    @property
    def provider_name(self) -> str:
        """Provider name"""
        return "Mock Data Provider"
    
    def disconnect(self):
        """No-op for mock provider"""
        pass