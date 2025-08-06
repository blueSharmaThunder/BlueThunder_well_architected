#!/usr/bin/env python3
"""
Test standalone server functionality
"""
import requests
import json
import time

def test_standalone_server():
    """Test the standalone server API"""
    
    base_url = "http://127.0.0.1:8087"
    
    print("Testing standalone Master Web Server...")
    print(f"Server URL: {base_url}")
    print("=" * 50)
    
    # Test 1: API endpoint with single symbol
    test_data = {"symbols": ["AAPL"]}
    
    try:
        print("TEST 1: Single symbol API request")
        print(f"Sending: {test_data}")
        
        response = requests.post(f"{base_url}/api/master-analyze", 
                               json=test_data, 
                               timeout=60)
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("SUCCESS: API responding correctly")
            print(f"Response type: {result.get('type')}")
            print(f"Result available: {'result' in result}")
            print(f"Master signal: {result.get('result', {}).get('master_signal', 'N/A')}")
            print(f"Master confidence: {result.get('result', {}).get('master_confidence', 'N/A')}")
        else:
            print(f"FAILED: Status {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("CONNECTION ERROR: Server not running or not accessible")
        return False
    except requests.exceptions.Timeout:
        print("TIMEOUT: Server took too long to respond")
        return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False
    
    print("=" * 50)
    print("STANDALONE SERVER TEST PASSED!")
    print("The standalone folder is working correctly!")
    
    return True

if __name__ == "__main__":
    success = test_standalone_server()
    if not success:
        print("\nSTANDALONE SERVER TEST FAILED")
        exit(1)
    print("\nAll tests passed! Standalone server is fully functional.")