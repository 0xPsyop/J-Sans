#!/usr/bin/env python3
"""Validate all Epstein Sans font binaries (FontTools + HarfBuzz + installation).

Usage: python scripts/validate_font.py
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

if __name__ == "__main__":
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", str(ROOT / "tests" / "font"), str(ROOT / "tests" / "opentype")],
        cwd=ROOT,
    )
    sys.exit(result.returncode)
