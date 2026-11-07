"""Run the five local Python navigation tools; no model or network calls."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.dependency_memory.code_navigation.nav import main

if __name__ == '__main__':
    raise SystemExit(main())
