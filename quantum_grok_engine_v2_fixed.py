#!/usr/bin/env python3
"""
Quantum Grok Analysis Engine - ML-based Explosive Move Predictor
Uses entropy, momentum, and volatility patterns for breakout signals
Fixed version to work with standard AnalysisResult
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
import scipy.stats as stats
import warnings
warnings.filterwarnings('ignore')

from analysis_engine import MarketAnalysisEngine, AnalysisResult


class QuantumGrokEngine(MarketAnalysisEngine):
    """Quantum Grok - Pattern-based explosive move prediction engine"""
    
    def __init__(self, data_provider):
        super().__init__(data_provider)
        self.confidence_threshold = 0.7
        
    def _calculate_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate Quantum Grok specific features"""
        # Log returns
        df['log_return'] = np.log(df['close'] / df['close'].shift(1))
        
        # Volatility (20-day rolling)
        df['volatility'] = df['log_return'].rolling(window=20).std() * np.sqrt(252)
        
        # Low volatility indicator
        df['low_vol'] = (df['volatility'] < df['volatility'].quantile(0.3)).astype(int)
        
        # Shannon entropy
        def shannon_entropy(returns):
            if len(returns.dropna()) < 10:
                return 0
            p_data = np.histogram(returns.dropna(), bins=10, density=True)[0]
            return stats.entropy(p_data) if np.sum(p_data) > 0 else 0
            
        df['entropy'] = df['log_return'].rolling(window=20).apply(shannon_entropy)
        
        # Price momentum
        df['momentum_10'] = (df['close'] - df['close'].shift(10)) / df['close'].shift(10)
        df['momentum_20'] = (df['close'] - df['close'].shift(20)) / df['close'].shift(20)
        
        # Volume surge indicator
        df['volume_avg'] = df['volume'].rolling(window=20).mean()
        df['volume_surge'] = df['volume'] / df['volume_avg']
        
        # Bollinger Bands
        sma_20 = df['close'].rolling(window=20).mean()
        std_20 = df['close'].rolling(window=20).std()
        df['bb_upper'] = sma_20 + (2 * std_20)
        df['bb_lower'] = sma_20 - (2 * std_20)
        df['bb_squeeze'] = (df['bb_upper'] - df['bb_lower']) / sma_20
        
        # RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # Cumulative abnormal returns
        df['car'] = df['log_return'].rolling(window=5).sum()
        
        return df
    
    def calculate_technical_indicators(self, df: pd.DataFrame) -> Dict:
        """Calculate technical indicators for the engine interface"""
        # Calculate features
        df = self._calculate_features(df)
        
        # Extract latest values
        latest = df.iloc[-1]
        
        indicators = {
            'current_price': float(latest['close']),
            'volatility': float(latest['volatility']) if not pd.isna(latest['volatility']) else 0.2,
            'entropy': float(latest['entropy']) if not pd.isna(latest['entropy']) else 0,
            'momentum_10': float(latest['momentum_10']) if not pd.isna(latest['momentum_10']) else 0,
            'momentum_20': float(latest['momentum_20']) if not pd.isna(latest['momentum_20']) else 0,
            'volume_surge': float(latest['volume_surge']) if not pd.isna(latest['volume_surge']) else 1.0,
            'rsi': float(latest['rsi']) if not pd.isna(latest['rsi']) else 50,
            'bb_squeeze': float(latest['bb_squeeze']) if not pd.isna(latest['bb_squeeze']) else 1.0,
            'car': float(latest['car']) if not pd.isna(latest['car']) else 0,
            'low_vol': int(latest['low_vol']) if not pd.isna(latest['low_vol']) else 0
        }
        
        # Add percentile ranks
        if len(df) > 20:
            indicators['volatility_percentile'] = float(df['volatility'].rank(pct=True).iloc[-1])
            indicators['entropy_percentile'] = float(df['entropy'].rank(pct=True).iloc[-1])
        
        return indicators
    
    def generate_signal(self, indicators: Dict) -> Tuple[str, str]:
        """Generate trading signal based on indicators"""
        score = 0
        signals = []
        
        # 1. Low volatility squeeze (most important)
        if indicators.get('low_vol', 0) == 1 and indicators.get('bb_squeeze', 1.0) < 1.0:
            score += 0.25
            signals.append("Low volatility squeeze detected")
        
        # 2. Positive momentum building
        if indicators.get('momentum_10', 0) > 0.02 and indicators.get('momentum_20', 0) > 0.05:
            score += 0.2
            signals.append("Positive momentum building")
        
        # 3. Volume surge
        if indicators.get('volume_surge', 1.0) > 1.5:
            score += 0.15
            signals.append("Volume surge detected")
        
        # 4. High entropy (unusual activity)
        if indicators.get('entropy_percentile', 0) > 0.8:
            score += 0.15
            signals.append("High entropy - unusual activity")
        
        # 5. Positive CAR
        if indicators.get('car', 0) > 0.02:
            score += 0.15
            signals.append("Cumulative abnormal returns positive")
        
        # 6. Technical setup
        rsi = indicators.get('rsi', 50)
        if 30 < rsi < 70 and indicators.get('bb_squeeze', 1.0) < 0.8:
            score += 0.15
            signals.append("Technical setup favorable")
        
        # Store signals in indicators for later use
        indicators['signals_detected'] = signals
        indicators['grok_score'] = score
        
        # Determine signal and confidence
        if score >= 0.6:
            signal = "BUY"
            confidence = "HIGH" if score >= 0.8 else "MEDIUM"
        elif score <= 0.2:
            signal = "SELL"
            confidence = "MEDIUM"
        else:
            signal = "HOLD"
            confidence = "LOW" if score < 0.4 else "MEDIUM"
        
        return signal, confidence
    
    def calculate_price_targets(self, df: pd.DataFrame, indicators: Dict) -> Dict:
        """Calculate price targets based on volatility and momentum"""
        current_price = indicators['current_price']
        volatility = indicators.get('volatility', 0.2)
        grok_score = indicators.get('grok_score', 0.5)
        
        # Determine move size based on signal and score
        if grok_score >= 0.6:
            # Explosive move expected - use 2x volatility
            move_size = volatility * 2
        elif grok_score <= 0.2:
            # Negative move expected
            move_size = -volatility
        else:
            # Conservative targets
            move_size = volatility * 0.5
        
        # Calculate targets with volatility-based projections
        targets = {}
        for days in [1, 7, 15, 30]:
            # Annualized to daily volatility adjustment
            daily_move = move_size / np.sqrt(252 / days)
            target_price = current_price * (1 + daily_move)
            change_pct = (target_price / current_price - 1) * 100
            
            targets[f'{days}_day'] = {
                'price': round(target_price, 2),
                'change_pct': round(change_pct, 2),
                'target': round(target_price, 2),  # Alias for compatibility
                'expected_return': round(change_pct, 2)  # Alias for compatibility
            }
        
        return targets
    
    def analyze(self, symbol: str, period: str = '1 Y') -> AnalysisResult:
        """Perform Quantum Grok analysis"""
        result = AnalysisResult(symbol)
        
        try:
            # Get market data using data provider
            df = self.get_market_data(symbol, period)
            
            if df is None or len(df) < 50:
                result.error = "Insufficient data for analysis"
                result.signal = "HOLD"
                result.confidence = "LOW"
                return result
            
            # Calculate indicators
            indicators = self.calculate_technical_indicators(df)
            result.technical_indicators = indicators
            result.current_price = indicators['current_price']
            
            # Generate signal
            signal, confidence = self.generate_signal(indicators)
            result.signal = signal
            result.confidence = confidence
            
            # Calculate price targets
            targets = self.calculate_price_targets(df, indicators)
            result.price_targets = targets
            
            # Add predictions for compatibility
            if '30_day' in targets:
                result.predictions = {
                    'price': targets['30_day']['price'],
                    'lower_band': targets['30_day']['price'] * 0.95,
                    'upper_band': targets['30_day']['price'] * 1.05,
                    'dates': [(datetime.now() + timedelta(days=i)).strftime('%Y-%m-%d') for i in range(1, 31)]
                }
            
        except Exception as e:
            result.error = str(e)
            result.signal = "HOLD"
            result.confidence = "LOW"
            print(f"Error in Quantum Grok analysis for {symbol}: {e}")
        
        return result