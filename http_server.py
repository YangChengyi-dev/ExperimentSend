import http.server
import socketserver
import os
import sys

# Configuration
PORT = 8000
DIRECTORY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "DistributedFiles")

# Ensure directory exists
if not os.path.exists(DIRECTORY):
    print(f"Error: Directory {DIRECTORY} not found.")
    sys.exit(1)

class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIRECTORY, **kwargs)

    # Override to disable logging to stderr for performance during benchmarks
    def log_message(self, format, *args):
        pass

def run_server():
    # Allow address reuse to avoid "Address already in use" errors on restart
    socketserver.TCPServer.allow_reuse_address = True
    
    # Use ThreadingTCPServer for better concurrency handling
    with socketserver.ThreadingTCPServer(("", PORT), QuietHandler) as httpd:
        print(f"HTTP Server running at http://localhost:{PORT}")
        print(f"Serving files from: {DIRECTORY}")
        print("Press Ctrl+C to stop.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nServer stopping...")

if __name__ == "__main__":
    run_server()
