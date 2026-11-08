"""Run the read-only shared-state source view from a repository checkout."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from experiments.dependency_memory.shared_state.inspect import main

if __name__ == '__main__':
    raise SystemExit(main())
