import http.server
import socketserver
import json
import os
import time
import random

# Dashboard Server
# Serves the HTML frontend and provides a JSON API for system status.

PORT = 8000
LOG_FILE = "../runtime.log" # Relative to this script location (analysis/)

class DashboardHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.path = 'templates/index.html'
            return http.server.SimpleHTTPRequestHandler.do_GET(self)
        
        if self.path == '/api/stats':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            stats = {
                "system": "ONLINE",
                "uptime": time.time(),
                "active_policies": 1, # Mock for now
                "active_processes": random.randint(50, 120),
                "violations": random.randint(0, 5)
            }
            self.wfile.write(json.dumps(stats).encode())
            return

        if self.path == '/api/logs':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            logs = []
            try:
                if os.path.exists(LOG_FILE):
                    with open(LOG_FILE, 'r') as f:
                        # Read last 20 lines
                        lines = f.readlines()
                        logs = [l.strip() for l in lines[-20:]]
                else:
                     logs = ["Waiting for runtime logs..."]
            except Exception as e:
                logs = [f"Error reading logs: {str(e)}"]
            
            self.wfile.write(json.dumps(logs).encode())
            return

        return http.server.SimpleHTTPRequestHandler.do_GET(self)

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print(f"Starting Dashboard at http://localhost:{PORT}")
    try:
        with socketserver.TCPServer(("", PORT), DashboardHandler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Dashboard.")
