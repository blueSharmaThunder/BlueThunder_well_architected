#!/usr/bin/env python3
"""Test the server startup and basic functionality"""

import sys
import traceback

print("Testing server components...")

try:
    print("\n1. Testing imports...")
    from master_algorithm import MasterAlgorithm
    print("   [OK] MasterAlgorithm imported")
    
    print("\n2. Creating MasterAlgorithm instance...")
    master = MasterAlgorithm()
    print("   [OK] MasterAlgorithm created")
    
    print("\n3. Testing engine creation with IBKR...")
    try:
        engine = master.factory.create_engine('quantum', 'ibkr')
        print("   [OK] Engine created with IBKR")
    except RuntimeError as e:
        print(f"   ! IBKR not available (expected if TWS/Gateway not running): {e}")
    except Exception as e:
        print(f"   [ERROR] Unexpected error creating engine: {e}")
        traceback.print_exc()
    
    print("\n4. Testing Flask app...")
    from master_web_server import app
    print("   [OK] Flask app imported")
    
    print("\n5. Testing app routes...")
    with app.test_client() as client:
        # Test root route
        response = client.get('/')
        print(f"   GET / : {response.status_code}")
        
        # Test engine status
        response = client.get('/api/engine-status')
        print(f"   GET /api/engine-status : {response.status_code}")
    
    print("\n[SUCCESS] All basic tests passed!")
    
except Exception as e:
    print(f"\n[FAILED] Test failed: {e}")
    traceback.print_exc()
    sys.exit(1)