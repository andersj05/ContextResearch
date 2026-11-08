"""Capture native unittest discovery, including load_tests, with named outcomes."""
import argparse
from collections import Counter
import importlib
import json
from pathlib import Path
import sys
import unittest


class RecordedResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.records = []

    def startTest(self, test):
        super().startTest(test)
        self.current = {'name': test.id(), 'status': 'passed', 'subtests': []}

    def addError(self, test, err):
        super().addError(test, err)
        self.current.update(status='error', detail=self._exc_info_to_string(err, test))

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.current.update(status='failure', detail=self._exc_info_to_string(err, test))

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        if test.id() == self.current['name']:
            self.current.update(status='skipped', reason=reason)
        else:
            # A later skipped subtest must never erase an earlier failing one.
            self.current['subtests'].append({'name': test.id(), 'status': 'skipped', 'reason': reason})

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self.current.update(status='expected_failure', detail=self._exc_info_to_string(err, test))

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self.current.update(status='unexpected_success')

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        status = ('failure' if issubclass(err[0], test.failureException) else 'error') if err else 'passed'
        row = {'name': subtest.id(), 'status': status}
        if err:
            row['detail'] = self._exc_info_to_string(err, test)
            if self.current['status'] != 'error':
                self.current['status'] = status
        self.current['subtests'].append(row)

    def stopTest(self, test):
        self.records.append(self.current)
        super().stopTest(test)


def flatten(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flatten(item)
        else:
            yield item.id()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', required=True, type=Path)
    parser.add_argument('--module', required=True)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    sys.dont_write_bytecode = True
    sys.path[:0] = [str(root), str(root / 'src'), str(root / '.qualification' / 'metadata')]
    module = importlib.import_module(args.module)
    origin = Path(module.__file__).resolve()
    if not origin.is_relative_to(root):
        raise ValueError('Imported source escapes task checkout: ' + str(origin))
    loader = unittest.TestLoader()
    suite = loader.discover(str(root / 'tests'))
    names = list(flatten(suite))
    result = unittest.TextTestRunner(verbosity=1, resultclass=RecordedResult).run(suite)
    row = {'source_origin': str(origin), 'python': sys.version, 'executable': sys.executable,
           'collected': names, 'loader_errors': loader.errors, 'cases': result.records,
           'counts': dict(Counter(case['status'] for case in result.records)),
           'tests_run': result.testsRun, 'success': result.wasSuccessful() and bool(names) and not loader.errors}
    with args.output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(row, stream, indent=2)
        stream.write('\n')
    return 0 if row['success'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
