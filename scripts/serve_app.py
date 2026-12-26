#!/usr/bin/env python3
"""Serve the Epstein Sans showcase locally (no external network calls).

Open http://127.0.0.1:8765/app/index.html
"""
import argparse
import functools
import http.server
import socketserver
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    args = ap.parse_args()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    with socketserver.TCPServer(("127.0.0.1", args.port), handler) as httpd:
        print(f"Epstein Sans showcase: http://127.0.0.1:{args.port}/app/index.html")
        httpd.serve_forever()


if __name__ == "__main__":
    main()
