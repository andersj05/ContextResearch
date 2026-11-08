"""Fixed optional-tool instructions, shared by all three helper policies."""
from pathlib import Path

ARMS = ('native', 'reader', 'cost', 'bundle')


def prompt(task, python, arm):
    if arm not in ARMS:
        raise ValueError('Unknown arm')
    python = Path(python).as_posix()
    common = (
        'Fix the issue below in this repository. Locate the code, implement the repair, '
        'add appropriate regression tests and run tests. You may edit multiple functions '
        'or files. Preserve unrelated behavior. Use only this workspace and installed '
        'tools; no web or other repositories. Do not commit. Finish with a short change '
        'and test summary.\n\n'
        f"Python/test runtime: {python}. Run tests with & '{python}' .context-tool/test.py "
        '[pytest arguments]. The guarded wrapper sets source imports, pinned project '
        'test configuration and dependencies. Network access is disabled. Do not modify '
        '.context-tool.\n\n'
    )
    helper = (
        'An optional source reader is available at .context-tool/reader.py. Use it when '
        'useful; ordinary file reads and search remain available. No helper call is '
        'required.\n'
        f"Examples: & '{python}' .context-tool/reader.py map --query 'function name'\n"
        f"& '{python}' .context-tool/reader.py read 'exact symbol ID from map' "
        "--question 'behavior being investigated'\n"
        'Multiple symbols may be requested together. Output includes exact source ranges, '
        'hashes, view labels and unresolved references. Full detail is available with '
        '--detail full. Use --support none for no supporting source. Follow next_start_line '
        'with --start-line N, or change --max-bytes. Returned-range state is recorded and '
        'invalidated after source changes; ordinary reads are untracked. Inspect gaps and '
        'fallback labels before assuming completeness. The configured selection policy '
        'is fixed; --mode overrides are unavailable.\n\n'
    )
    return common + (helper if arm != 'native' else '') + 'Issue:\n' + task['prompt'] + '\n'
