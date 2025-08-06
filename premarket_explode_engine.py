#!/usr/bin/env python3
"""
Pre-Market Explode Engine
Analyzes pre-market activity (7 AM - 9:15 AM ET) to identify explosive candidates
Based on HMR engine with special pre-market adaptations
"""

from typing import Dict, List, Optional, Tuple
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import pytz
from data_provider import MarketDataProvider
from analysis_engine import AnalysisResult, MarketAnalysisEngine
import yfinance as yf

try:
    from ibkr_market_data_wrapper import IBKRMarketDataWrapper, MarketSession
    IBKR_AVAILABLE = True
    print("IBKR Market Data Wrapper loaded successfully")
except ImportError:
    IBKR_AVAILABLE = False
    print("IBKR Market Data Wrapper not available, using fallback")

class PreMarketExplodeEngine(MarketAnalysisEngine):
    """Pre-market analysis engine for explosive move detection"""
    
    def __init__(self, data_provider: Optional[MarketDataProvider] = None):
        self.data_provider = data_provider
        self.name = "PreMarket Explode"
        self.eastern = pytz.timezone('US/Eastern')
        
    def is_premarket_hours(self) -> bool:
        """Check if current time is in pre-market hours (7 AM - 9:15 AM ET)"""
        now_et = datetime.now(self.eastern)
        hour = now_et.hour
        minute = now_et.minute
        
        # 7:00 AM to 9:15 AM ET
        if hour == 7 or hour == 8:
            return True
        elif hour == 9 and minute < 15:
            return True
        return False
    
    def get_premarket_data(self, symbol: str) -> Optional[pd.DataFrame]:
        """Get pre-market data including extended hours"""
        try:
            # Use yfinance for pre-market data
            ticker = yf.Ticker(symbol)
            
            # Get 5 days of data including pre/post market
            end_date = datetime.now()
            start_date = end_date - timedelta(days=5)
            
            # Get 1-minute data with pre/post market
            data = ticker.history(
                start=start_date,
                end=end_date,
                interval="1m",
                prepost=True,  # Include pre/post market data
                actions=False
            )
            
            if data.empty:
                return None
            
            # Filter for pre-market hours only
            data.index = data.index.tz_convert(self.eastern)
            premarket_data = data[
                ((data.index.hour == 7) | 
                 (data.index.hour == 8) | 
                 ((data.index.hour == 9) & (data.index.minute < 15)))
            ]
            
            return premarket_data
            
        except Exception as e:
            print(f"Error getting pre-market data for {symbol}: {e}")
            return None
    
    def calculate_premarket_indicators(self, symbol: str) -> Dict:
        """Calculate pre-market specific indicators"""
        indicators = {}
        
        # Get pre-market data
        pm_data = self.get_premarket_data(symbol)
        if pm_data is None or len(pm_data) < 10:
            return {
                'premarket_volume_ratio': 0,
                'premarket_volatility': 0,
                'premarket_momentum': 0,
                'gap_percentage': 0,
                'premarket_trend': 'NEUTRAL',
                'volume_acceleration': 0,
                'price_range_expansion': 0,
                'news_catalyst': False
            }
        
        try:
            # Get yesterday's close
            ticker = yf.Ticker(symbol)
            info = ticker.info
            prev_close = info.get('previousClose', 0)
            
            # Today's pre-market data
            today_pm = pm_data[pm_data.index.date == datetime.now().date()]
            
            if len(today_pm) > 0 and prev_close > 0:
                # Gap calculation
                pm_open = today_pm['Open'].iloc[0]
                gap_pct = ((pm_open - prev_close) / prev_close) * 100
                indicators['gap_percentage'] = round(gap_pct, 2)
                
                # Pre-market price movement
                pm_high = today_pm['High'].max()
                pm_low = today_pm['Low'].min()
                pm_last = today_pm['Close'].iloc[-1]
                
                # Price range expansion
                pm_range = pm_high - pm_low
                avg_range = pm_data['High'].mean() - pm_data['Low'].mean()
                indicators['price_range_expansion'] = round(pm_range / avg_range if avg_range > 0 else 1, 2)
                
                # Volume analysis
                pm_volume = today_pm['Volume'].sum()
                avg_pm_volume = pm_data.groupby(pm_data.index.date)['Volume'].sum().mean()
                indicators['premarket_volume_ratio'] = round(pm_volume / avg_pm_volume if avg_pm_volume > 0 else 1, 2)
                
                # Volume acceleration (increasing volume pattern)
                if len(today_pm) >= 5:
                    early_vol = today_pm['Volume'].iloc[:len(today_pm)//2].mean()
                    recent_vol = today_pm['Volume'].iloc[len(today_pm)//2:].mean()
                    indicators['volume_acceleration'] = round(recent_vol / early_vol if early_vol > 0 else 1, 2)
                else:
                    indicators['volume_acceleration'] = 1.0
                
                # Momentum
                pm_return = ((pm_last - pm_open) / pm_open) * 100
                indicators['premarket_momentum'] = round(pm_return, 2)
                
                # Volatility
                pm_returns = today_pm['Close'].pct_change().dropna()
                indicators['premarket_volatility'] = round(pm_returns.std() * 100 if len(pm_returns) > 0 else 0, 2)
                
                # Trend determination
                if gap_pct > 2 and pm_return > 1:
                    indicators['premarket_trend'] = 'STRONG_BULLISH'
                elif gap_pct > 1 or pm_return > 0.5:
                    indicators['premarket_trend'] = 'BULLISH'
                elif gap_pct < -2 and pm_return < -1:
                    indicators['premarket_trend'] = 'STRONG_BEARISH'
                elif gap_pct < -1 or pm_return < -0.5:
                    indicators['premarket_trend'] = 'BEARISH'
                else:
                    indicators['premarket_trend'] = 'NEUTRAL'
                
                # News catalyst detection (simplified)
                indicators['news_catalyst'] = (
                    indicators['premarket_volume_ratio'] > 3 and 
                    abs(indicators['gap_percentage']) > 2
                )
                
            else:
                # Default values if no data
                indicators.update({
                    'premarket_volume_ratio': 0,
                    'premarket_volatility': 0,
                    'premarket_momentum': 0,
                    'gap_percentage': 0,
                    'premarket_trend': 'NO_DATA',
                    'volume_acceleration': 0,
                    'price_range_expansion': 0,
                    'news_catalyst': False
                })
                
        except Exception as e:
            print(f"Error calculating pre-market indicators: {e}")
            indicators.update({
                'premarket_volume_ratio': 0,
                'premarket_volatility': 0,
                'premarket_momentum': 0,
                'gap_percentage': 0,
                'premarket_trend': 'ERROR',
                'volume_acceleration': 0,
                'price_range_expansion': 0,
                'news_catalyst': False
            })
        
        return indicators
    
    def calculate_explosion_score(self, indicators: Dict) -> Tuple[float, str]:
        """Calculate pre-market explosion potential score"""
        score = 0
        factors = []
        
        # Gap scoring (max 25 points)
        gap = abs(indicators['gap_percentage'])
        if gap > 5:
            score += 25
            factors.append(f"Major gap: {indicators['gap_percentage']:.1f}%")
        elif gap > 3:
            score += 20
            factors.append(f"Significant gap: {indicators['gap_percentage']:.1f}%")
        elif gap > 1.5:
            score += 10
            factors.append(f"Notable gap: {indicators['gap_percentage']:.1f}%")
        
        # Volume scoring (max 25 points)
        vol_ratio = indicators['premarket_volume_ratio']
        if vol_ratio > 5:
            score += 25
            factors.append(f"Extreme volume: {vol_ratio:.1f}x")
        elif vol_ratio > 3:
            score += 20
            factors.append(f"High volume: {vol_ratio:.1f}x")
        elif vol_ratio > 1.5:
            score += 10
            factors.append(f"Above avg volume: {vol_ratio:.1f}x")
        
        # Volume acceleration (max 15 points)
        vol_accel = indicators['volume_acceleration']
        if vol_accel > 2:
            score += 15
            factors.append("Accelerating volume")
        elif vol_accel > 1.3:
            score += 10
            factors.append("Building volume")
        
        # Range expansion (max 15 points)
        range_exp = indicators['price_range_expansion']
        if range_exp > 2:
            score += 15
            factors.append("Wide price swings")
        elif range_exp > 1.5:
            score += 10
            factors.append("Expanding range")
        
        # Momentum alignment (max 10 points)
        momentum = indicators['premarket_momentum']
        trend = indicators['premarket_trend']
        if abs(momentum) > 2 and trend in ['STRONG_BULLISH', 'STRONG_BEARISH']:
            score += 10
            factors.append("Strong directional move")
        elif abs(momentum) > 1:
            score += 5
            factors.append("Directional momentum")
        
        # News catalyst bonus (max 10 points)
        if indicators['news_catalyst']:
            score += 10
            factors.append("Likely news catalyst")
        
        # Generate recommendation
        if score >= 70:
            recommendation = "EXPLOSION IMMINENT"
        elif score >= 50:
            recommendation = "HIGH POTENTIAL"
        elif score >= 30:
            recommendation = "MODERATE POTENTIAL"
        else:
            recommendation = "LOW POTENTIAL"
        
        return score, recommendation
    
    def generate_signal(self, indicators: Dict) -> Tuple[str, str]:
        """Generate pre-market explosion signal"""
        score, _ = self.calculate_explosion_score(indicators)
        trend = indicators['premarket_trend']
        
        # Signal generation
        if score >= 70:
            if 'BULLISH' in trend:
                signal = "EXPLOSION_UP"
            elif 'BEARISH' in trend:
                signal = "EXPLOSION_DOWN"
            else:
                signal = "EXPLOSION_VOLATILE"
            confidence = "HIGH"
        elif score >= 50:
            if 'BULLISH' in trend:
                signal = "BUY"
            elif 'BEARISH' in trend:
                signal = "SELL"
            else:
                signal = "HOLD"
            confidence = "MEDIUM"
        else:
            signal = "HOLD"
            confidence = "LOW"
        
        return signal, confidence
    
    def calculate_price_targets(self, df: pd.DataFrame, indicators: Dict) -> Dict:
        """Calculate intraday price targets based on pre-market activity"""
        targets = {}
        
        try:
            # Get current pre-market price
            ticker = yf.Ticker(df.index[0] if hasattr(df, 'index') else 'SPY')
            info = ticker.info
            prev_close = info.get('previousClose', 100)
            
            # Use gap and volatility for projections
            gap = indicators['gap_percentage'] / 100
            vol = indicators['premarket_volatility'] / 100
            momentum = indicators['premarket_momentum'] / 100
            
            # Intraday targets
            for period, multiplier in [('open', 1.0), ('midday', 0.7), ('close', 0.5)]:
                # Base move from gap and momentum
                base_move = gap * multiplier + momentum * (1 - multiplier)
                
                # Volatility expansion
                vol_expansion = vol * np.sqrt(multiplier) * 2
                
                # Calculate targets
                target_price = prev_close * (1 + base_move)
                upper_target = prev_close * (1 + base_move + vol_expansion)
                lower_target = prev_close * (1 + base_move - vol_expansion)
                
                targets[f'{period}'] = {
                    'target': round(target_price, 2),
                    'upper': round(upper_target, 2),
                    'lower': round(lower_target, 2),
                    'change_pct': round(base_move * 100, 2)
                }
            
            # Special explosion target
            explosion_score, _ = self.calculate_explosion_score(indicators)
            if explosion_score >= 50:
                explosion_move = gap * 2 + np.sign(gap) * vol * 3
                explosion_target = prev_close * (1 + explosion_move)
                targets['explosion'] = {
                    'target': round(explosion_target, 2),
                    'change_pct': round(explosion_move * 100, 2),
                    'probability': round(min(explosion_score, 90), 0)
                }
                
        except Exception as e:
            print(f"Error calculating price targets: {e}")
            # Default targets
            targets = {
                'open': {'target': 100, 'upper': 101, 'lower': 99, 'change_pct': 0},
                'midday': {'target': 100, 'upper': 101, 'lower': 99, 'change_pct': 0},
                'close': {'target': 100, 'upper': 101, 'lower': 99, 'change_pct': 0}
            }
        
        return targets
    
    def get_market_data(self, symbol: str, period: str) -> Optional[pd.DataFrame]:
        """Get market data - for pre-market we use special handling"""
        # For pre-market analysis, we need recent data
        return self.get_premarket_data(symbol)
    
    def calculate_technical_indicators(self, df: pd.DataFrame) -> Dict:
        """Calculate technical indicators - delegates to pre-market specific"""
        # For pre-market engine, we use symbol from the dataframe
        # This is a bit of a hack but works for our use case
        symbol = getattr(self, '_current_symbol', 'SPY')
        return self.calculate_premarket_indicators(symbol)
    
    def analyze(self, symbol: str, period: str = '1 D') -> AnalysisResult:
        """Analyze symbol for pre-market explosion potential"""
        result = AnalysisResult(symbol)
        self._current_symbol = symbol  # Store for indicator calculation
        
        try:
            # Check if in pre-market hours
            if not self.is_premarket_hours():
                # Still calculate based on today's pre-market data if available
                pass  # We can still analyze past pre-market data
            
            # Calculate pre-market indicators
            indicators = self.calculate_premarket_indicators(symbol)
            result.technical_indicators = indicators
            
            # Get explosion score
            explosion_score, recommendation = self.calculate_explosion_score(indicators)
            indicators['explosion_score'] = explosion_score
            indicators['recommendation'] = recommendation
            
            # Generate signal
            signal, confidence = self.generate_signal(indicators)
            result.signal = signal
            result.confidence = confidence
            
            # Get some market data for price targets
            df = pd.DataFrame()  # Placeholder
            
            # Calculate targets
            targets = self.calculate_price_targets(df, indicators)
            result.price_targets = targets
            
            # Set current price (pre-market last price)
            try:
                ticker = yf.Ticker(symbol)
                info = ticker.info
                result.current_price = info.get('regularMarketPrice', info.get('previousClose', 0))
            except:
                result.current_price = 0
            
            # Add explosion prediction
            result.predictions = {
                'explosion_score': explosion_score,
                'recommendation': recommendation,
                'factors': indicators
            }
            
        except Exception as e:
            result.error = str(e)
            result.signal = "HOLD"
            result.confidence = "LOW"
        
        return result
    
    def scan_premarket_universe(self, symbols: List[str]) -> List[Dict]:
        """Scan multiple symbols for pre-market explosion candidates"""
        results = []
        
        for symbol in symbols:
            try:
                analysis = self.analyze(symbol)
                
                if analysis.error:
                    continue
                
                explosion_score = analysis.technical_indicators.get('explosion_score', 0)
                
                if explosion_score >= 30:  # Include moderate and above
                    results.append({
                        'symbol': symbol,
                        'explosion_score': explosion_score,
                        'signal': analysis.signal,
                        'confidence': analysis.confidence,
                        'gap_percentage': analysis.technical_indicators.get('gap_percentage', 0),
                        'volume_ratio': analysis.technical_indicators.get('premarket_volume_ratio', 0),
                        'trend': analysis.technical_indicators.get('premarket_trend', 'NEUTRAL'),
                        'recommendation': analysis.technical_indicators.get('recommendation', ''),
                        'price_targets': analysis.price_targets,
                        'current_price': analysis.current_price
                    })
                    
            except Exception as e:
                print(f"Error scanning {symbol}: {e}")
                continue
        
        # Sort by explosion score
        results.sort(key=lambda x: x['explosion_score'], reverse=True)
        
        return results


def run_premarket_scan(symbols: List[str] = None, use_ibkr: bool = True) -> List[Dict]:
    """Convenience function to run pre-market scan"""
    if symbols is None:
        if use_ibkr and IBKR_AVAILABLE:
            # Use IBKR Market Data Wrapper
            try:
                print("Getting pre-market universe from IBKR...")
                wrapper = IBKRMarketDataWrapper()
                
                # Check if we're in premarket hours
                current_session = wrapper.get_current_session()
                if current_session != MarketSession.PREMARKET:
                    print(f"Warning: Not in premarket session (current: {current_session.value})")
                
                # Get premarket universe
                symbols = wrapper.get_scanner_universe(MarketSession.PREMARKET)
                
                if not symbols:
                    raise Exception("No symbols returned from IBKR")
                    
                print(f"Using IBKR pre-market universe: {len(symbols)} stocks")
                
                # Get premarket movers with real-time data
                movers = wrapper.get_premarket_movers(min_volume=10000, min_change_pct=1.0)
                if movers:
                    print(f"Found {len(movers)} pre-market movers")
                    # Prioritize movers
                    mover_symbols = [m['symbol'] for m in movers]
                    other_symbols = [s for s in symbols if s not in mover_symbols]
                    symbols = mover_symbols + other_symbols
                
                wrapper.disconnect()
                
            except Exception as e:
                print(f"IBKR wrapper failed: {e}")
                # Fallback to default
                symbols = [
                    'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NVDA', 'TSLA',
                    'AMD', 'NFLX', 'SPY', 'QQQ', 'BABA', 'NIO', 'PLTR', 'SOFI',
                    'F', 'BAC', 'AAL', 'CCL', 'AMC', 'GME', 'BB', 'RIVN',
                    'COIN', 'HOOD', 'LCID', 'RIVN', 'DKNG', 'ROKU', 'SQ'
                ]
                print(f"Using fallback universe: {len(symbols)} stocks")
        else:
            # Default high-volume stocks for pre-market scanning
            symbols = [
                'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NVDA', 'TSLA',
                'AMD', 'NFLX', 'SPY', 'QQQ', 'BABA', 'NIO', 'PLTR', 'SOFI',
                'F', 'BAC', 'AAL', 'CCL', 'AMC', 'GME', 'BB', 'RIVN',
                'COIN', 'HOOD', 'LCID', 'RIVN', 'DKNG', 'ROKU', 'SQ'
            ]
    
    engine = PreMarketExplodeEngine()
    return engine.scan_premarket_universe(symbols)


if __name__ == "__main__":
    # Test the engine
    print("Testing Pre-Market Explode Engine...")
    
    # Check if pre-market hours
    engine = PreMarketExplodeEngine()
    if engine.is_premarket_hours():
        print("Currently in pre-market hours!")
    else:
        print("Not in pre-market hours, but analyzing anyway...")
    
    # Test single symbol
    result = engine.analyze('TSLA')
    print(f"\nTSLA Pre-Market Analysis:")
    print(f"Signal: {result.signal}")
    print(f"Confidence: {result.confidence}")
    print(f"Explosion Score: {result.technical_indicators.get('explosion_score', 0)}")
    print(f"Gap: {result.technical_indicators.get('gap_percentage', 0)}%")
    
    # Test scan
    print("\n\nScanning for pre-market movers...")
    candidates = run_premarket_scan(['AAPL', 'TSLA', 'SPY', 'AMC', 'NVDA'])
    
    print("\nTop Pre-Market Explosion Candidates:")
    for candidate in candidates[:5]:
        print(f"{candidate['symbol']}: Score {candidate['explosion_score']}, "
              f"Gap {candidate['gap_percentage']}%, "
              f"Volume {candidate['volume_ratio']}x - {candidate['recommendation']}")