#!/usr/bin/env python3
"""
End of Day Predictor Engine - Fixed Version
Post-10 AM scan for volume, liquidity, and upward explosion potential
"""

from typing import Dict, List, Any, Optional
import pandas as pd
from datetime import datetime, timedelta
import numpy as np
import scipy.stats as stats
import pytz
import warnings
warnings.filterwarnings('ignore')

from analysis_engine import AnalysisResult, MarketAnalysisEngine

class EndOfDayPredictorEngine(MarketAnalysisEngine):
    """Post-10 AM scan for EOD high close or explosion"""
    
    def __init__(self, data_provider):
        """Initialize the EOD Predictor engine"""
        super().__init__(data_provider)
        self.name = "EOD Predictor"
        self.min_data_points = 30
    
    def calculate_technical_indicators(self, df: pd.DataFrame) -> Dict:
        """Calculate EOD-specific technical indicators"""
        indicators = {}
        
        # Intraday momentum
        indicators['open_to_current'] = (df['close'].iloc[-1] - df['open'].iloc[0]) / df['open'].iloc[0] * 100
        
        # Volume profile
        indicators['volume_ratio'] = df['volume'].iloc[-1] / df['volume'].mean()
        indicators['volume_surge'] = df['volume'].tail(5).mean() / df['volume'].mean()
        
        # Price range utilization
        daily_high = df['high'].max()
        daily_low = df['low'].min()
        current_price = df['close'].iloc[-1]
        indicators['range_position'] = (current_price - daily_low) / (daily_high - daily_low) if daily_high > daily_low else 0.5
        
        # Volatility and momentum
        returns = df['close'].pct_change()
        indicators['intraday_volatility'] = returns.std() * np.sqrt(252)
        indicators['momentum_score'] = returns.tail(10).sum()
        
        # Time-weighted momentum (recent price action matters more)
        weights = np.linspace(0.5, 1.0, min(20, len(returns)))
        if len(returns) >= len(weights):
            indicators['weighted_momentum'] = np.average(returns.tail(len(weights)), weights=weights)
        else:
            indicators['weighted_momentum'] = returns.mean()
        
        # Buying pressure
        indicators['buying_pressure'] = ((df['close'] - df['low']) / (df['high'] - df['low'])).mean()
        
        return indicators
    
    def generate_signal(self, indicators: Dict) -> tuple:
        """Generate EOD prediction signal"""
        score = 0
        signals = []
        
        # Strong opening move continuing
        if indicators['open_to_current'] > 1.0:
            score += 0.25
            signals.append(f"Strong {indicators['open_to_current']:.1f}% move from open")
        
        # Volume surge
        if indicators['volume_surge'] > 1.5:
            score += 0.2
            signals.append("Volume surge detected")
        
        # High range position (near daily highs)
        if indicators['range_position'] > 0.8:
            score += 0.2
            signals.append("Trading near daily highs")
        
        # Positive momentum building
        if indicators['weighted_momentum'] > 0.001:
            score += 0.15
            signals.append("Positive momentum building")
        
        # Strong buying pressure
        if indicators['buying_pressure'] > 0.6:
            score += 0.1
            signals.append("Strong buying pressure")
        
        # Low volatility (controlled move)
        if indicators['intraday_volatility'] < 0.3:
            score += 0.1
            signals.append("Controlled, steady move")
        
        # Determine signal
        if score >= 0.6:
            signal = "BUY"
            confidence = "HIGH" if score >= 0.8 else "MEDIUM"
        elif score >= 0.3:
            signal = "HOLD"
            confidence = "MEDIUM"
        else:
            signal = "HOLD"  # EOD Predictor doesn't generate SELL signals
            confidence = "LOW"
        
        return signal, confidence
    
    def calculate_price_targets(self, df: pd.DataFrame, indicators: Dict) -> Dict:
        """Calculate EOD-specific price targets"""
        current_price = df['close'].iloc[-1]
        daily_high = df['high'].max()
        daily_range = daily_high - df['low'].min()
        
        # Time until market close
        eastern = pytz.timezone('US/Eastern')
        current_time = datetime.now(eastern)
        market_close = current_time.replace(hour=16, minute=0, second=0)
        hours_to_close = (market_close - current_time).total_seconds() / 3600
        
        # EOD target based on momentum and time remaining
        if indicators['weighted_momentum'] > 0:
            # Bullish scenario
            expected_move = indicators['weighted_momentum'] * hours_to_close * 0.5
            eod_target = current_price * (1 + expected_move)
            
            # Cap at reasonable levels
            eod_target = min(eod_target, daily_high * 1.02)  # Max 2% above daily high
        else:
            # Neutral/bearish scenario
            eod_target = current_price
        
        # High/Low projections
        if indicators['volume_surge'] > 1.5 and indicators['range_position'] > 0.7:
            # Breakout potential
            eod_high = daily_high * 1.01
            eod_low = current_price * 0.995
        else:
            # Normal range
            eod_high = daily_high
            eod_low = current_price - (daily_range * 0.2)
        
        return {
            'eod': {
                'target': float(eod_target),
                'high': float(eod_high),
                'low': float(eod_low),
                'change': float((eod_target/current_price - 1) * 100),
                'hours_to_close': float(hours_to_close)
            }
        }
    
    def analyze(self, symbol: str, period: str = '1 D') -> AnalysisResult:
        """Perform EOD analysis after 10 AM ET"""
        try:
            # Check time restriction
            eastern = pytz.timezone('US/Eastern')
            current_time = datetime.now(eastern)
            
            if current_time.hour < 10:
                return AnalysisResult(
                    engine="eod_predictor",
                    signal="HOLD",
                    confidence="LOW",
                    analysis={
                        "error": "EOD Predictor only runs after 10 AM ET",
                        "current_time": current_time.strftime("%I:%M %p ET"),
                        "next_run": "10:00 AM ET",
                        "recommendation": "Check back after 10 AM ET for intraday analysis"
                    }
                )
            
            # Get intraday data
            df = self.data_provider.get_historical_data(symbol, '1 D')
            
            if df is None or len(df) < self.min_data_points:
                return AnalysisResult(
                    engine="eod_predictor",
                    signal="HOLD",
                    confidence="LOW",
                    analysis={
                        "error": "Insufficient intraday data",
                        "recommendation": f"Need at least {self.min_data_points} data points"
                    }
                )
            
            # Calculate indicators
            indicators = self.calculate_technical_indicators(df)
            
            # Generate signal
            signal, confidence = self.generate_signal(indicators)
            
            # Calculate EOD targets
            eod_targets = self.calculate_price_targets(df, indicators)
            
            # Build recommendation
            if signal == "BUY":
                recommendation = f"Bullish EOD setup - Target: ${eod_targets['eod']['target']:.2f} ({eod_targets['eod']['change']:+.1f}%)"
            else:
                recommendation = "No clear EOD opportunity - monitor for late-day setups"
            
            return AnalysisResult(
                engine="eod_predictor",
                signal=signal,
                confidence=confidence,
                analysis={
                    "current_price": float(df['close'].iloc[-1]),
                    "eod_target": eod_targets['eod']['target'],
                    "eod_high": eod_targets['eod']['high'],
                    "eod_low": eod_targets['eod']['low'],
                    "hours_to_close": eod_targets['eod']['hours_to_close'],
                    "open_to_current": indicators['open_to_current'],
                    "volume_surge": indicators['volume_surge'],
                    "range_position": indicators['range_position'],
                    "buying_pressure": indicators['buying_pressure'],
                    "recommendation": recommendation,
                    "price_targets": eod_targets
                }
            )
            
        except Exception as e:
            return AnalysisResult(
                engine="eod_predictor",
                signal="HOLD",
                confidence="LOW",
                analysis={
                    "error": str(e),
                    "recommendation": "Analysis failed - technical error"
                }
            )