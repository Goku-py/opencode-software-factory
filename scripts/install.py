"""Convenience installer entry point."""
import runpy
import sys
from pathlib import Path

if __name__ == "__main__":
    entry = Path(__file__).resolve().with_name("factory.py")
    sys.argv = [sys.argv[0], "install", *[arg for arg in sys.argv[1:] if arg != "--global"]]
    runpy.run_path(str(entry), run_name="__main__")
