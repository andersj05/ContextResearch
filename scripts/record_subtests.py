"""Run a named unittest method and keep each nested subtest's identity and outcome."""

import argparse
from contextlib import contextmanager, redirect_stdout
import json
import os
from pathlib import Path
import sys
import unittest


class SubtestResult(unittest.TestResult):
    def __init__(self):
        super().__init__()
        self.outcomes = []
        self.contexts = []

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        self.outcomes.append({"case": subtest.id(), "contexts": self.contexts.copy(),
                              "status": "passed" if err is None else err[0].__name__})

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.outcomes.append({"case": test.id(), "contexts": self.contexts.copy(), "status": "skipped", "reason": reason})


def parameter_value(value):
    """Snapshot mutable labels at entry and render application objects immediately."""
    try:
        return json.loads(json.dumps(value, allow_nan=False))
    except (TypeError, ValueError, OverflowError):
        return repr(value)


def run_named(name):
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromName(name)
    if loader.errors or suite.countTestCases() != 1:
        raise ValueError("Expected one importable unittest method: " + name)
    test = suite
    while isinstance(test, unittest.TestSuite):
        test, = test
    result = SubtestResult()
    original_subtest = test.subTest

    @contextmanager
    def with_identity(*args, **kwargs):
        result.contexts.append({"labels": [parameter_value(v) for v in args],
                                "parameters": {k: parameter_value(v) for k, v in kwargs.items()}})
        try:
            with original_subtest(*args, **kwargs):
                yield
        finally:
            result.contexts.pop()

    test.subTest = with_identity
    try:
        suite.run(result)
    finally:
        test.subTest = original_subtest
    return {"test": name, "tests_run": result.testsRun, "passed_without_failures": result.wasSuccessful(),
            "errors": [case.id() for case, _ in result.errors], "failures": [case.id() for case, _ in result.failures],
            "unexpected_successes": [case.id() for case in result.unexpectedSuccesses],
            "expected_failures": [case.id() for case, _ in result.expectedFailures], "events": result.outcomes}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True, help="Import root of the checkout")
    parser.add_argument("method", help="Dotted module.Case.test_method")
    args = parser.parse_args()
    checkout = args.root.resolve(strict=True)
    if not checkout.is_dir():
        parser.error("--root must be the checkout directory")
    sys.path.insert(0, str(checkout))
    os.chdir(checkout)
    with redirect_stdout(sys.stderr):
        report = run_named(args.method)
    print(json.dumps(report, indent=2, default=repr))
    raise SystemExit(0 if report["passed_without_failures"] else 1)
