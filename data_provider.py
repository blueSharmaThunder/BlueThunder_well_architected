#!/usr/bin/env python3
"""
Data Provider Interface - Clean separation of data sources from analysis logic
Following SOLID principles and facade pattern
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict
import pandas as pd
from datetime import datetime


class MarketDataProvider(ABC):
    """Abstract interface for market data providers"""
    
    @abstractmethod
    def get_historical_data(self, symbol: str, period: str) -> Optional[pd.DataFrame]:
        """
        Get historical market data for a symbol
        
        Args:
            symbol: Stock symbol (e.g., 'AAPL')
            period: Time period (e.g., '1 Y', '3 M')
            
        Returns:
            DataFrame with columns: date (index), open, high, low, close, volume
            None if data unavailable
        """
        pass
    
    @abstractmethod
    def get_connection_status(self) -> Dict:
        """Get connection status information"""
        pass
    
    @abstractmethod
    def is_connected(self) -> bool:
        """Check if provider is connected and ready"""
        pass
    
    @property
    @abstractmethod
    def provider_name(self) -> str:
        """Get provider name for identification"""
        pass


class DataProviderConfig:
    """Configuration for data providers"""
    def __init__(self, provider_type: str = 'ibkr', **kwargs):
        self.provider_type = provider_type
        self.config = kwargs