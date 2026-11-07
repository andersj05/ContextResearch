"""Pre-admission Git path normalization; the original frozen runner stays intact."""
import argparse
import hashlib
import json
from pathlib import Path
from . import exposure as original

AMENDMENT = original.RUN / 'GIT_PATH_AMENDMENT.md'
MANIFEST = original.RUN / 'git_path_correction.json'


def prepare():
    if list((original.RUN / 'episodes').glob('*/admission.json')):
        raise ValueError('This correction must be frozen before any model admission')
    control = original.RUN / 'sandbox/bundle-git-normalized-control.json'
    observed = original.read(control)
    if observed['exit_code'] != 0 or observed['timed_out']:
        raise ValueError('Require passing exact-path native control')
    files = [Path(__file__).resolve(), AMENDMENT, control, original.RUN / 'manifest.json']
    original.write(MANIFEST, {'frozen_utc': original.now(), 'admitted_at_correction': 0,
        'change': 'Normalize only the exact-workspace safe.directory value to forward slashes.',
        'bindings': {p.relative_to(original.ROOT).as_posix(): original.digest(p) for p in files}})


def collect():
    correction = original.read(MANIFEST)
    for relative, expected in correction['bindings'].items():
        if original.digest(original.ROOT / relative) != expected:
            raise ValueError('Correction binding changed: ' + relative)
    environment, overrides = original.environment, original.overrides
    install_fixture, install_tools, sandbox = original.install_fixture, original.install_tools, original.sandbox

    def normalized_environment(folder):
        result = environment(folder)
        result['GIT_CONFIG_VALUE_0'] = Path(folder).resolve().as_posix()
        return result

    def normalized_overrides(folder):
        result = overrides(folder)
        for i, value in enumerate(result):
            if value.startswith('shell_environment_policy.set.GIT_CONFIG_VALUE_0='):
                result[i] = 'shell_environment_policy.set.GIT_CONFIG_VALUE_0=' + json.dumps(Path(folder).resolve().as_posix())
        return result

    def pristine_fixture(folder, identity, reference=False):
        folder = Path(folder)
        if not folder.exists():
            return install_fixture(folder, identity, reference)
        expected_folder = original.ACTORS / 'episodes/bundle'
        if folder.resolve() != expected_folder.resolve() or identity != 'bundle' or reference:
            raise ValueError('Only the original unadmitted local-control workspace may be reused')
        if (original.RUN / 'episodes/bundle/admission.json').exists():
            raise ValueError('Never recreate an admitted identity')
        if original.snapshot(folder) != original.fixture(identity):
            raise ValueError('Local-control workspace source is not pristine')
        return folder

    def unchanged_tools(folder):
        if not (Path(folder) / '.context-tool/config.json').exists():
            return install_tools(folder)
        sources = {'reader.py': original.PACKAGE / 'bundle.py', 'planner.py': original.PACKAGE / 'probes.py',
            'source_views.py': original.ROOT / 'experiments/dependency_memory/context_controller_v2/controller.py',
            'nav.py': original.ROOT / 'experiments/dependency_memory/code_navigation/nav.py'}
        expected = {name: original.digest(path) for name, path in sources.items()}
        expected['test.py'] = hashlib.sha256(original.TEST_WRAPPER.encode()).hexdigest()
        expected['config.json'] = hashlib.sha256((json.dumps({'mode':'bundle','telemetry':True},indent=2)+'\n').encode()).hexdigest()
        actual = original.tool_bindings(folder)
        if actual != expected:
            raise ValueError('Existing local-control helper differs from the frozen installation')
        return actual

    original.environment, original.overrides = normalized_environment, normalized_overrides
    original.install_fixture, original.install_tools = pristine_fixture, unchanged_tools
    original.sandbox = lambda folder, identity: sandbox(folder, identity + '-normalized-git')
    try:
        original.collect()
    finally:
        original.environment, original.overrides = environment, overrides
        original.install_fixture, original.install_tools, original.sandbox = install_fixture, install_tools, sandbox


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'collect'))
    globals()[parser.parse_args().action]()
