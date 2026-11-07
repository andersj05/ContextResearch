"""Run the development source-bundle tool from a repository checkout."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.dependency_memory.decision_tools.bundle import main

if __name__ == '__main__':
    raise SystemExit(main())
