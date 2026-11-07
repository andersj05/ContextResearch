"""CLI for identical tests against original and repaired production source."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.dependency_memory.repair_witness.raw_witness import main

if __name__ == '__main__':
    raise SystemExit(main())
