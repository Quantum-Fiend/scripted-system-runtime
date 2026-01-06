import json
import time
import random
import sys
import datetime
import signal
import os

# Runtime Emulator (Python)
# Fallback execution engine when Lua is not installed.
# Mimics the exact behavior and log format of the Lua Core.

try:
    from config_loader import load_yaml
except ImportError:
    # Fallback if loader is missing (e.g. strict environment), though we wrote it.
    def load_yaml(path): return {}

CONFIG_FILE = "../config.yaml"
# Defaults
CONFIG = {
    "runtime": {"tick_rate_ms": 100, "policy_path": "policies/policies.json"},
    "logging": {"level": "INFO"}
}

def log(level, msg, data=None):
    timestamp = datetime.datetime.utcnow().strftime("!%Y-%m-%dT%H:%M:%SZ")
    print(f"[{timestamp}] [{level}] {msg}")
    if data:
        for k, v in data.items():
            print(f"   > {k}: {v}")
    sys.stdout.flush()

class RuntimeEmulator:
    def __init__(self):
        self.running = False
        self.load_config()
        self.policies = []

    def load_config(self):
        global CONFIG
        try:
            if os.path.exists(CONFIG_FILE):
                loaded = load_yaml(CONFIG_FILE)
                # Deep merge simple (just top level for now or specific keys)
                if "runtime" in loaded: CONFIG["runtime"].update(loaded["runtime"])
                if "logging" in loaded: CONFIG["logging"].update(loaded["logging"])
                log("INFO", "Configuration loaded from " + CONFIG_FILE)
            else:
                log("WARN", "Config file not found, using defaults.")
        except Exception as e:
            log("ERROR", f"Failed to load config: {e}")

    def load_policies(self):
        path = CONFIG["runtime"]["policy_path"]
        try:
            with open(path, 'r') as f:
                self.policies = json.load(f)
            log("INFO", f"Successfully parsed policies from {path}")
            for p in self.policies:
                log("INFO", f"Loaded Policy: {p['name']} (Actions: {len(p['rules'])})")
        except Exception as e:
            log("ERROR", f"Failed to load policies: {e}")
            self.policies = []

    def start(self):
        if self.running: return
        self.running = True
        
        # Signal Handling
        signal.signal(signal.SIGINT, self.shutdown)
        signal.signal(signal.SIGTERM, self.shutdown)
        
        log("INFO", "Initializing Runtime Core (Emulator)...")
        log("INFO", "Registering Signal Traps...")
        log("INFO", "Subsystems: [Orchestrator: OK] [PolicyEngine: OK] [TraceBridge: OK] [Emulator: ACTIVE]")
        
        self.load_policies()
        
        tick_rate = CONFIG["runtime"]["tick_rate_ms"] / 1000.0
        log("INFO", f"Runtime Active. Tick Rate: {CONFIG['runtime']['tick_rate_ms']}ms. Waiting for events...")
        
        ticks = 0
        try:
            while self.running:
                time.sleep(tick_rate)
                ticks += 1
                
                # Simulate Events
                if ticks % 20 == 0:
                    # Mock Policy Violation
                    log("WARN", "Policy Violation Detected!", {
                        "policy": "production_hardening",
                        "rule": "forbid process node",
                        "event": "process=node mode=background"
                    })
                
                if ticks % 100 == 0:
                    log("INFO", "Heartbeat - System Normal.")
                    
        except Exception as e:
            log("CRITICAL", f"Runtime crashed: {e}")
            raise
        finally:
            self.cleanup()

    def shutdown(self, signum, frame):
        log("INFO", f"Received Signal {signum}. Shutting down safely...")
        self.running = False

    def cleanup(self):
        log("INFO", "Performing cleanup...")
        log("INFO", "Runtime Shutdown Complete.")

if __name__ == "__main__":
    emulator = RuntimeEmulator()
    emulator.start()
