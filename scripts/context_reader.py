"""Run the frozen source controller with global options in either CLI position.

This convenience adapter was added after observing argument-order errors in the
November 6 study. Evaluated episodes continue using their frozen reader.py copy;
this adapter changes neither source selection nor the experimental intervention.
"""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from experiments.dependency_memory.context_controller.controller import main

GLOBAL_OPTIONS = {'--root', '--mode', '--max-bytes', '--overhead'}
VALUE_OPTIONS = {'--question', '--query', '--offset', '--start-line'}


def normalize_args(argv):
    """Move global options, preserving option values and duplicate ordering."""
    global_args = []
    remaining = []
    i = 0
    while i < len(argv):
        token = argv[i]
        if token == '--':
            remaining.extend(argv[i:])
            break
        name, separator, _ = token.partition('=')
        target = global_args if name in GLOBAL_OPTIONS else remaining
        target.append(token)
        if name in GLOBAL_OPTIONS | VALUE_OPTIONS and not separator and i + 1 < len(argv):
            i += 1
            target.append(argv[i])
        i += 1
    return global_args + remaining


if __name__ == '__main__':
    raise SystemExit(main(normalize_args(sys.argv[1:])))
