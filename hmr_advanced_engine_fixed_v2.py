#!/usr/bin/env python3
"""
HMR Advanced Analysis Engine - Fixed Version
Human-Machine Relation Analysis with Time-Based Patterns
Fixed to work with standard AnalysisResult
"""

import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Optional, Tuple
import pytz
import warnings
warnings.filterwarnings('ignore')

from analysis_engine import MarketAnalysisEngine, AnalysisResult


class HMRAdvancedEngine(MarketAnalysisEngine):
    """Advanced Human-Machine Relation Engine with time-based analysis"""
    
    def __init__(self, data_provider):
        super().__init__(data_provider)
        
        # Time-based trading patterns (Eastern Time)
        self.time_patterns = {
            'pre_market': {
                'hours': (7, 9),
                'human_weight': 0.2,
                'machine_weight': 0.8,
                'characteristics': 'Machine-dominated, news-driven'
            },
            'market_open': {
                'hours': (9, 10),
                'human_weight': 0.7,
                'machine_weight': 0.3,
                'characteristics': 'Human emotion peaks, volatility high'
            },
            'mid_morning': {
                'hours': (10, 12),
                'human_weight': 0.5,
                'machine_weight': 0.5,
                'characteristics': 'Balanced activity, trend establishment'
            },
            'lunch': {
                'hours': (12, 13),
                'human_weight': 0.3,
                'machine_weight': 0.7,
                'characteristics': 'Low human activity, algos dominate'
            },
            'afternoon': {
                'hours': (13, 15),
                'human_weight': 0.4,
                'machine_weight': 0.6,
                'characteristics': 'Institutional positioning'
            },
            'power_hour': {
                'hours': (15, 16),
                'human_weight': 0.8,
                'machine_weight': 0.2,
                'characteristics': 'Day trader exits, volatility spike'
            },
            'after_hours': {
                'hours': (16, 20),
                'human_weight': 0.1,
                'machine_weight': 0.9,
                'characteristics': 'Earnings reactions, thin liquidity'
            }
        }
    
    def calculate_technical_indicators(self, df: pd.DataFrame) -> Dict:
        """Calculate HMR-specific indicators"""
        indicators = {}
        
        # Price data
        closes = df['close'].values
        volumes = df['volume'].values
        highs = df['high'].values
        lows = df['low'].values
        
        # Current price info
        indicators['current_price'] = float(closes[-1])
        indicators['prev_close'] = float(closes[-2]) if len(closes) > 1 else indicators['current_price']
        
        # Volume analysis
        if len(volumes) >= 20:
            indicators['avg_volume'] = float(np.mean(volumes[-20:]))
            indicators['volume_ratio'] = float(volumes[-1] / indicators['avg_volume']) if indicators['avg_volume'] > 0 else 1.0
            
            # Volume spikes indicate human emotion
            volume_spikes = volumes[-20:] / np.mean(volumes[-20:])
            indicators['human_emotion'] = float(np.mean(volume_spikes[volume_spikes > 1.5]))
        else:
            indicators['volume_ratio'] = 1.0
            indicators['human_emotion'] = 1.0
        
        # Price efficiency (machine activity indicator)
        if len(closes) >= 20:
            # High efficiency = machine dominated
            returns = np.diff(np.log(closes[-20:]))
            indicators['price_efficiency'] = float(1 - np.std(returns) / np.mean(np.abs(returns))) if np.mean(np.abs(returns)) > 0 else 0.5
            indicators['machine_activity'] = indicators['price_efficiency']
        else:
            indicators['machine_activity'] = 0.5
        
        # Volatility
        if len(closes) >= 20:
            returns = np.diff(np.log(closes[-20:]))
            indicators['volatility'] = float(np.std(returns) * np.sqrt(252))
        else:
            indicators['volatility'] = 0.2
        
        # Momentum indicators
        if len(closes) >= 5:
            indicators['momentum_5d'] = float((closes[-1] - closes[-5]) / closes[-5])
        else:
            indicators['momentum_5d'] = 0.0
            
        if len(closes) >= 20:
            indicators['momentum_20d'] = float((closes[-1] - closes[-20]) / closes[-20])
        else:
            indicators['momentum_20d'] = 0.0
        
        # Options gamma proxy (if available)
        if len(closes) >= 10:
            # Estimate gamma from price behavior around round numbers
            round_prices = np.round(closes[-10:] / 5) * 5
            distance_from_round = np.abs(closes[-10:] - round_prices) / closes[-10:]
            indicators['gamma_pressure'] = float(1 - np.mean(distance_from_round))
        else:
            indicators['gamma_pressure'] = 0.5
        
        # Trend strength
        if len(closes) >= 20:
            sma_20 = np.mean(closes[-20:])
            indicators['trend_strength'] = float((closes[-1] - sma_20) / sma_20)
        else:
            indicators['trend_strength'] = 0.0
        
        return indicators
    
    def generate_signal(self, indicators: Dict) -> Tuple[str, str]:
        """Generate signal based on HMR analysis"""
        score = 0
        factors = []
        
        # Get current time weights
        time_weights = self._get_current_time_weights()
        
        # Volume-based human activity signal
        if indicators['volume_ratio'] > 1.5 and indicators['human_emotion'] > 1.2:
            if indicators['momentum_5d'] > 0:
                score += 2 * time_weights['human_weight']
                factors.append("High human buying activity")
            else:
                score -= 2 * time_weights['human_weight']
                factors.append("High human selling activity")
        
        # Machine efficiency signal
        if indicators['machine_activity'] > 0.7:
            if indicators['trend_strength'] > 0.02:
                score += 1.5 * time_weights['machine_weight']
                factors.append("Machine accumulation detected")
            elif indicators['trend_strength'] < -0.02:
                score -= 1.5 * time_weights['machine_weight']
                factors.append("Machine distribution detected")
        
        # Gamma pressure signal
        if indicators['gamma_pressure'] > 0.7:
            score += 1
            factors.append("Options gamma squeeze potential")
        
        # Momentum alignment
        if indicators['momentum_5d'] > 0.02 and indicators['momentum_20d'] > 0.05:
            score += 1
            factors.append("Positive momentum alignment")
        elif indicators['momentum_5d'] < -0.02 and indicators['momentum_20d'] < -0.05:
            score -= 1
            factors.append("Negative momentum alignment")
        
        # Store analysis factors
        indicators['analysis_factors'] = factors
        indicators['hmr_score'] = score
        
        # Determine signal
        if score >= 2:
            signal = "BUY"
        elif score <= -2:
            signal = "SELL"
        else:
            signal = "HOLD"
        
        # Determine confidence
        abs_score = abs(score)
        if abs_score >= 3:
            confidence = "HIGH"
        elif abs_score >= 1.5:
            confidence = "MEDIUM"
        else:
            confidence = "LOW"
        
        return signal, confidence
    
    def calculate_price_targets(self, df: pd.DataFrame, indicators: Dict) -> Dict:
        """Calculate price targets based on HMR analysis"""
        current_price = indicators['current_price']
        volatility = indicators.get('volatility', 0.2)
        trend_strength = indicators.get('trend_strength', 0)
        hmr_score = indicators.get('hmr_score', 0)
        
        # Base projection on HMR score and trend
        if hmr_score > 0:
            base_direction = 1
            magnitude = min(abs(hmr_score) / 4, 1.0)  # Normalize to 0-1
        else:
            base_direction = -1
            magnitude = min(abs(hmr_score) / 4, 1.0)
        
        targets = {}
        for days in [1, 7, 15, 30]:
            # Time decay factor
            decay = 0.95 ** (days / 7)
            
            # Volatility-adjusted move
            daily_vol = volatility / np.sqrt(252)
            expected_move = base_direction * magnitude * daily_vol * np.sqrt(days) * decay
            
            # Add trend component
            trend_component = trend_strength * (days / 30) * 0.5
            
            # Calculate target
            target_price = current_price * (1 + expected_move + trend_component)
            change_pct = (target_price / current_price - 1) * 100
            
            targets[f'{days}_day'] = {
                'price': round(target_price, 2),
                'change_pct': round(change_pct, 2),
                'target': round(target_price, 2),  # Alias
                'expected_return': round(change_pct, 2)  # Alias
            }
        
        return targets
    
    def _get_current_time_weights(self) -> Dict:
        """Get current time-based trading weights"""
        eastern = pytz.timezone('US/Eastern')
        current_time = datetime.now(eastern)
        current_hour = current_time.hour
        
        # Find matching pattern
        for pattern_name, pattern in self.time_patterns.items():
            start_hour, end_hour = pattern['hours']
            if start_hour <= current_hour < end_hour:
                return {
                    'pattern': pattern_name,
                    'human_weight': pattern['human_weight'],
                    'machine_weight': pattern['machine_weight'],
                    'characteristics': pattern['characteristics']
                }
        
        # Default to after hours
        return {
            'pattern': 'after_hours',
            'human_weight': 0.1,
            'machine_weight': 0.9,
            'characteristics': 'After hours - machine dominated'
        }
    
    def _get_current_pattern(self) -> str:
        """Get current time pattern name"""
        return self._get_current_time_weights()['pattern']
    
    def _generate_recommendation(self, signal: str, indicators: Dict, time_weights: Dict) -> str:
        """Generate recommendation based on analysis"""
        factors = indicators.get('analysis_factors', [])
        
        if signal == "BUY":
            base_rec = "Buy signal detected"
        elif signal == "SELL":
            base_rec = "Sell signal detected"
        else:
            base_rec = "Hold position"
        
        # Add time context
        time_rec = f" during {time_weights['pattern']} ({time_weights['characteristics']})"
        
        # Add key factors
        if factors:
            factor_rec = f". Key factors: {', '.join(factors[:2])}"
        else:
            factor_rec = ""
        
        return base_rec + time_rec + factor_rec
    
    def analyze(self, symbol: str, period: str = '3 M') -> AnalysisResult:
        """Perform HMR Advanced analysis"""
        result = AnalysisResult(symbol)
        
        try:
            # Get market data
            df = self.get_market_data(symbol, period)
            
            if df is None or len(df) < 20:
                result.error = "Insufficient data for HMR analysis"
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
            
            # Add time context to technical indicators
            time_weights = self._get_current_time_weights()
            indicators['time_pattern'] = time_weights['pattern']
            indicators['human_weight'] = time_weights['human_weight']
            indicators['machine_weight'] = time_weights['machine_weight']
            
        except Exception as e:
            result.error = str(e)
            result.signal = "HOLD"
            result.confidence = "LOW"
            print(f"Error in HMR Advanced analysis for {symbol}: {e}")
        
        return result