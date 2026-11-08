"""Independent archive-to-control and original-test preservation audit."""
import argparse
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import tarfile
from .acquire import RUN
from .audit_intake import read, sha


def archived_files(path):
    result = {}
    with tarfile.open(path, 'r:gz') as stream:
        for member in stream.getmembers():
            if member.isfile():
                name = PurePosixPath(*PurePosixPath(member.name).parts[1:]).as_posix()
                assert name not in result and not name.startswith('/') and '..' not in PurePosixPath(name).parts
                result[name] = stream.extractfile(member).read()
    return result


def insertion_preserves(before, after):
    """Original AST fields must remain; lists may only gain ordered elements.

    A structural preservation check, not proof of unchanged test semantics.
    New setup statements could change meaning, so upstream diffs are also reviewed.
    """
    if isinstance(before, ast.AST):
        return (type(before) is type(after) and all(
            insertion_preserves(value, getattr(after, field)) for field, value in ast.iter_fields(before)))
    if isinstance(before, list):
        if not isinstance(after, list):
            return False
        cursor = iter(after)
        return all(any(insertion_preserves(item, other) for other in cursor) for item in before)
    return type(before) is type(after) and before == after


def audit(task):
    archives = {}
    for condition, entry in task['archives'].items():
        path = RUN / entry['path']
        assert sha(path) == entry['sha256']
        archives[condition] = archived_files(path)
    base, ref = archives['base'], archives['reference']
    assert not set(base) - set(ref), task['identity']
    changed_tests = []
    original_test_files = 0
    for name, data in base.items():
        if not name.startswith('tests/'):
            continue
        original_test_files += 1
        if name.endswith('.py'):
            old, new = ast.parse(data), ast.parse(ref[name])
            assert insertion_preserves(old, new), (task['identity'], name)
            if ast.dump(old) != ast.dump(new):
                changed_tests.append(name)
        else:
            assert data == ref[name], (task['identity'], name)
    controls = []
    for condition in ('public', 'base', 'reference'):
        path = RUN / 'qualification' / (task['control_prefix'] + '-' + condition) / 'grade.json'
        grade = read(path)
        expected = dict(base)
        for name, data in ref.items():
            first = PurePosixPath(name).parts[0]
            if (condition != 'public' and first == 'tests') or (condition == 'reference' and first == task['source_root']):
                expected[name] = data
        for material in grade.get('materializations', []):
            name = material['path']
            data = expected[name]
            assert hashlib.sha256(data).hexdigest() == material['before_sha256']
            assert material['operation'] == 'LF-to-CRLF'
            expected[name] = data.replace(b'\n', b'\r\n')
            assert hashlib.sha256(expected[name]).hexdigest() == material['after_sha256']
        root = Path(grade['cwd'])
        for name, data in expected.items():
            assert (root / name).read_bytes() == data, (task['identity'], condition, name)
        for supplement in grade.get('supplemental_tests', []):
            assert sha(root / supplement['path']) == supplement['sha256']
        for catalog in grade.get('compiled_catalogs', []):
            po = root / catalog['path']
            assert sha(po) == catalog['po_sha256']
            assert sha(po.with_suffix('.mo')) == catalog['mo_sha256']
        if 'generated_version' in grade:
            assert grade['generated_version'] == '0+intake'
            assert (root / 'src/humanize/_version.py').read_bytes() == b'__version__ = "0+intake"\n'
        controls.append({'condition': condition, 'grade_sha256': sha(path),
                         'archived_files_byte_equal_after_declared_materialization': len(expected),
                         'supplemental_files_checked': len(grade.get('supplemental_tests', [])),
                         'compiled_catalog_pairs_checked': len(grade.get('compiled_catalogs', [])),
                         'generated_version_checked': 'generated_version' in grade})
    return {'identity': task['identity'], 'original_test_files': original_test_files,
            'original_test_ast_preserved_by_insertions': True,
            'original_nonpython_test_files_unchanged': True,
            'test_files_with_ast_additions': changed_tests, 'controls': controls}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    pool_path = RUN / 'intake/qualified-pool.json'
    records = [audit(task) for task in read(pool_path)]
    report = {'created_utc': datetime.now(timezone.utc).isoformat(), 'driver_sha256': sha(__file__),
              'pool_sha256': sha(pool_path), 'tasks': records,
              'limitation': 'Post-execution source check and structural test preservation, supplemented by manual diff review; no agent outcomes.'}
    with args.output.open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(report, stream, indent=2)
        stream.write('\n')
    print(json.dumps({'qualified_tasks': len(records), 'controls': sum(len(r['controls']) for r in records),
                      'archive_files_checked': sum(c['archived_files_byte_equal_after_declared_materialization'] for r in records for c in r['controls'])}))


if __name__ == '__main__':
    main()
