#!/usr/bin/env python3
"""
BAQVAS - BlueThunder AI Quantum Volatility Analytics System
Master Algorithm - Intelligent Engine Fusion

© 2024 BAQVAS - All rights reserved
Combines 7 ML engines with confidence weighting and consensus analysis
Engineered to cut through the Bakwas of trading
"""

import pandas as pd
import numpy as np
from datetime import datetime
import json
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

from engine_factory import EngineFactory

class MasterAlgorithm:
    """Master algorithm that combines all engine signals intelligently"""
    
    def __init__(self):
        """Initialize the master algorithm"""
        print("[MASTER] Initializing MasterAlgorithm...")
        print("[MASTER] Creating EngineFactory...")
        self.factory = EngineFactory()
        print("[MASTER] EngineFactory created successfully")
        
        # All 5 main engines active (excluding time-specific engines)
        self.engines = ['quantum', 'grok', 'hmr', 'oob', 'hmr_advanced']
        print(f"[MASTER] Engines configured: {self.engines}")
        print("[MASTER] MasterAlgorithm initialization complete!")
        
        # Engine characteristics from our analysis
        self.engine_profiles = {
            'quantum': {
                'strength': 'technical_analysis',
                'bias': 'balanced',
                'reliability': 0.75,
                'best_for': 'baseline_analysis'
            },
            'grok': {
                'strength': 'ml_explosive_prediction',
                'bias': 'neutral',
                'reliability': 0.70,
                'best_for': 'explosive_move_detection'
            },
            'hmr': {
                'strength': 'opportunity_detection',
                'bias': 'bullish',
                'reliability': 0.85,  # Highest based on our analysis
                'best_for': 'growth_opportunities'
            },
            'oob': {
                'strength': 'volatility_analysis',
                'bias': 'conservative',
                'reliability': 0.65,
                'best_for': 'market_stability'
            },
            'hmr_advanced': {
                'strength': 'time_pattern_ml_analysis',
                'bias': 'adaptive',
                'reliability': 0.80,  # High reliability due to ML
                'best_for': 'explosive_move_prediction'
            },
            'eod_predictor': {
                'strength': 'intraday_eod_prediction',
                'bias': 'bullish',
                'reliability': 0.75,  # Good for intraday
                'best_for': 'end_of_day_targets',
                'time_restricted': True,  # Only after 10 AM
                'special_column': 'eod_target'  # Has its own column
            },
            'premarket_explode': {
                'strength': 'premarket_explosion_detection',
                'bias': 'neutral',
                'reliability': 0.70,  # Pre-market is less reliable
                'best_for': 'gap_and_volume_explosions',
                'time_restricted': True,  # Only 7 AM - 9:15 AM ET
                'special_column': 'premarket'  # Has its own column
            }
        }
        
        # Confidence weights
        self.confidence_weights = {
            'HIGH': 3.0,
            'MEDIUM': 2.0,
            'LOW': 1.0
        }
        
        # Signal weights
        self.signal_weights = {
            'BUY': 1.0,
            'SELL': -1.0,
            'HOLD': 0.0
        }
    
    def analyze_symbol(self, symbol: str, period: str = '3 Y') -> Dict:
        """
        Analyze a symbol using all engines and provide master recommendation
        
        Args:
            symbol: Stock symbol to analyze
            period: Analysis period
        
        Returns:
            Master analysis with consensus and confidence-weighted recommendation
        """
        print(f"Master Algorithm analyzing {symbol}...")
        print(f"DEBUG: analyze_symbol called for symbol='{symbol}', period='{period}'")
        
        # Collect predictions from all engines
        engine_predictions = {}
        failed_engines = []
        
        for engine_name in self.engines:
            print(f"DEBUG: Processing engine '{engine_name}' for symbol '{symbol}'...")
            try:
                print(f"DEBUG: Creating engine '{engine_name}' with IBKR provider...")
                print(f"DEBUG: Factory data providers: {list(self.factory.data_providers.keys())}")
                
                # Try to create engine with IBKR
                try:
                    engine = self.factory.create_engine(engine_name, 'ibkr')
                    print(f"DEBUG: Engine '{engine_name}' created successfully with IBKR - Type: {type(engine).__name__}")
                except RuntimeError as e:
                    print(f"ERROR: Cannot create engine '{engine_name}' - IBKR connection failed: {e}")
                    failed_engines.append((engine_name, f"IBKR connection failed: {str(e)}"))
                    continue
                
                print(f"DEBUG: Starting analysis with engine '{engine_name}' for symbol '{symbol}'...")
                result = engine.analyze(symbol, period)
                print(f"DEBUG: Analysis completed for engine '{engine_name}', checking for errors...")
                
                if result.error:
                    print(f"DEBUG: Engine '{engine_name}' returned error: {result.error}")
                    failed_engines.append((engine_name, result.error))
                    continue
                
                print(f"DEBUG: Engine '{engine_name}' analysis successful")
                # Extract standardized prediction
                # Handle new AnalysisResult format where data is in analysis dict
                current_price = None
                if hasattr(result, 'analysis') and isinstance(result.analysis, dict):
                    current_price = result.analysis.get('current_price', 0)
                elif hasattr(result, 'current_price'):
                    current_price = result.current_price
                
                price_targets = None
                if hasattr(result, 'analysis') and isinstance(result.analysis, dict):
                    price_targets = result.analysis.get('price_targets', {})
                elif hasattr(result, 'price_targets'):
                    price_targets = result.price_targets
                
                prediction = {
                    'engine': engine_name,
                    'current_price': current_price,
                    'signal': result.signal,
                    'confidence': result.confidence,
                    'price_targets': price_targets,
                    'recommendation': result.analysis.get('recommendation', '') if hasattr(result, 'analysis') else ''
                }
                
                engine_predictions[engine_name] = prediction
                print(f"  + {engine_name}: {result.signal} ({result.confidence})")
                
            except Exception as e:
                print(f"DEBUG: Exception in engine '{engine_name}': {e}")
                import traceback
                print(f"DEBUG: Engine '{engine_name}' traceback: {traceback.format_exc()}")
                failed_engines.append((engine_name, str(e)))
                print(f"  - {engine_name}: ERROR")
        
        print(f"DEBUG: Completed all engines for '{symbol}'. Successful: {len(engine_predictions)}, Failed: {len(failed_engines)}")
        
        # Generate master recommendation
        print(f"DEBUG: Generating master recommendation for '{symbol}'...")
        master_recommendation = self._generate_master_recommendation(
            symbol, engine_predictions, failed_engines
        )
        print(f"DEBUG: Master recommendation generated for '{symbol}'")
        
        return master_recommendation
    
    def _generate_master_recommendation(self, symbol: str, predictions: Dict, failed: List) -> Dict:
        """Generate the master recommendation from all engine predictions"""
        
        if not predictions:
            return {
                'symbol': symbol,
                'master_signal': 'HOLD',
                'master_confidence': 'LOW',
                'agreement_score': 0,
                'recommendation': 'No valid predictions available',
                'error': 'All engines failed',
                'failed_engines': failed
            }
        
        # Calculate consensus and weighted signals
        consensus_analysis = self._calculate_consensus(predictions)
        confidence_weighted_signal = self._calculate_weighted_signal(predictions)
        risk_assessment = self._assess_risk_factors(predictions)
        opportunity_assessment = self._assess_opportunities(predictions)
        
        # Generate master signal
        master_signal = self._determine_master_signal(
            consensus_analysis, confidence_weighted_signal, risk_assessment, opportunity_assessment
        )
        
        # Calculate master confidence
        master_confidence = self._determine_master_confidence(
            consensus_analysis, predictions
        )
        
        # Generate recommendation text
        recommendation_text = self._generate_recommendation_text(
            consensus_analysis, master_signal, master_confidence, risk_assessment, opportunity_assessment
        )
        
        # Price target consensus
        price_target_consensus = self._calculate_price_target_consensus(predictions)
        
        return {
            'symbol': symbol,
            'timestamp': datetime.now().isoformat(),
            'master_signal': master_signal,
            'master_confidence': master_confidence,
            'agreement_score': consensus_analysis['agreement_score'],
            'engines_used': len(predictions),
            'failed_engines': failed,
            'consensus_analysis': consensus_analysis,
            'confidence_weighted_signal': confidence_weighted_signal,
            'risk_assessment': risk_assessment,
            'opportunity_assessment': opportunity_assessment,
            'price_targets': price_target_consensus,
            'recommendation': recommendation_text,
            'individual_predictions': predictions,
            'analysis_metadata': {
                'total_engines': len(self.engines),
                'successful_engines': len(predictions),
                'success_rate': len(predictions) / len(self.engines) * 100
            }
        }
    
    def _calculate_consensus(self, predictions: Dict) -> Dict:
        """Calculate signal consensus among engines"""
        
        signals = [pred['signal'] for pred in predictions.values()]
        signal_counts = {signal: signals.count(signal) for signal in set(signals)}
        
        # Find consensus
        if not signal_counts:
            consensus_signal = 'HOLD'
            agreement_score = 0
        else:
            consensus_signal = max(signal_counts, key=signal_counts.get)
            agreement_score = signal_counts[consensus_signal] / len(signals) * 100
        
        # Agreement strength classification
        if agreement_score >= 75:
            agreement_strength = 'STRONG'
        elif agreement_score >= 50:
            agreement_strength = 'MODERATE'
        else:
            agreement_strength = 'WEAK'
        
        return {
            'consensus_signal': consensus_signal,
            'agreement_score': agreement_score,
            'agreement_strength': agreement_strength,
            'signal_distribution': signal_counts,
            'engines_agreeing': signal_counts.get(consensus_signal, 0),
            'total_engines': len(predictions)
        }
    
    def _calculate_weighted_signal(self, predictions: Dict) -> Dict:
        """Calculate confidence-weighted signal"""
        
        total_weight = 0
        weighted_signal_score = 0
        
        for engine_name, pred in predictions.items():
            # Get engine reliability multiplier
            engine_reliability = self.engine_profiles[engine_name]['reliability']
            
            # Get confidence weight
            confidence_weight = self.confidence_weights[pred['confidence']]
            
            # Get signal weight
            signal_weight = self.signal_weights[pred['signal']]
            
            # Calculate total weight for this prediction
            prediction_weight = confidence_weight * engine_reliability
            
            # Add to weighted score
            weighted_signal_score += signal_weight * prediction_weight
            total_weight += prediction_weight
        
        # Calculate final weighted signal
        if total_weight > 0:
            final_score = weighted_signal_score / total_weight
        else:
            final_score = 0
        
        # Convert score to signal
        if final_score > 0.3:
            weighted_signal = 'BUY'
        elif final_score < -0.3:
            weighted_signal = 'SELL'
        else:
            weighted_signal = 'HOLD'
        
        return {
            'weighted_signal': weighted_signal,
            'signal_score': final_score,
            'total_weight': total_weight,
            'confidence_distribution': self._get_confidence_distribution(predictions)
        }
    
    def _assess_risk_factors(self, predictions: Dict) -> Dict:
        """Assess risk factors from engine predictions"""
        
        risk_signals = 0
        risk_factors = []
        
        # Count SELL signals
        sell_signals = sum(1 for pred in predictions.values() if pred['signal'] == 'SELL')
        
        # High confidence SELL signals are strong risk indicators
        high_conf_sell = sum(1 for pred in predictions.values() 
                           if pred['signal'] == 'SELL' and pred['confidence'] == 'HIGH')
        
        # Quantum Grok engine detecting explosive downward moves
        quantum_grok_sell = predictions.get('grok', {}).get('signal') == 'SELL'
        
        # Multiple engines showing SELL
        if sell_signals >= 2:
            risk_factors.append(f"{sell_signals} engines recommend SELL")
            risk_signals += sell_signals
        
        if high_conf_sell > 0:
            risk_factors.append(f"{high_conf_sell} high-confidence SELL signals")
            risk_signals += high_conf_sell * 2
        
        if quantum_grok_sell:
            risk_factors.append("Quantum Grok predicts explosive downward move")
            risk_signals += 2  # Higher weight for ML prediction
        
        # Risk level
        if risk_signals >= 4:
            risk_level = 'HIGH'
        elif risk_signals >= 2:
            risk_level = 'MEDIUM'
        else:
            risk_level = 'LOW'
        
        return {
            'risk_level': risk_level,
            'risk_score': risk_signals,
            'risk_factors': risk_factors,
            'sell_signals': sell_signals,
            'high_conf_sell': high_conf_sell
        }
    
    def _assess_opportunities(self, predictions: Dict) -> Dict:
        """Assess opportunity factors from engine predictions"""
        
        opportunity_signals = 0
        opportunity_factors = []
        
        # Count BUY signals
        buy_signals = sum(1 for pred in predictions.values() if pred['signal'] == 'BUY')
        
        # High confidence BUY signals are strong opportunity indicators
        high_conf_buy = sum(1 for pred in predictions.values() 
                          if pred['signal'] == 'BUY' and pred['confidence'] == 'HIGH')
        
        # HMR engine BUY signals (specialized in opportunities)
        hmr_opportunity = predictions.get('hmr', {}).get('signal') == 'BUY'
        hmr_high_conf = (predictions.get('hmr', {}).get('signal') == 'BUY' and 
                        predictions.get('hmr', {}).get('confidence') == 'HIGH')
        
        # Multiple engines showing BUY
        if buy_signals >= 2:
            opportunity_factors.append(f"{buy_signals} engines recommend BUY")
            opportunity_signals += buy_signals
        
        if high_conf_buy > 0:
            opportunity_factors.append(f"{high_conf_buy} high-confidence BUY signals")
            opportunity_signals += high_conf_buy * 2
        
        if hmr_high_conf:
            opportunity_factors.append("HMR engine (opportunity specialist) shows high-confidence BUY")
            opportunity_signals += 2
        elif hmr_opportunity:
            opportunity_factors.append("HMR engine shows BUY signal")
            opportunity_signals += 1
        
        # Opportunity level
        if opportunity_signals >= 4:
            opportunity_level = 'HIGH'
        elif opportunity_signals >= 2:
            opportunity_level = 'MEDIUM'
        else:
            opportunity_level = 'LOW'
        
        return {
            'opportunity_level': opportunity_level,
            'opportunity_score': opportunity_signals,
            'opportunity_factors': opportunity_factors,
            'buy_signals': buy_signals,
            'high_conf_buy': high_conf_buy
        }
    
    def _determine_master_signal(self, consensus, weighted_signal, risk_assessment, opportunity_assessment) -> str:
        """Determine the final master signal"""
        
        # Start with consensus
        master_signal = consensus['consensus_signal']
        
        # Override with weighted signal if there's strong confidence weighting but weak consensus
        if consensus['agreement_strength'] == 'WEAK' and abs(weighted_signal['signal_score']) > 0.5:
            master_signal = weighted_signal['weighted_signal']
        
        # Risk override: Strong risk factors can override BUY signals
        if master_signal == 'BUY' and risk_assessment['risk_level'] == 'HIGH':
            master_signal = 'HOLD'  # Reduce to HOLD due to high risk
        
        # Opportunity override: Strong opportunities can override SELL signals in low risk
        if (master_signal == 'SELL' and 
            opportunity_assessment['opportunity_level'] == 'HIGH' and 
            risk_assessment['risk_level'] == 'LOW'):
            master_signal = 'HOLD'  # Reduce to HOLD due to conflicting signals
        
        return master_signal
    
    def _determine_master_confidence(self, consensus, predictions) -> str:
        """Determine the master confidence level"""
        
        # Base confidence on agreement and individual confidence levels
        agreement_score = consensus['agreement_score']
        
        # Count confidence levels
        high_conf_count = sum(1 for pred in predictions.values() if pred['confidence'] == 'HIGH')
        medium_conf_count = sum(1 for pred in predictions.values() if pred['confidence'] == 'MEDIUM')
        total_engines = len(predictions)
        
        # Strong agreement (75%+) with any high confidence = HIGH
        if agreement_score >= 75 and high_conf_count >= 1:
            return 'HIGH'
        
        # Strong agreement (75%+) with majority medium+ confidence = HIGH
        if agreement_score >= 75 and (high_conf_count + medium_conf_count) >= total_engines * 0.6:
            return 'HIGH'
        
        # Good agreement (50-74%) with multiple high confidence = HIGH
        if agreement_score >= 50 and high_conf_count >= 2:
            return 'HIGH'
        
        # Good agreement (50-74%) with some confidence = MEDIUM
        if agreement_score >= 50 and (high_conf_count + medium_conf_count) >= total_engines * 0.5:
            return 'MEDIUM'
        
        # Weak agreement but high individual confidence = MEDIUM
        if high_conf_count >= 1 and agreement_score >= 25:
            return 'MEDIUM'
        
        # Everything else = LOW
        return 'LOW'
    
    def _generate_recommendation_text(self, consensus, master_signal, master_confidence, 
                                    risk_assessment, opportunity_assessment) -> str:
        """Generate human-readable recommendation text"""
        
        # Base recommendation
        signal_text = f"**{master_signal}** ({master_confidence} confidence)"
        
        # Agreement context
        agreement = consensus['agreement_score']
        engines_agreeing = consensus['engines_agreeing']
        total_engines = consensus['total_engines']
        
        agreement_text = f"{engines_agreeing}/{total_engines} engines agree ({agreement:.0f}%)"
        
        # Risk/opportunity context
        risk_text = ""
        if risk_assessment['risk_level'] == 'HIGH':
            risk_text = f" [HIGH RISK: {', '.join(risk_assessment['risk_factors'][:2])}]"
        elif risk_assessment['risk_level'] == 'MEDIUM':
            risk_text = f" [Moderate risk: {len(risk_assessment['risk_factors'])} risk factors]"
        
        opportunity_text = ""
        if opportunity_assessment['opportunity_level'] == 'HIGH':
            opportunity_text = f" [HIGH OPPORTUNITY: {', '.join(opportunity_assessment['opportunity_factors'][:2])}]"
        elif opportunity_assessment['opportunity_level'] == 'MEDIUM':
            opportunity_text = f" [Moderate opportunity: {len(opportunity_assessment['opportunity_factors'])} positive factors]"
        
        # Strategy suggestion
        strategy_text = ""
        if master_signal == 'BUY':
            if master_confidence == 'HIGH':
                strategy_text = " | Consider strong position"
            elif risk_assessment['risk_level'] == 'LOW':
                strategy_text = " | Consider moderate position with stops"
            else:
                strategy_text = " | Consider small position, monitor closely"
        elif master_signal == 'SELL':
            if master_confidence == 'HIGH':
                strategy_text = " | Consider exit or short position"
            else:
                strategy_text = " | Consider reducing position or hedging"
        else:  # HOLD
            if opportunity_assessment['opportunity_level'] == 'HIGH':
                strategy_text = " | Monitor for entry opportunity"
            elif risk_assessment['risk_level'] == 'HIGH':
                strategy_text = " | Avoid new positions, consider exits"
            else:
                strategy_text = " | Maintain current positions"
        
        return f"{signal_text} | {agreement_text}{risk_text}{opportunity_text}{strategy_text}"
    
    def _calculate_price_target_consensus(self, predictions: Dict) -> Dict:
        """Calculate intelligent consensus price targets from all engines"""
        
        target_consensus = {}
        current_price = None
        
        # Get current price from predictions
        for pred in predictions.values():
            if pred.get('current_price'):
                current_price = pred['current_price']
                break
        
        if not current_price:
            return {}
        
        for horizon in ['1_day', '7_day', '15_day', '30_day']:
            weighted_targets = []
            weighted_changes = []
            engine_data = []
            
            for engine_name, pred in predictions.items():
                price_targets = pred.get('price_targets', {})
                if horizon in price_targets:
                    target_data = price_targets[horizon]
                    
                    # Extract target price and change
                    target_price = target_data.get('target', target_data.get('price'))
                    change_pct = target_data.get('change_pct', target_data.get('expected_return'))
                    
                    if target_price and change_pct is not None:
                        # Get engine reliability and confidence weights
                        engine_reliability = self.engine_profiles[engine_name]['reliability']
                        confidence_weight = self.confidence_weights[pred['confidence']]
                        
                        # Calculate total weight for this prediction
                        total_weight = engine_reliability * confidence_weight
                        
                        weighted_targets.append((target_price, total_weight))
                        weighted_changes.append((change_pct, total_weight))
                        
                        engine_data.append({
                            'engine': engine_name,
                            'target': target_price,
                            'change': change_pct,
                            'confidence': pred['confidence'],
                            'weight': total_weight
                        })
            
            if weighted_targets:
                # Calculate weighted consensus
                total_weight = sum(weight for _, weight in weighted_targets)
                
                if total_weight > 0:
                    consensus_target = sum(price * weight for price, weight in weighted_targets) / total_weight
                    consensus_change = sum(change * weight for change, weight in weighted_changes) / total_weight
                    
                    # Calculate confidence in consensus
                    raw_targets = [price for price, _ in weighted_targets]
                    price_spread = (max(raw_targets) - min(raw_targets)) / np.mean(raw_targets) * 100 if len(raw_targets) > 1 else 0
                    
                    # Consensus confidence based on agreement and weight distribution
                    if price_spread < 5 and len(weighted_targets) >= 3:
                        consensus_confidence = 'HIGH'
                    elif price_spread < 10 and len(weighted_targets) >= 2:
                        consensus_confidence = 'MEDIUM'
                    else:
                        consensus_confidence = 'LOW'
                    
                    # Conservative and aggressive targets
                    raw_changes = [change for change, _ in weighted_changes]
                    conservative_change = min(raw_changes) if consensus_change > 0 else max(raw_changes)
                    aggressive_change = max(raw_changes) if consensus_change > 0 else min(raw_changes)
                    
                    conservative_target = current_price * (1 + conservative_change / 100)
                    aggressive_target = current_price * (1 + aggressive_change / 100)
                    
                    target_consensus[horizon] = {
                        'consensus_target': round(consensus_target, 2),
                        'consensus_change': round(consensus_change, 2),
                        'conservative_target': round(conservative_target, 2),
                        'conservative_change': round(conservative_change, 2),
                        'aggressive_target': round(aggressive_target, 2),
                        'aggressive_change': round(aggressive_change, 2),
                        'target_range': [round(min(raw_targets), 2), round(max(raw_targets), 2)],
                        'change_range': [round(min(raw_changes), 2), round(max(raw_changes), 2)],
                        'price_spread_pct': round(price_spread, 1),
                        'consensus_confidence': consensus_confidence,
                        'engines_contributing': len(weighted_targets),
                        'total_weight': round(total_weight, 2),
                        'engine_breakdown': sorted(engine_data, key=lambda x: x['weight'], reverse=True)
                    }
        
        return target_consensus
    
    def _get_confidence_distribution(self, predictions: Dict) -> Dict:
        """Get distribution of confidence levels"""
        
        confidences = [pred['confidence'] for pred in predictions.values()]
        return {conf: confidences.count(conf) for conf in set(confidences)}
    
    def analyze_multiple_symbols(self, symbols: List[str], period: str = '3 Y') -> Dict:
        """Analyze multiple symbols and rank by recommendation strength"""
        
        # DEBUG: Add extensive logging for troubleshooting
        print("=" * 70)
        print("DEBUG: Starting analyze_multiple_symbols method")
        print(f"DEBUG: Input symbols type: {type(symbols)}")
        print(f"DEBUG: Input symbols value: {symbols}")
        print(f"DEBUG: Input symbols length: {len(symbols) if hasattr(symbols, '__len__') else 'No __len__ method'}")
        
        # Handle case where symbols might be passed as a string instead of list
        if isinstance(symbols, str):
            print("DEBUG: Symbols passed as string, attempting to split...")
            # Split by comma and strip whitespace
            symbols = [s.strip() for s in symbols.split(',') if s.strip()]
            print(f"DEBUG: After splitting: {symbols}")
        
        print(f"Master Algorithm analyzing {len(symbols)} symbols...")
        print(f"DEBUG: Symbols to analyze: {symbols}")
        print("=" * 70)
        
        results = []
        
        for i, symbol in enumerate(symbols):
            print(f"DEBUG: Processing symbol {i+1}/{len(symbols)}: '{symbol}'")
            try:
                print(f"DEBUG: Calling analyze_symbol for '{symbol}'...")
                analysis = self.analyze_symbol(symbol, period)
                print(f"DEBUG: Successfully analyzed '{symbol}'")
                results.append(analysis)
            except Exception as e:
                print(f"DEBUG: Error analyzing {symbol}: {e}")
                import traceback
                print(f"DEBUG: Full traceback: {traceback.format_exc()}")
        
        print(f"DEBUG: Completed analysis loop. Successful analyses: {len(results)}")
        
        # Rank results
        print("DEBUG: Ranking results...")
        ranked_results = self._rank_recommendations(results)
        
        # Generate summary
        print("DEBUG: Generating portfolio summary...")
        summary = self._generate_portfolio_summary(ranked_results)
        
        print("DEBUG: analyze_multiple_symbols completed successfully")
        print("=" * 70)
        
        return {
            'timestamp': datetime.now().isoformat(),
            'symbols_analyzed': len(symbols),
            'successful_analyses': len(results),
            'individual_analyses': ranked_results,
            'portfolio_summary': summary
        }
    
    def _rank_recommendations(self, results: List[Dict]) -> List[Dict]:
        """Rank recommendations by strength and confidence"""
        
        def calculate_strength_score(analysis):
            """Calculate overall strength score for ranking"""
            base_score = 0
            
            # Agreement score foundation (0-100)
            agreement = analysis['agreement_score']
            base_score += agreement
            
            # Confidence boost (more logical)
            confidence_boost = 0
            if analysis['master_confidence'] == 'HIGH':
                confidence_boost = 50  # High confidence adds significant strength
            elif analysis['master_confidence'] == 'MEDIUM':
                confidence_boost = 25  # Medium confidence adds moderate strength
            # LOW confidence adds 0
            
            base_score += confidence_boost
            
            # Signal actionability
            signal_boost = 0
            if analysis['master_signal'] in ['BUY', 'SELL']:
                signal_boost = 20  # Action signals stronger than HOLD
            
            base_score += signal_boost
            
            # Risk/opportunity conviction
            conviction_boost = 0
            if analysis.get('opportunity_assessment', {}).get('opportunity_level') == 'HIGH':
                conviction_boost += 15
            if analysis.get('risk_assessment', {}).get('risk_level') == 'HIGH':
                conviction_boost += 15  # High risk = high conviction
            
            base_score += conviction_boost
            
            # Engines used (more engines = more reliable)
            engines_boost = analysis.get('engines_used', 1) * 2
            base_score += engines_boost
            
            return min(base_score, 200)  # Cap at 200 for reasonable scaling
        
        # Add strength scores and sort
        for analysis in results:
            analysis['strength_score'] = calculate_strength_score(analysis)
        
        return sorted(results, key=lambda x: x['strength_score'], reverse=True)
    
    def _generate_portfolio_summary(self, ranked_results: List[Dict]) -> Dict:
        """Generate portfolio-level summary and recommendations"""
        
        if not ranked_results:
            return {'error': 'No successful analyses'}
        
        # Signal distribution
        signals = [r['master_signal'] for r in ranked_results]
        signal_dist = {signal: signals.count(signal) for signal in set(signals)}
        
        # Confidence distribution
        confidences = [r['master_confidence'] for r in ranked_results]
        conf_dist = {conf: confidences.count(conf) for conf in set(confidences)}
        
        # High-strength recommendations
        high_strength = [r for r in ranked_results if r['strength_score'] > 100]
        
        # Risk/opportunity overview
        high_risk_symbols = [r['symbol'] for r in ranked_results 
                           if r['risk_assessment']['risk_level'] == 'HIGH']
        high_opportunity_symbols = [r['symbol'] for r in ranked_results 
                                  if r['opportunity_assessment']['opportunity_level'] == 'HIGH']
        
        # Top recommendations by category
        top_buys = [r for r in ranked_results if r['master_signal'] == 'BUY'][:5]
        top_sells = [r for r in ranked_results if r['master_signal'] == 'SELL'][:5]
        strong_holds = [r for r in ranked_results if r['master_signal'] == 'HOLD' and r['strength_score'] > 80][:5]
        
        return {
            'total_symbols': len(ranked_results),
            'signal_distribution': signal_dist,
            'confidence_distribution': conf_dist,
            'high_strength_count': len(high_strength),
            'high_risk_symbols': high_risk_symbols,
            'high_opportunity_symbols': high_opportunity_symbols,
            'top_recommendations': {
                'buy': [{'symbol': r['symbol'], 'strength': r['strength_score'], 
                        'confidence': r['master_confidence']} for r in top_buys],
                'sell': [{'symbol': r['symbol'], 'strength': r['strength_score'], 
                         'confidence': r['master_confidence']} for r in top_sells],
                'hold': [{'symbol': r['symbol'], 'strength': r['strength_score'], 
                         'confidence': r['master_confidence']} for r in strong_holds]
            },
            'portfolio_insights': self._generate_portfolio_insights(ranked_results)
        }
    
    def _generate_portfolio_insights(self, results: List[Dict]) -> List[str]:
        """Generate portfolio-level insights"""
        
        insights = []
        
        # Market sentiment
        buy_count = sum(1 for r in results if r['master_signal'] == 'BUY')
        sell_count = sum(1 for r in results if r['master_signal'] == 'SELL')
        total = len(results)
        
        if buy_count > sell_count * 1.5:
            insights.append(f"Bullish market sentiment: {buy_count}/{total} BUY recommendations")
        elif sell_count > buy_count * 1.5:
            insights.append(f"Bearish market sentiment: {sell_count}/{total} SELL recommendations")
        else:
            insights.append(f"Mixed market sentiment: {buy_count} BUY, {sell_count} SELL signals")
        
        # Confidence levels
        high_conf = sum(1 for r in results if r['master_confidence'] == 'HIGH')
        if high_conf > total * 0.3:
            insights.append(f"High conviction market: {high_conf}/{total} high-confidence signals")
        else:
            insights.append("Low conviction market: Few high-confidence signals")
        
        # Risk/opportunity balance
        high_risk = sum(1 for r in results if r['risk_assessment']['risk_level'] == 'HIGH')
        high_opp = sum(1 for r in results if r['opportunity_assessment']['opportunity_level'] == 'HIGH')
        
        if high_opp > high_risk:
            insights.append("Opportunity-rich environment: More upside than downside risk")
        elif high_risk > high_opp:
            insights.append("Risk-heavy environment: Focus on defensive positioning")
        else:
            insights.append("Balanced risk/opportunity environment")
        
        return insights

def run_master_analysis():
    """Run master analysis on a portfolio of symbols"""
    
    # Initialize master algorithm
    master = MasterAlgorithm()
    
    # Test portfolio
    symbols = [
        'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'META', 'TSLA',
        'SPY', 'QQQ', 'JPM', 'JNJ', 'WMT'
    ]
    
    # Run analysis
    results = master.analyze_multiple_symbols(symbols)
    
    # Save results
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_file = f'master_algorithm_results_{timestamp}.json'
    
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2, default=str)
    
    # Display summary
    print("\n" + "=" * 70)
    print("MASTER ALGORITHM PORTFOLIO ANALYSIS")
    print("=" * 70)
    
    summary = results.get('portfolio_summary', {})
    
    if 'error' in summary:
        print(f"Error: {summary['error']}")
        return results
    
    print(f"Symbols Analyzed: {summary.get('total_symbols', 0)}")
    print(f"Signal Distribution: {summary.get('signal_distribution', {})}")
    print(f"High-Strength Signals: {summary.get('high_strength_count', 0)}")
    
    print("\nTOP RECOMMENDATIONS:")
    
    # Top BUY recommendations
    top_buys = summary['top_recommendations']['buy']
    if top_buys:
        print("\nStrongest BUY Signals:")
        for i, rec in enumerate(top_buys[:3], 1):
            print(f"  {i}. {rec['symbol']} (strength: {rec['strength']:.0f}, {rec['confidence']} confidence)")
    
    # Top SELL recommendations
    top_sells = summary['top_recommendations']['sell']
    if top_sells:
        print("\nStrongest SELL Signals:")
        for i, rec in enumerate(top_sells[:3], 1):
            print(f"  {i}. {rec['symbol']} (strength: {rec['strength']:.0f}, {rec['confidence']} confidence)")
    
    # Portfolio insights
    print("\nPORTFOLIO INSIGHTS:")
    for insight in summary['portfolio_insights']:
        print(f"  • {insight}")
    
    print(f"\nDetailed results saved to: {output_file}")
    
    return results

if __name__ == "__main__":
    print("Starting Master Algorithm Analysis...")
    results = run_master_analysis()
    print("\nMaster Algorithm analysis complete!")