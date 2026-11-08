"""Save exclusive, reproducible offline qualification receipts; no model calls."""
import argparse
from datetime import datetime, timezone
import hashlib
from importlib import metadata
import io
import json
from pathlib import Path
import platform
import sys
import time
import unittest

from . import test_adapter, test_transport

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = Path(__file__).resolve().parent


def flattened(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from flattened(item)
        else:
            yield item


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    args = parser.parse_args(argv)
    output = Path(args.output)
    if output.exists():
        raise FileExistsError('Verification outputs are exclusive; choose a new path')
    paths = sorted(PACKAGE.glob('*.py')) + [PACKAGE / 'requirements.txt', PACKAGE / 'QUALIFICATION.md',
        ROOT / 'experiments/dependency_memory/decision_tools/bundle.py',
        ROOT / 'experiments/dependency_memory/context_controller_v2/controller.py',
        ROOT / 'experiments/dependency_memory/code_navigation/nav.py',
        ROOT / 'experiments/dependency_memory/shared_state/inspect.py']
    bindings = {p.relative_to(ROOT).as_posix(): sha(p) for p in paths}
    suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromModule(module)
        for module in (test_adapter, test_transport))
    ids = [case.id() for case in flattened(suite)]
    if len(ids) != len(set(ids)):
        raise AssertionError('Duplicate qualification test identities')
    stream = io.StringIO()
    started = time.perf_counter()
    result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
    elapsed = time.perf_counter() - started
    changed = [str(p) for p in paths if sha(p) != bindings[p.relative_to(ROOT).as_posix()]]
    versions = {d.metadata['Name']: d.version for d in metadata.distributions()}
    sdk_files = {}
    if test_transport.SDK_AVAILABLE:
        import mcp
        mcp_root = Path(mcp.__file__).parent
        sdk_files = {relative: sha(mcp_root / relative) for relative in (
            'server/fastmcp/server.py', 'client/stdio/__init__.py', 'types.py')}
    record = {
        'schema': 'navigation-mcp-qualification-v1',
        'created_utc': datetime.now(timezone.utc).isoformat(), 'model_calls': 0,
        'python': sys.version, 'executable': sys.executable, 'platform': platform.platform(),
        'packages': dict(sorted(versions.items())), 'sdk_source_sha256': sdk_files,
        'input_sha256': bindings, 'changed_inputs_during_verification': changed,
        'test_ids': ids, 'tests_run': result.testsRun,
        'failures': [{'id': case.id(), 'traceback': trace} for case, trace in result.failures],
        'errors': [{'id': case.id(), 'traceback': trace} for case, trace in result.errors],
        'skips': [{'id': case.id(), 'reason': reason} for case, reason in result.skipped],
        'console': stream.getvalue(), 'seconds': elapsed,
        'transport_observations': test_transport.PROBE_RECORDS,
        'tests_successful': result.wasSuccessful(),
        'transport_qualified': result.wasSuccessful() and not result.skipped
            and versions.get('mcp') == '1.26.0' and not changed,
        'scope': 'Authored offline fixture and SDK stdio transport; no native-agent efficacy or total token cost.',
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x', encoding='utf-8', newline='\n') as destination:
        json.dump(record, destination, indent=2, ensure_ascii=False)
        destination.write('\n')
    print(json.dumps({key: record[key] for key in (
        'tests_run', 'tests_successful', 'transport_qualified', 'seconds',
        'changed_inputs_during_verification')}))
    return 0 if record['transport_qualified'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
