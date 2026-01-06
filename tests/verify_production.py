import json
import urllib.request
import os
import time
import sys

# Production Verification Suite
# Validates:
# 1. Policy Compilation (JSON integrity)
# 2. Filesystem Structure
# 3. Dashboard API Response (Integration Test)
# 4. Runtime Logging (End-to-End Test)

class Color:
    GREEN = '\033[92m'
    RED = '\033[91m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def pass_msg(msg):
    print(f"{Color.GREEN}[PASS] {msg}{Color.RESET}")

def fail_msg(msg):
    print(f"{Color.RED}[FAIL] {msg}{Color.RESET}")
    return False

def check_file(path):
    if os.path.exists(path):
        pass_msg(f"File exists: {path}")
        return True
    return fail_msg(f"Missing file: {path}")

def verify_json(path):
    try:
        with open(path, 'r') as f:
            data = json.load(f)
            pass_msg(f"Valid JSON: {path} ({len(data)} root items)")
            return True
    except Exception as e:
        return fail_msg(f"Invalid JSON in {path}: {e}")

def verify_dashboard_api():
    url = "http://localhost:8000/api/stats"
    try:
        with urllib.request.urlopen(url) as response:
            if response.status == 200:
                data = json.loads(response.read().decode())
                if "system" in data and data["system"] == "ONLINE":
                    pass_msg(f"Dashboard API Healthy: {url}")
                    return True
                else:
                    return fail_msg(f"Dashboard API Invalid Response: {data}")
            else:
                return fail_msg(f"Dashboard API Status: {response.status}")
    except Exception as e:
        return fail_msg(f"Dashboard Unreachable: {e} (Is the system running?)")

def verify_logs():
    log_path = "runtime.log"
    if not os.path.exists(log_path):
        return fail_msg("Runtime log not found. Has the system been started?")
    
    with open(log_path, 'r') as f:
        content = f.read()
        if "Heartbeat - System Normal" in content:
            pass_msg("Runtime Heartbeat Detected")
            return True
        if "Initializing Runtime Core" in content:
            pass_msg("Runtime Initialization Logged")
            return True
            
    return fail_msg("No relevant logs found in runtime.log")

def main():
    print(f"{Color.BOLD}Starting Production Verification...{Color.RESET}\n")
    
    checks = [
        lambda: check_file("policies/policies.json"),
        lambda: verify_json("policies/policies.json"),
        lambda: check_file("config.yaml"),
        lambda: verify_dashboard_api(),
        lambda: verify_logs()
    ]
    
    passed = 0
    for check in checks:
        if check():
            passed += 1
        else:
            print("\nVerification Failed. Please check the errors above.")
            sys.exit(1)
            
    print(f"\n{Color.BOLD}{Color.GREEN}All Tests Passed! The system is PRODUCTION READY.{Color.RESET}")

if __name__ == "__main__":
    main()
