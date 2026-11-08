"""Audit retained qualification records without running a model or source selector."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import xml.etree.ElementTree as ET
from .acquire import ROOT, RUN


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8'))


def junit_key(nodeid):
    location, bracket, parameter = nodeid.partition('[')
    file, *parts = location.split('::')
    assert file.endswith('.py') and parts, nodeid
    return ('.'.join([file[:-3].replace('/', '.')] + parts[:-1]), parts[-1] + bracket + parameter)


def audit_control(directory):
    grade = read(directory / 'grade.json')
    cases_path = directory / 'cases.json'
    cases = read(cases_path)
    assert sha(cases_path) == grade['cases_sha256'], directory
    records = cases['cases']
    names = [r['name'] for r in records]
    counts = dict(Counter(r['status'] for r in records))
    assert counts == grade['counts'] == cases['counts'], directory
    assert len(names) == len(set(names)), directory
    assert Counter(names) == Counter(cases['collected']), directory
    assert not cases.get('loader_errors') and not cases.get('collection_errors'), directory
    assert grade['collected'] == len(names), directory
    assert not grade['timed_out'], directory
    assert grade['success'] == (cases['success'] and grade['exit_code'] == 0), directory
    native = directory / 'junit.xml'
    junit_sha = None
    if native.exists():
        root = ET.parse(native).getroot()
        observed = Counter()
        native_counts = Counter()
        for case in root.iter('testcase'):
            tags = {child.tag for child in case}
            status = ('error' if 'error' in tags else 'failure' if 'failure' in tags
                      else 'skipped' if 'skipped' in tags else 'passed')
            observed[(case.attrib['classname'], case.attrib['name'], status)] += 1
            native_counts[status] += 1
        expected = Counter((*junit_key(r['name']), r['status']) for r in records)
        assert expected == observed, (directory.name, list((expected-observed).items())[:3],
                                      list((observed-expected).items())[:3])
        assert dict(native_counts) == counts, directory
        junit_sha = sha(native)
    return {'directory': directory.relative_to(RUN).as_posix(), 'counts': counts,
            'collected': len(names), 'success': grade['success'],
            'grade_sha256': sha(directory / 'grade.json'), 'cases_sha256': sha(cases_path),
            'junit_sha256': junit_sha, 'capture_matches_native_junit': bool(junit_sha),
            'failures': [r['name'] for r in records if r['status'] not in ('passed', 'skipped')],
            'skips': [r['name'] for r in records if r['status'] == 'skipped']}


def audit_pool(pool):
    results = []
    for task in pool:
        prefix = task['control_prefix']
        controls = {c: read(RUN / 'qualification' / (prefix + '-' + c) / 'cases.json')
                    for c in ('public', 'base', 'reference')}
        original, augmented, repaired = (controls[c] for c in ('public', 'base', 'reference'))
        assert original['success'] and repaired['success'] and not augmented['success'], prefix
        assert set(original['collected']) <= set(augmented['collected']), prefix
        assert augmented['collected'] == repaired['collected'], prefix
        failures = [r for r in augmented['cases'] if r['status'] not in ('passed', 'skipped')]
        assert failures, prefix
        results.append({'identity': task['identity'], 'original_cases': len(original['collected']),
                        'augmented_cases': len(augmented['collected']),
                        'original_ids_preserved': True, 'same_augmented_reference_ids': True,
                        'target_failure_names': [r['name'] for r in failures]})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--pool', type=Path)
    args = parser.parse_args()
    freeze = read(RUN / 'intake-freeze.json')
    for relative, digest in freeze['bindings_sha256'].items():
        assert sha(ROOT / relative) == digest, relative
    controls = [audit_control(p.parent) for p in sorted((RUN / 'qualification').glob('*/grade.json'))]
    report = {'created_utc': datetime.now(timezone.utc).isoformat(), 'driver_sha256': sha(__file__),
              'freeze_sha256': sha(RUN / 'intake-freeze.json'),
              'frozen_bindings_unchanged': len(freeze['bindings_sha256']),
              'control_count': len(controls), 'cases_including_repeated_controls': sum(c['collected'] for c in controls),
              'controls': controls, 'qualified_pool': audit_pool(read(args.pool)) if args.pool else None,
              'note': 'Audits saved local controls, not agent outcomes or independent trials.'}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(report, stream, indent=2)
        stream.write('\n')
    print(json.dumps({k: report[k] for k in ('control_count', 'cases_including_repeated_controls', 'frozen_bindings_unchanged')}))


if __name__ == '__main__':
    main()
