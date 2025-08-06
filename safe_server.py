#!/usr/bin/env python3
"""
Safe server wrapper with better error handling for IBKR connections
"""

import sys
import time
import subprocess
import signal
import os

def run_server():
    """Run the server with automatic restart on crash"""
    max_retries = 3
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            print(f"\n[WRAPPER] Starting server (attempt {retry_count + 1}/{max_retries})...")
            
            # Run the server
            process = subprocess.Popen(
                [sys.executable, "master_web_server.py"],
                cwd=os.path.dirname(os.path.abspath(__file__))
            )
            
            # Wait for the process
            process.wait()
            
            # If we get here, the server exited
            exit_code = process.returncode
            
            if exit_code == 0:
                print("[WRAPPER] Server shut down cleanly")
                break
            else:
                print(f"[WRAPPER] Server crashed with exit code {exit_code}")
                retry_count += 1
                
                if retry_count < max_retries:
                    print(f"[WRAPPER] Waiting 5 seconds before retry...")
                    time.sleep(5)
                else:
                    print("[WRAPPER] Max retries exceeded. Server keeps crashing.")
                    sys.exit(1)
                    
        except KeyboardInterrupt:
            print("\n[WRAPPER] Shutting down server...")
            if process:
                process.terminate()
            sys.exit(0)
        except Exception as e:
            print(f"[WRAPPER] Error: {e}")
            retry_count += 1
            time.sleep(5)

if __name__ == "__main__":
    run_server()