"""
Student Wish - Local Development Server
Usage:
    python startup.py
    python startup.py --port 8080
    python startup.py --no-browser
"""

import argparse
import functools
import http.server
import os
import socket
import sys
import threading
import time
import webbrowser
from pathlib import Path


def find_available_port(start_port: int = 8000, max_attempts: int = 50) -> int:
    """Find the first available TCP port starting from start_port."""
    for port in range(start_port, start_port + max_attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    raise RuntimeError(
        f"Could not find an available port in range {start_port} to {start_port + max_attempts - 1}"
    )


class StudentWishHandler(http.server.SimpleHTTPRequestHandler):
    """Custom HTTP handler with caching disabled for seamless local development."""

    def end_headers(self):
        # Disable caching so changes to HTML, CSS, and JS reflect immediately
        self.send_header("Cache-Control", "no-cache, no-store, must-revalidate")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        super().end_headers()

    def log_message(self, format, *args):
        # Clean terminal logging format
        sys.stdout.write(f"[{time.strftime('%H:%M:%S')}] {args[0]} - {args[1]}\n")
        sys.stdout.flush()


class ThreadedTCPServer(http.server.ThreadingHTTPServer):
    allow_reuse_address = True


def main():
    parser = argparse.ArgumentParser(description="Start Student Wish local web server.")
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to serve on (default: 8000, auto-finds next available if occupied)",
    )
    parser.add_argument(
        "--host",
        type=str,
        default="127.0.0.1",
        help="Host address to bind to (default: 127.0.0.1)",
    )
    parser.add_argument(
        "--no-browser",
        action="store_true",
        help="Do not automatically open the default web browser",
    )
    args = parser.parse_args()

    project_dir = Path(__file__).resolve().parent
    os.chdir(project_dir)

    server = None
    try:
        # Check if requested port is available, or find an alternative
        port = args.port
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind((args.host, port))
            except OSError:
                print(f"Port {port} is in use, finding an open port...")
                port = find_available_port(start_port=port + 1)

        handler = functools.partial(StudentWishHandler, directory=str(project_dir))

        server = ThreadedTCPServer((args.host, port), handler)
        url = f"http://{args.host}:{port}/"

        print("=" * 60)
        print("  Student Wish - Local Web Server")
        print("=" * 60)
        print(f"  Project Root: {project_dir}")
        print(f"  Local URL:    {url}")
        print("  Press Ctrl+C to stop the server.")
        print("=" * 60)

        if not args.no_browser:
            def open_browser():
                time.sleep(0.5)
                webbrowser.open(url)

            threading.Thread(target=open_browser, daemon=True).start()

        server.serve_forever()

    except KeyboardInterrupt:
        print("\nStopping server...")
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        sys.exit(1)
    finally:
        if server is not None:
            server.server_close()
        print("Server stopped.")


if __name__ == "__main__":
    main()
