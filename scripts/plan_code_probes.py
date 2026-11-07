"""Rank diagnostic probes using the supplied hypothesis and loss model."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.dependency_memory.decision_tools.probes import main

if __name__ == '__main__':
    raise SystemExit(main())
