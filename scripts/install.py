"""V25 installer entry point."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "v25"))
import factory

if __name__ == "__main__":
    sys.argv = [sys.argv[0], "install", *[arg for arg in sys.argv[1:] if arg != "--global"]]
    sys.exit(factory.main())
