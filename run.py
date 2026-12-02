"""Repository entry point. Python 3.10+ and the standard library."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/"skills/scientific-research-loop/scripts"))
from researchloop.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
