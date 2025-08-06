#!/usr/bin/env python3
"""
IBKR Data Provider - Interactive Brokers data source implementation
Fixed version with better market closed error handling
"""

import pandas as pd
from datetime import datetime, time
from typing import Optional, Dict
import time as time_module
from ib_insync import IB, Stock, util
import ib_insync
import pytz

from data_provider import MarketDataProvider


class IBKRDataProvider(MarketDataProvider):
    """Interactive Brokers data provider implementation with market hours handling"""
    
    def __init__(self, host: str = '127.0.0.1', port: int = 7496, client_id_base: int = 12000):
        self.host = host
        self.port = port
        self.client_id_base = client_id_base
        self.ib = None
        self._last_connection_time = 0
        self.eastern = pytz.timezone('US/Eastern')
        
    def is_market_open(self) -> bool:
        """Check if US stock market is currently open"""
        now = datetime.now(self.eastern)
        market_open = time(9, 30)
        market_close = time(16, 0)
        
        # Check if it's a weekday
        if now.weekday() >= 5:  # Saturday = 5, Sunday = 6
            return False
            
        # Check if within market hours
        current_time = now.time()
        return market_open <= current_time <= market_close
    
    def get_safe_whatToShow(self, symbol: str) -> str:
        """Get appropriate whatToShow parameter based on market hours"""
        if self.is_market_open():
            return 'TRADES'
        else:
            # Use MIDPOINT for after hours which is more reliable
            return 'MIDPOINT'
        
    def _get_connection(self):
        """Get or create IB connection with improved error handling"""
        print("DEBUG: _get_connection called")
        
        # Fix event loop issue for Flask threads
        try:
            import asyncio
            asyncio.get_event_loop()
        except RuntimeError:
            print("DEBUG: No event loop in thread, creating one...")
            import asyncio
            asyncio.set_event_loop(asyncio.new_event_loop())
        
        if self.ib is None or not self.ib.isConnected():
            print("DEBUG: Need to establish new IBKR connection")
            
            # Disconnect existing connection if any
            if self.ib:
                print("DEBUG: Disconnecting existing IBKR connection...")
                try:
                    self.ib.disconnect()
                except:
                    pass
            
            print("DEBUG: Creating new IB instance...")
            self.ib = IB()
            
            # Try different ports (Gateway and TWS)
            ports_to_try = [self.port, 7497, 7496] if self.port not in [7497, 7496] else [self.port]
            print(f"DEBUG: Will try ports: {ports_to_try}")
            
            for port in ports_to_try:
                client_id = self.client_id_base + int(time_module.time()) % 1000
                
                try:
                    print(f"DEBUG: Attempting IBKR connection at {self.host}:{port} with client ID {client_id}...")
                    self.ib.connect(self.host, port, clientId=client_id, timeout=10)
                    print(f"DEBUG: Connection attempt completed for port {port}")
                    
                    # Wait for connection to stabilize
                    print("DEBUG: Waiting for connection to stabilize...")
                    self.ib.sleep(0.5)
                    print("DEBUG: Connection wait completed")
                    
                    if self.ib.isConnected():
                        self._last_connection_time = time_module.time()
                        print(f"DEBUG: Connected successfully to IBKR on port {port}!")
                        
                        # Log market status
                        if not self.is_market_open():
                            print("WARNING: Market is currently CLOSED. Historical data requests may be limited.")
                            now = datetime.now(self.eastern)
                            print(f"Current time (Eastern): {now.strftime('%Y-%m-%d %H:%M:%S %Z')}")
                        
                        return self.ib
                    else:
                        print(f"DEBUG: Connection check failed for port {port}")
                        
                except Exception as e:
                    print(f"DEBUG: IBKR connection failed on port {port}: {e}")
                    import traceback
                    print(f"DEBUG: Connection traceback: {traceback.format_exc()}")
                    try:
                        self.ib.disconnect()
                    except:
                        pass
                    
                    # Create new IB instance for next attempt
                    print("DEBUG: Creating new IB instance for next port attempt...")
                    self.ib = IB()
            
            # All attempts failed
            print("DEBUG: All connection attempts failed")
            print("Could not connect to IBKR. Make sure TWS or IB Gateway is running.")
            self.ib = None
            return None
        else:
            print("DEBUG: Using existing IBKR connection")
            return self.ib
    
    def get_historical_data(self, symbol: str, period: str = '1 Y') -> Optional[pd.DataFrame]:
        """Get historical data with market hours handling"""
        print(f"DEBUG: get_historical_data called for {symbol}, period={period}")
        
        try:
            ib_conn = self._get_connection()
            if not ib_conn:
                print(f"DEBUG: No IBKR connection available for {symbol}")
                return None
            
            print(f"DEBUG: Creating contract for {symbol}...")
            contract = Stock(symbol, 'SMART', 'USD')
            print(f"DEBUG: Contract created for {symbol}: {contract}")
            
            # Qualify the contract
            print(f"DEBUG: Qualifying contract for {symbol}...")
            ib_conn.qualifyContracts(contract)
            print(f"DEBUG: Contract qualified for {symbol}")
            
            # Determine appropriate parameters based on market hours
            what_to_show = self.get_safe_whatToShow(symbol)
            use_rth = True  # Default to regular trading hours
            
            # If market is closed, we might want to be more flexible
            if not self.is_market_open():
                print(f"INFO: Market closed, using {what_to_show} data type")
                # For some data types, we might want to include extended hours
                if what_to_show == 'MIDPOINT':
                    use_rth = False  # Include extended hours for MIDPOINT
            
            # Request historical data with better error handling
            print(f"DEBUG: Requesting historical data for {symbol} (period={period}, whatToShow={what_to_show}, useRTH={use_rth})...")
            
            try:
                bars = ib_conn.reqHistoricalData(
                    contract,
                    endDateTime='',  # Empty string for current time
                    durationStr=period,
                    barSizeSetting='1 day',
                    whatToShow=what_to_show,
                    useRTH=use_rth,
                    formatDate=1,
                    keepUpToDate=False,  # Important: False to avoid subscription issues
                    timeout=30
                )
            except Exception as req_error:
                print(f"ERROR: Historical data request failed: {req_error}")
                
                # Try fallback options
                if "No market data permissions" in str(req_error):
                    print("ERROR: No market data permissions for this symbol")
                    return None
                elif "invalid step" in str(req_error).lower():
                    print("ERROR: Invalid duration or bar size combination")
                    # Try with a shorter duration
                    print("INFO: Retrying with 6 month duration...")
                    bars = ib_conn.reqHistoricalData(
                        contract,
                        endDateTime='',
                        durationStr='6 M',
                        barSizeSetting='1 day',
                        whatToShow='MIDPOINT',
                        useRTH=False,
                        formatDate=1,
                        keepUpToDate=False,
                        timeout=30
                    )
                else:
                    raise
            
            print(f"DEBUG: Received {len(bars) if bars else 0} bars for {symbol}")
            
            if not bars:
                print(f"DEBUG: No bars received for {symbol}")
                return None
            
            print(f"DEBUG: Converting {len(bars)} bars to DataFrame for {symbol}...")
            # Convert to standard DataFrame format
            df = pd.DataFrame([{
                'date': bar.date if hasattr(bar.date, 'strftime') else datetime.strptime(str(bar.date).split()[0], '%Y-%m-%d').date(),
                'open': float(bar.open),
                'high': float(bar.high),
                'low': float(bar.low),
                'close': float(bar.close),
                'volume': float(bar.volume) if bar.volume > 0 else 0
            } for bar in bars])
            
            # Handle potential zero volume for MIDPOINT data
            if what_to_show == 'MIDPOINT' and (df['volume'] == 0).all():
                print("INFO: MIDPOINT data has no volume, using synthetic volume")
                df['volume'] = 1000000  # Use synthetic volume for calculations
            
            df['date'] = pd.to_datetime(df['date'])
            df.set_index('date', inplace=True)
            
            print(f"DEBUG: Successfully created DataFrame for {symbol} with {len(df)} rows")
            return df
            
        except Exception as e:
            print(f"DEBUG: Exception in get_historical_data for {symbol}: {e}")
            import traceback
            print(f"DEBUG: IBKR data provider traceback: {traceback.format_exc()}")
            
            # Don't leave connection in bad state
            if self.ib:
                try:
                    self.ib.disconnect()
                    self.ib = None
                except:
                    pass
            
            return None
    
    def get_connection_status(self) -> Dict:
        """Get IBKR connection status"""
        try:
            ib_conn = self._get_connection()
            
            market_status = "OPEN" if self.is_market_open() else "CLOSED"
            now = datetime.now(self.eastern)
            
            return {
                'connected': ib_conn is not None,
                'provider': self.provider_name,
                'host': self.host,
                'port': self.port,
                'client_id': ib_conn.client.clientId if ib_conn and ib_conn.client else None,
                'server_version': ib_conn.client.serverVersion() if ib_conn and ib_conn.client else None,
                'connection_time': self._last_connection_time,
                'market_status': market_status,
                'current_time_et': now.strftime('%Y-%m-%d %H:%M:%S %Z')
            }
        except Exception as e:
            return {
                'connected': False,
                'provider': self.provider_name,
                'error': str(e),
                'market_status': "CLOSED" if not self.is_market_open() else "OPEN"
            }
    
    def is_connected(self) -> bool:
        """Check if connected to IBKR"""
        return self.ib is not None and self.ib.isConnected()
    
    @property
    def provider_name(self) -> str:
        """Provider name"""
        return "Interactive Brokers (TWS)"
    
    def disconnect(self):
        """Disconnect from IBKR"""
        if self.ib:
            try:
                self.ib.disconnect()
            except:
                pass
            finally:
                self.ib = None