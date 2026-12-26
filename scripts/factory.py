"""Stable repository entry point for the factory version in VERSION."""
from pathlib import Path
import re
import runpy
import sys


def main():
    root = Path(__file__).resolve().parents[1]
    version = (root / "VERSION").read_text(encoding="utf-8").strip()
    match = re.fullmatch(r"([0-9]+)\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?", version)
    if not match:
        raise SystemExit("Invalid factory VERSION")
    runtime = root / ("v" + match.group(1)) / "factory.py"
    if not runtime.is_file():
        raise SystemExit("Factory runtime missing; inspect the checkout and README")
    sys.path.insert(0, str(runtime.parent))
    runpy.run_path(str(runtime), run_name="__main__")


if __name__ == "__main__":
    main()
