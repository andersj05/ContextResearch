"""Retain pytest collection and phase outcomes without replacing project tests."""
import argparse
from collections import Counter
import importlib
import json
from pathlib import Path
import sys


class Capture:
    def __init__(self):
        self.collected = []
        self.cases = {}
        self.collection_errors = []

    def pytest_collection_finish(self, session):
        self.collected = [item.nodeid for item in session.items]
        self.cases = {name: {'name': name, 'status': 'unknown', 'phases': []} for name in self.collected}

    def pytest_collectreport(self, report):
        if report.failed:
            self.collection_errors.append({'name': report.nodeid, 'detail': str(report.longrepr)})

    def pytest_runtest_logreport(self, report):
        row = self.cases[report.nodeid]
        phase = {'when': report.when, 'outcome': report.outcome}
        if report.failed or report.skipped:
            phase['detail'] = str(report.longrepr)
        row['phases'].append(phase)
        if report.failed:
            if report.when != 'call':
                row['status'] = 'error'
            elif row['status'] != 'error':
                row['status'] = 'failure'
        elif report.skipped and row['status'] not in ('failure', 'error'):
            row['status'] = 'skipped'
        elif report.passed and report.when == 'call' and row['status'] not in ('failure', 'error'):
            row['status'] = 'passed'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--module', required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('arguments', nargs=argparse.REMAINDER)
    args = parser.parse_args()
    root = args.root.resolve()
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(root), str(root / 'src')]
    origin = Path(importlib.import_module(args.module).__file__).resolve()
    if not origin.is_relative_to(root):
        raise ValueError('Source import escapes task checkout')
    import pytest
    capture = Capture()
    arguments = args.arguments[1:] if args.arguments[:1] == ['--'] else args.arguments
    code = pytest.main(arguments, plugins=[capture])
    cases = [capture.cases[name] for name in capture.collected]
    counts = dict(Counter(case['status'] for case in cases))
    row = {'source_origin': str(origin), 'python': sys.version, 'executable': sys.executable,
           'pytest_version': pytest.__version__, 'collected': capture.collected, 'cases': cases,
           'counts': counts, 'collection_errors': capture.collection_errors, 'exit_code': int(code),
           'success': int(code) == 0 and bool(cases) and not capture.collection_errors
               and not any(counts.get(k, 0) for k in ('failure', 'error', 'unknown'))}
    with args.output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(row, stream, indent=2)
        stream.write('\n')
    return int(code)


if __name__ == '__main__':
    raise SystemExit(main())
