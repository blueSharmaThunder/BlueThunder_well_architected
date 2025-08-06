#!/usr/bin/env python3
"""
Engine Wrapper - Adapts engines with old AnalysisResult format to new format
Preserves core engine logic while fixing compatibility issues
"""

from analysis_engine import AnalysisResult, MarketAnalysisEngine
from typing import Any, Dict
import pandas as pd


class EngineWrapper(MarketAnalysisEngine):
    """Wraps engines that use the old AnalysisResult format"""
    
    def __init__(self, engine_class, data_provider):
        super().__init__(data_provider)
        # Create the actual engine but don't inherit from it
        self._engine = engine_class(data_provider)
        self.engine_name = engine_class.__name__
    
    def calculate_technical_indicators(self, df: pd.DataFrame) -> Dict:
        """Delegate to wrapped engine if it has the method"""
        if hasattr(self._engine, 'calculate_technical_indicators'):
            return self._engine.calculate_technical_indicators(df)
        else:
            # Fallback implementation
            return {
                'current_price': float(df['close'].iloc[-1]) if len(df) > 0 else 0
            }
    
    def generate_signal(self, indicators: Dict) -> tuple[str, str]:
        """Delegate to wrapped engine if it has the method"""
        if hasattr(self._engine, 'generate_signal'):
            return self._engine.generate_signal(indicators)
        else:
            # Fallback - return HOLD with LOW confidence
            return "HOLD", "LOW"
    
    def calculate_price_targets(self, df: pd.DataFrame, indicators: Dict) -> Dict:
        """Delegate to wrapped engine if it has the method"""
        if hasattr(self._engine, 'calculate_price_targets'):
            return self._engine.calculate_price_targets(df, indicators)
        else:
            # Fallback - return empty targets
            return {}
    
    def analyze(self, symbol: str, period: str = '1 Y') -> AnalysisResult:
        """Wrap the engine's analyze method to convert result format"""
        # First, monkey-patch AnalysisResult in the engine's module
        if hasattr(self._engine, '__module__'):
            import sys
            module = sys.modules.get(self._engine.__module__)
            if module and hasattr(module, 'AnalysisResult'):
                # Replace with a factory function
                original_result = module.AnalysisResult
                
                def AnalysisResultFactory(*args, **kwargs):
                    # Handle old-style constructor
                    if 'engine' in kwargs:
                        # Create new-style result
                        symbol = args[0] if args else kwargs.get('symbol', 'UNKNOWN')
                        result = AnalysisResult(symbol)
                        result.signal = kwargs.get('signal', 'HOLD')
                        result.confidence = kwargs.get('confidence', 'LOW')
                        if 'analysis' in kwargs:
                            analysis = kwargs['analysis']
                            result.current_price = analysis.get('current_price')
                            result.error = analysis.get('error')
                            result.price_targets = analysis.get('price_targets', {})
                            # Store other analysis items as technical indicators
                            result.technical_indicators = {
                                k: v for k, v in analysis.items() 
                                if k not in ['current_price', 'error', 'price_targets']
                            }
                        return result
                    else:
                        # Use original constructor
                        return AnalysisResult(*args, **kwargs)
                
                # Temporarily replace
                module.AnalysisResult = AnalysisResultFactory
                
                try:
                    # Call the wrapped engine's analyze method
                    result = self._engine.analyze(symbol, period)
                    
                    # Restore original
                    module.AnalysisResult = original_result
                    
                    # Ensure it's a proper AnalysisResult
                    if isinstance(result, AnalysisResult):
                        return result
                    else:
                        # Convert if needed
                        new_result = AnalysisResult(symbol)
                        if hasattr(result, 'signal'):
                            new_result.signal = result.signal
                        if hasattr(result, 'confidence'):
                            new_result.confidence = result.confidence
                        if hasattr(result, 'current_price'):
                            new_result.current_price = result.current_price
                        if hasattr(result, 'price_targets'):
                            new_result.price_targets = result.price_targets
                        if hasattr(result, 'technical_indicators'):
                            new_result.technical_indicators = result.technical_indicators
                        if hasattr(result, 'error'):
                            new_result.error = result.error
                        return new_result
                except Exception as e:
                    # Restore original
                    module.AnalysisResult = original_result
                    raise e
        
        # Fallback to simple call
        try:
            result = self._engine.analyze(symbol, period)
            if isinstance(result, AnalysisResult):
                return result
            
            # Create safe result
            safe_result = AnalysisResult(symbol)
            safe_result.signal = "HOLD"
            safe_result.confidence = "LOW"
            safe_result.error = "Engine returned unexpected result format"
            return safe_result
            
        except Exception as e:
            # If anything goes wrong, return a safe result
            result = AnalysisResult(symbol)
            result.error = f"Engine error: {str(e)}"
            result.signal = "HOLD"
            result.confidence = "LOW"
            return result


class EODPredictorEngineWrapper(EngineWrapper):
    """Special wrapper for EOD Predictor Engine"""
    
    def __init__(self, engine_class, data_provider):
        super().__init__(engine_class, data_provider)
    
    def analyze(self, symbol: str, period: str = '1 D') -> AnalysisResult:
        """EOD Predictor always uses 1 D period"""
        return super().analyze(symbol, '1 D')


class PreMarketExplodeEngineWrapper(EngineWrapper):
    """Special wrapper for PreMarket Explode Engine"""
    
    def __init__(self, engine_class, data_provider):
        super().__init__(engine_class, data_provider)
    
    def analyze(self, symbol: str, period: str = '1 D') -> AnalysisResult:
        """PreMarket always uses 1 D period"""
        return super().analyze(symbol, '1 D')