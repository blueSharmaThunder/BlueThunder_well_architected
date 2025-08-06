#!/usr/bin/env python3
"""
Analysis Engine Interface - Facade Pattern
This module defines the interface for market analysis engines
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
import pandas as pd
from datetime import datetime

class AnalysisResult:
    """Standard result format for all analysis engines"""
    def __init__(self, symbol: str):
        self.symbol = symbol
        self.timestamp = datetime.now()
        self.current_price = None
        self.signal = None  # BUY, SELL, HOLD
        self.confidence = None  # HIGH, MEDIUM, LOW
        self.technical_indicators = {}
        self.price_targets = {}
        self.predictions = {}
        self.error = None
        
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'symbol': self.symbol,
            'timestamp': self.timestamp.isoformat(),
            'current_price': self.current_price,
            'signal': self.signal,
            'confidence': self.confidence,
            'technical_indicators': self.technical_indicators,
            'price_targets': self.price_targets,
            'predictions': self.predictions,
            'error': self.error
        }

class MarketAnalysisEngine(ABC):
    """Abstract base class for market analysis engines"""
    
    def __init__(self, data_provider=None):
        """Initialize with optional data provider"""
        self.data_provider = data_provider
    
    @abstractmethod
    def analyze(self, symbol: str, period: str = '1 Y') -> AnalysisResult:
        """Analyze a single symbol"""
        pass
    
    def get_market_data(self, symbol: str, period: str) -> Optional[pd.DataFrame]:
        """Get historical market data from the configured provider"""
        if self.data_provider is None:
            raise ValueError("No data provider configured")
        return self.data_provider.get_historical_data(symbol, period)
    
    @abstractmethod
    def calculate_technical_indicators(self, df: pd.DataFrame) -> Dict:
        """Calculate technical indicators"""
        pass
    
    @abstractmethod
    def generate_signal(self, indicators: Dict) -> tuple[str, str]:
        """Generate trading signal and confidence"""
        pass
    
    @abstractmethod
    def calculate_price_targets(self, df: pd.DataFrame, indicators: Dict) -> Dict:
        """Calculate price targets"""
        pass
    
    def analyze_multiple(self, symbols: List[str], period: str = '1 Y') -> List[AnalysisResult]:
        """Analyze multiple symbols"""
        results = []
        for symbol in symbols:
            result = self.analyze(symbol, period)
            results.append(result)
        return results