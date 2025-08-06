#!/usr/bin/env python3
"""
Engine Factory - Creates analysis engines with appropriate data providers
Following Factory pattern for clean dependency injection
"""

from typing import Dict, Optional
print("[ENGINE_FACTORY] Starting imports...")
from data_provider import MarketDataProvider
print("[ENGINE_FACTORY] Imported MarketDataProvider")
# from ibkr_data_provider import IBKRDataProvider  # Import on demand to avoid blocking
# from yahoo_data_provider import YahooDataProvider  # BAQVAS uses only IBKR
from mock_data_provider import MockDataProvider
print("[ENGINE_FACTORY] Imported MockDataProvider")

# Import refactored engines - one at a time with debug
print("[ENGINE_FACTORY] Importing quantum_analysis_engine_v2...")
from quantum_analysis_engine_v2 import QuantumAnalysisEngine
print("[ENGINE_FACTORY] [OK] Imported QuantumAnalysisEngine")

# Adding grok engine
print("[ENGINE_FACTORY] Importing quantum_grok_engine_v2_fixed...")
from quantum_grok_engine_v2_fixed import QuantumGrokEngine
print("[ENGINE_FACTORY] [OK] Imported QuantumGrokEngine")

# Adding HMR engine
print("[ENGINE_FACTORY] Importing hmr_analysis_engine...")
from hmr_analysis_engine import HumanMachineRelationEngine
print("[ENGINE_FACTORY] [OK] Imported HumanMachineRelationEngine")
import sys
sys.stdout.flush()  # Force flush output
print("[ENGINE_FACTORY] DEBUG: About to import OOB engine", flush=True)

# Adding OOB engine
print("[ENGINE_FACTORY] Importing oob_volatility_engine...", flush=True)
import sys
sys.stdout.flush()
sys.stderr.flush()
try:
    from oob_volatility_engine import OutOfBoxVolatilityEngine
    print("[ENGINE_FACTORY] [OK] Imported OutOfBoxVolatilityEngine", flush=True)
except Exception as e:
    print(f"[ENGINE_FACTORY] ERROR importing OOB: {e}", flush=True)
    import traceback
    traceback.print_exc()
    raise

# Adding HMR Advanced engine
print("[ENGINE_FACTORY] Importing hmr_advanced_engine_fixed_v2...")
from hmr_advanced_engine_fixed_v2 import HMRAdvancedEngine
print("[ENGINE_FACTORY] [OK] Imported HMRAdvancedEngine")
# from eod_predictor_engine_fixed import EndOfDayPredictorEngine
# from premarket_explode_engine import PreMarketExplodeEngine

from analysis_engine import MarketAnalysisEngine, AnalysisResult
print("[ENGINE_FACTORY] Imported MarketAnalysisEngine, AnalysisResult")
from engine_wrapper import EngineWrapper, EODPredictorEngineWrapper, PreMarketExplodeEngineWrapper
print("[ENGINE_FACTORY] All imports complete!")


class EngineFactory:
    """Factory for creating analysis engines with data providers"""
    
    def __init__(self):
        # Don't initialize ANY data providers during factory creation
        # Create them lazily when actually requested
        self.data_providers = {}
        self._ibkr_provider = None
        self._mock_provider = None
        
        # Initialize engine configurations
        self._init_engine_configs()
        
    def _get_mock_provider(self):
        """Get mock data provider, creating it lazily"""
        if self._mock_provider is None:
            print("[FACTORY] Creating mock data provider...")
            self._mock_provider = MockDataProvider()
        return self._mock_provider
    
    def _get_ibkr_provider(self):
        """Get IBKR data provider, creating it lazily"""
        if self._ibkr_provider is None:
            print("[FACTORY] Creating IBKR data provider...")
            from ibkr_data_provider_fixed import IBKRDataProvider
            self._ibkr_provider = IBKRDataProvider()
        return self._ibkr_provider
    
    def _init_engine_configs(self):
        """Initialize engine configurations"""
        # Engine configurations - start with just quantum
        self.engine_configs = {
            'quantum': {
                'engine_class': QuantumAnalysisEngine,
                'default_provider': 'ibkr',
                'description': 'Quantum analysis with technical indicators'
            },
            'grok': {
                'engine_class': QuantumGrokEngine,
                'default_provider': 'ibkr',
                'description': 'Quantum Grok - ML-based explosive move prediction using XGBoost'
            },
            'hmr': {
                'engine_class': HumanMachineRelationEngine,
                'default_provider': 'ibkr',
                'description': 'Human-Machine relation with time-of-day patterns and gamma/volume analysis'
            },
            'oob': {
                'engine_class': OutOfBoxVolatilityEngine,
                'default_provider': 'ibkr',
                'description': 'Out-of-Box volatility predictor with entropy and sentiment analysis'
            },
            'hmr_advanced': {
                'engine_class': HMRAdvancedEngine,
                'default_provider': 'ibkr',
                'description': 'Advanced Human-Machine Relation with time-based patterns, XGBoost ML, and options gamma integration'
            },
            # Temporarily disabled - might be blocking startup
            # 'eod_predictor': {
            #     'engine_class': EndOfDayPredictorEngine,
            #     'default_provider': 'ibkr',
            #     'description': 'End of Day Predictor - Post-10 AM intraday scan for EOD price targets with volume/liquidity analysis'
            # },
            # 'premarket_explode': {
            #     'engine_class': PreMarketExplodeEngine,
            #     'default_provider': 'ibkr',  # Use IBKR for all data
            #     'description': 'Pre-Market Explode - 7-9:15 AM ET scanner for explosive intraday candidates with gap/volume analysis'
            # }
        }
    
    # Removed duplicate _get_ibkr_provider method - using the cleaner version above
    
    def create_engine(self, engine_name: str, data_provider_name: Optional[str] = None) -> MarketAnalysisEngine:
        """
        Create an analysis engine with specified data provider
        
        Args:
            engine_name: Name of the engine ('quantum', 'grok')
            data_provider_name: Name of data provider ('ibkr', 'yahoo'), 
                               if None uses default for engine
        
        Returns:
            Configured analysis engine
        """
        if engine_name not in self.engine_configs:
            raise ValueError(f"Unknown engine: {engine_name}")
        
        config = self.engine_configs[engine_name]
        
        # Determine data provider
        if data_provider_name is None:
            data_provider_name = config['default_provider']
        
        # Get data provider lazily
        if data_provider_name == 'ibkr':
            print(f"[ENGINE FACTORY] IBKR requested for {engine_name}, getting provider...")
            data_provider = self._get_ibkr_provider()
        elif data_provider_name == 'mock':
            print(f"[ENGINE FACTORY] Mock requested for {engine_name}, getting provider...")
            data_provider = self._get_mock_provider()
        else:
            raise ValueError(f"Unknown data provider: {data_provider_name}")
        
        # Create engine with data provider
        engine_class = config['engine_class']
        
        print(f"[ENGINE FACTORY] Creating {engine_name} with class {engine_class.__name__} from module {engine_class.__module__}")
        
        # Use wrappers for engines that need adaptation
        if engine_name == 'eod_predictor':
            print(f"[ENGINE FACTORY] Using EODPredictorEngineWrapper for {engine_name}")
            return EODPredictorEngineWrapper(engine_class, data_provider)
        elif engine_name == 'premarket_explode':
            print(f"[ENGINE FACTORY] Using PreMarketExplodeEngineWrapper for {engine_name}")
            return PreMarketExplodeEngineWrapper(engine_class, data_provider)
        else:
            return engine_class(data_provider=data_provider)
    
    def get_available_engines(self) -> Dict[str, str]:
        """Get available engines and their descriptions"""
        return {
            name: config['description'] 
            for name, config in self.engine_configs.items()
        }
    
    def get_available_providers(self) -> Dict[str, MarketDataProvider]:
        """Get available data providers"""
        return self.data_providers.copy()
    
    def get_provider_status(self, provider_name: str) -> Dict:
        """Get connection status for a data provider"""
        if provider_name not in self.data_providers:
            return {'error': f'Unknown provider: {provider_name}'}
        
        provider = self.data_providers[provider_name]
        return provider.get_connection_status()
    
    def create_engine_matrix(self) -> Dict[str, Dict[str, MarketAnalysisEngine]]:
        """
        Create all possible engine/provider combinations
        Useful for testing or comparison
        """
        matrix = {}
        
        for engine_name in self.engine_configs:
            matrix[engine_name] = {}
            for provider_name in self.data_providers:
                try:
                    engine = self.create_engine(engine_name, provider_name)
                    matrix[engine_name][provider_name] = engine
                except Exception as e:
                    print(f"Failed to create {engine_name} with {provider_name}: {e}")
        
        return matrix