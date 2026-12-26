#!/usr/bin/env python3
"""Serve the Epstein Sans showcase locally (no external network calls).

Before starting, regenerate the app's ignored font copies from the canonical
font/binaries directory and rebuild the download catalogue/ZIP. This preserves
the one-command development workflow without requiring manual file copies.

Open http://127.0.0.1:8765/app/index.html
"""
import argparse
import functools
import http.server
import shutil
import socketserver
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / "app"


def prepare_app() -> None:
    """Run the same font sync and asset build used by production."""
    node = shutil.which("node")
    if not node:
        raise SystemExit(
            "Node.js 18+ is required to prepare the local app (font sync + downloads).\n"
            "Install Node.js, or run `npm run build` inside app/ before starting a server."
        )
    for script in ("sync-fonts.mjs", "build.mjs"):
        try:
            subprocess.run([node, str(APP / "scripts" / script)], check=True, cwd=APP)
        except subprocess.CalledProcessError as error:
            raise SystemExit(f"App preparation failed while running {script}.") from error


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument(
        "--skip-build",
        action="store_true",
        help="Serve without regenerating app/fonts and download assets.",
    )
    args = ap.parse_args()
    if not args.skip_build:
        prepare_app()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    with socketserver.TCPServer(("127.0.0.1", args.port), handler) as httpd:
        print(f"Epstein Sans showcase: http://127.0.0.1:{args.port}/app/index.html")
        httpd.serve_forever()


if __name__ == "__main__":
    main()
