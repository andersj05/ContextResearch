"""Convenient entry point for the separately versioned source-view controller."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.dependency_memory.context_controller_v2.controller import main

if __name__ == '__main__':
    raise SystemExit(main())
