#!/usr/bin/env python3
"""
Master Algorithm Web Server
Simple Flask server to provide web interface for Master Algorithm
"""

from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import json
from datetime import datetime
import traceback

from master_algorithm import MasterAlgorithm
import atexit
import signal
import sys

app = Flask(__name__)
CORS(app)

# Initialize Master Algorithm lazily - don't create during server startup
master = None

def cleanup_ibkr():
    """Clean up IBKR connections on shutdown"""
    global master
    if master and hasattr(master, 'factory'):
        try:
            print("[SERVER] Cleaning up IBKR connections...")
            if hasattr(master.factory, '_ibkr_provider') and master.factory._ibkr_provider:
                master.factory._ibkr_provider.disconnect()
        except Exception as e:
            print(f"[SERVER] Error during cleanup: {e}")

def get_master():
    global master
    if master is None:
        print("[SERVER] Creating MasterAlgorithm instance...")
        from master_algorithm import MasterAlgorithm
        master = MasterAlgorithm()
        print("[SERVER] MasterAlgorithm created successfully")
    return master

# Register cleanup handlers
atexit.register(cleanup_ibkr)
signal.signal(signal.SIGINT, lambda s, f: (cleanup_ibkr(), sys.exit(0)))
signal.signal(signal.SIGTERM, lambda s, f: (cleanup_ibkr(), sys.exit(0)))

@app.route('/')
def index():
    """Main page with Master Algorithm interface"""
    return render_template('master_interface_premium.html')

@app.route('/api/master-analyze', methods=['POST'])
def master_analyze():
    """API endpoint for Master Algorithm analysis"""
    try:
        print("[API] master-analyze called")
        data = request.get_json()
        symbols = data.get('symbols', [])
        
        if not symbols:
            return jsonify({'error': 'No symbols provided'}), 400
        
        print("[API] Getting master instance...")
        master_instance = get_master()
        print("[API] Master instance obtained, starting analysis...")
        
        if len(symbols) == 1:
            # Single symbol analysis
            result = master_instance.analyze_symbol(symbols[0])
            return jsonify({
                'type': 'single',
                'result': result
            })
        else:
            # Portfolio analysis
            result = master_instance.analyze_multiple_symbols(symbols)
            return jsonify({
                'type': 'portfolio',
                'result': result
            })
    
    except RuntimeError as e:
        # IBKR connection issues
        print(f"IBKR Connection Error: {e}")
        return jsonify({
            'error': 'IBKR connection failed',
            'message': str(e),
            'solution': 'Please ensure TWS or IB Gateway is running and accepting API connections on port 7496 or 7497'
        }), 503
    except Exception as e:
        print(f"Error in master_analyze: {e}")
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/engine-status')
def engine_status():
    """Get status of all engines"""
    try:
        master_instance = get_master()
        factory = master_instance.factory
        status = {}
        
        for engine_name in master_instance.engines:
            try:
                engine = factory.create_engine(engine_name, 'ibkr')
                status[engine_name] = {
                    'available': True,
                    'description': master_instance.engine_profiles[engine_name]['strength'],
                    'reliability': master_instance.engine_profiles[engine_name]['reliability']
                }
            except Exception as e:
                status[engine_name] = {
                    'available': False,
                    'error': str(e)
                }
        
        return jsonify(status)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting Master Algorithm Web Server...")
    print("Access at: http://localhost:8090")
    # Debug mode causes issues on Windows - turn it off
    app.run(host='127.0.0.1', port=8090, debug=False, threaded=False)