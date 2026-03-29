#!/usr/bin/env python3
"""
Master generator — runs all export pipelines:
  1. SVG diagrams
  2. Markdown documentation
"""

import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent


def run(script: str):
    print(f"\n{'='*60}")
    print(f"Running {script}...")
    print('='*60)
    result = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / script)],
        cwd=str(SCRIPTS_DIR),
    )
    if result.returncode != 0:
        print(f"ERROR: {script} failed with code {result.returncode}")
        sys.exit(result.returncode)


def main():
    run("generate_diagrams.py")
    run("generate_docs.py")
    print(f"\n{'='*60}")
    print("All artifacts generated successfully.")
    print('='*60)


if __name__ == "__main__":
    main()
