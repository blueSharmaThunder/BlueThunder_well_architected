#!/usr/bin/env python3
"""
HumanMachineRelation Engine - Facade Pattern Implementation
Integrates human time-of-day patterns, machine volume/gamma, and out-of-box technicals
"""

from typing import Dict, List, Any, Optional
import pandas as pd
from datetime import datetime, timedelta
import numpy as np
from xgboost import XGBClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import scipy.stats as stats
import requests
from bs4 import BeautifulSoup
from textblob import TextBlob
import pytz  # For time zones

from analysis_engine import MarketAnalysisEngine, AnalysisResult

class HumanMachineRelationEngine(MarketAnalysisEngine):
    """Concrete implementation with human-machine relation weighting"""
    
    def __init__(self, data_provider=None):
        """Initialize with optional data provider"""
        super().__init__(data_provider)
        self.model_cache = {}  # Cache models
        self.symbol = None  # Will be set during analyze
    
    def calculate_technical_indicators(self, df: pd.DataFrame) -> Dict:
        """Calculate out-of-box features with human-machine weights"""
        indicators = {}
        
        # Basic indicators for compatibility
        indicators['current_price'] = float(df['close'].iloc[-1])
        indicators['prev_close'] = float(df['close'].iloc[-2]) if len(df) > 1 else indicators['current_price']
        
        # Log returns
        closes = df['close'].values
        log_returns = np.log(closes[1:] / closes[:-1])
        
        # Low Volatility flag
        volatility = pd.Series(log_returns).rolling(window=min(20, len(log_returns))).std() * np.sqrt(252)
        indicators['volatility'] = float(volatility.iloc[-1]) if len(volatility) > 0 else 0.2
        indicators['low_vol'] = float(volatility.iloc[-1] < np.quantile(volatility.dropna(), 0.3)) if len(volatility) > 0 else 0
        
        # Shannon Entropy
        if len(log_returns) >= 20:
            recent_returns = log_returns[-20:]
            p_data = np.histogram(recent_returns, bins=10, density=True)[0]
            p_data = p_data[p_data > 0]  # Remove zeros to avoid log(0)
            indicators['entropy'] = float(stats.entropy(p_data)) if len(p_data) > 0 else 0
        else:
            indicators['entropy'] = 0
        
        # Real Sentiment Buildup
        sentiment_scores = self._get_real_sentiment(self.symbol)
        indicators['sentiment_buildup'] = float(np.mean(sentiment_scores)) if sentiment_scores else 0
        
        # Cumulative Abnormal Returns (CAR)
        if len(log_returns) >= 20:
            mean_return = np.mean(log_returns[-20:])
            indicators['car'] = float(np.sum(log_returns[-20:] - mean_return))
        else:
            indicators['car'] = 0
        
        # New: Human-Machine Relation Weights
        current_time = datetime.now(pytz.timezone('US/Eastern'))  # NY time
        hour = current_time.hour
        
        # Human patterns (time-of-day weights)
        if 9 <= hour < 11:  # Morning FOMO
            human_weight = 0.3
        elif 12 <= hour < 14:  # Lunch lull
            human_weight = 0.1
        elif 15 <= hour <= 16:  # Evening close
            human_weight = 0.4
        else:
            human_weight = 0.2  # Off-hours
        
        # Machine patterns (midday algo weight)
        machine_weight = 0.4 if 11 <= hour < 15 else 0.2
        
        # Out-of-box technicals weight (remaining)
        technical_weight = 0.3  # Entropy + CAR + gamma/volume
        
        indicators['weights'] = {
            'human': human_weight,
            'machine': machine_weight,
            'technical': technical_weight
        }
        
        # Integrate gamma/volume (mocked; use BlackBoxStocks API in production)
        indicators['gamma'] = np.random.uniform(0, 1)  # Placeholder for gamma exposure
        indicators['volume_spike'] = float(df['volume'].iloc[-1] / df['volume'].rolling(20).mean().iloc[-1]) if len(df) >= 20 else 1.0
        
        # Calculate RSI for compatibility
        indicators['rsi'] = self._calculate_rsi(df['close'], period=14)
        
        # SMA indicators
        indicators['sma_20'] = float(df['close'].rolling(window=20).mean().iloc[-1]) if len(df) >= 20 else indicators['current_price']
        indicators['sma_50'] = float(df['close'].rolling(window=50).mean().iloc[-1]) if len(df) >= 50 else indicators['current_price']
        
        # Trend
        indicators['trend'] = float((indicators['current_price'] - indicators['sma_20']) / indicators['sma_20'] * 100) if indicators['sma_20'] > 0 else 0
        
        # Volume metrics
        indicators['avg_volume'] = float(df['volume'].mean())
        indicators['volume_ratio'] = indicators['volume_spike']
        
        return indicators
    
    def _calculate_rsi(self, prices, period=14):
        """Calculate RSI"""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return float(rsi.iloc[-1]) if not rsi.empty else 50
    
    def _get_real_sentiment(self, symbol: str) -> List[float]:
        """Get real sentiment from news"""
        try:
            # In production, use a proper news API
            # For now, return mock sentiments
            return [0.1, 0.2, -0.1, 0.3, 0.0]
        except Exception:
            return []
    
    def generate_signal(self, indicators: Dict) -> tuple[str, str]:
        """Generate signal using weighted features and XGBoost"""
        if not indicators:
            return "HOLD", "LOW"
        
        # Weighted score from human-machine-technical
        weights = indicators['weights']
        feature_score = (
            weights['human'] * indicators['sentiment_buildup'] +
            weights['machine'] * indicators['volume_spike'] +
            weights['technical'] * (indicators['entropy'] + indicators['car'] + indicators['gamma'])
        )
        
        # Use XGBoost for final prediction
        features = pd.DataFrame([{
            'weighted_score': feature_score,
            'low_vol': indicators['low_vol'],
            'gamma': indicators['gamma'],
            'rsi': indicators['rsi'],
            'trend': indicators['trend']
        }])
        
        # For demo purposes, use simpler logic
        # In production, train the model on historical data
        rsi = indicators['rsi']
        trend = indicators['trend']
        
        # Signal generation based on weighted features
        if feature_score > 0.6 and rsi < 70:
            signal = "BUY"
        elif feature_score < 0.3 or rsi > 80:
            signal = "SELL"
        else:
            signal = "HOLD"
        
        # Confidence based on feature alignment
        confidence_score = abs(feature_score - 0.5) * 2  # Scale to 0-1
        
        if confidence_score > 0.7:
            confidence = "HIGH"
        elif confidence_score > 0.4:
            confidence = "MEDIUM"
        else:
            confidence = "LOW"
        
        return signal, confidence
    
    def calculate_price_targets(self, df: pd.DataFrame, indicators: Dict) -> Dict:
        """Calculate price targets with gamma/volume enhancement"""
        current_price = df['close'].iloc[-1]
        volatility = indicators['volatility']
        gamma = indicators['gamma']
        volume_spike = indicators['volume_spike']
        
        targets = {}
        
        # Use the expected format for UI compatibility
        time_periods = {
            '1d': 1,
            '7d': 7,
            '15d': 15,
            '30d': 30
        }
        
        for key, days in time_periods.items():
            # Inverse projection: Gamma-amplified vol with volume manipulation bias
            daily_vol = volatility / np.sqrt(252)
            base_move = current_price * (indicators['car'] + indicators['sentiment_buildup'] * 0.05) * (days / 30)
            
            gamma_adjust = 1 + gamma * 0.5  # High gamma = amplified move
            volume_adjust = 1 + (volume_spike - 1) * 0.3  # Spike = manipulation boost
            
            adjusted_move = base_move * gamma_adjust * volume_adjust
            uncertainty = current_price * daily_vol * np.sqrt(days) * max(indicators['entropy'], 0.5) * 1.96
            
            target_price = current_price + adjusted_move
            expected_return = ((target_price - current_price) / current_price) * 100
            
            targets[key] = {
                'target': round(target_price, 2),
                'lower': round(target_price - uncertainty, 2),
                'upper': round(target_price + uncertainty, 2),
                'change_pct': round(expected_return, 2)
            }
        
        return targets
    
    def analyze(self, symbol: str, period: str = '1 Y') -> AnalysisResult:
        """Perform complete analysis on a symbol"""
        result = AnalysisResult(symbol)
        self.symbol = symbol  # Store for sentiment analysis
        
        try:
            # Get market data from configured provider
            df = self.get_market_data(symbol, period)
            if df is None or len(df) < 20:
                result.error = "Insufficient market data"
                return result
            
            # Ensure df has the right column names
            if 'Close' in df.columns:
                df = df.rename(columns={'Open': 'open', 'High': 'high', 'Low': 'low', 'Close': 'close', 'Volume': 'volume'})
            
            # Get current price
            result.current_price = float(df['close'].iloc[-1])
            
            # Calculate features with weights
            indicators = self.calculate_technical_indicators(df)
            result.technical_indicators = indicators
            
            # Generate signal
            signal, confidence = self.generate_signal(indicators)
            result.signal = signal
            result.confidence = confidence
            
            # Calculate price targets
            targets = self.calculate_price_targets(df, indicators)
            result.price_targets = targets
            
            # Predictions for 30-day
            if '30d' in targets:
                # Generate prediction dates
                pred_dates = []
                for i in range(1, 31):
                    pred_dates.append((datetime.now() + timedelta(days=i)).strftime('%Y-%m-%d'))
                
                result.predictions = {
                    'price': targets['30d']['target'],
                    'lower_band': targets['30d']['lower'],
                    'upper_band': targets['30d']['upper'],
                    'dates': pred_dates
                }
            
        except Exception as e:
            result.error = str(e)
            print(f"HMR Engine error for {symbol}: {e}")
            import traceback
            traceback.print_exc()
        
        return result