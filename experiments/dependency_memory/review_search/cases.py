"""Review-grounded examples and independent behavioral checks, fixed before editors."""
from concurrent.futures import ThreadPoolExecutor
from .capture import WORK, archive, read

PERM = '''from itertools import permutations
from more_itertools import distinct_permutations
'''
PRIME = '''from more_itertools.recipes import _strong_probable_prime as strong
from more_itertools import is_prime
'''
DATE = '''from datetime import datetime, timezone
from marshmallow import fields, ValidationError
'''
LOCK = '''from unittest.mock import patch
import packaging.markers as markers
'''

CASES = {
    'permutations': (1588017421, 'more_itertools', PERM+'''values = [1, 'a']
assert set(distinct_permutations(iter(values))) == set(permutations(values))
''', PERM+'''for values in ([None, 2, 'U'], [1, 'a', 1], ['z', 0, 'z', 2], [2, 2, 1], [], [0]):
    for r in range(len(values)+2):
        for source in (values, iter(values)):
            actual = list(distinct_permutations(source, r))
            expected = set(permutations(values, r))
            assert set(actual) == expected and len(actual) == len(expected), (values, r)
'''),
    'prime': (1868376026, 'more_itertools', PRIME+'''try:
    strong(31, 31)
except AssertionError:
    rejected = True
else:
    rejected = False
assert rejected, 'a base equal to n must be rejected'
''', PRIME+'''for n in (3, 7, 17, 27, 41):
    for base in (-3, 0, 1, n, n+1, 2*n):
        try:
            strong(n, base)
        except AssertionError:
            continue
        assert False, (n, base)
for n in (5, 7, 17, 31):
    for base in range(2,n):
        assert strong(n, base) is True
for n in range(2, 90):
    assert is_prime(n) == all(n % divisor for divisor in range(2, int(n**.5)+1))
'''),
    'timestamp': (1584707538, 'marshmallow', DATE+'''try:
    fields.DateTime(format='timestamp').deserialize(False)
except ValidationError:
    rejected = True
else:
    rejected = False
assert rejected, 'boolean False must not be decoded as the Unix epoch'
''', DATE+'''for fmt, scale in [('timestamp',1), ('timestamp_ms',1000)]:
    field = fields.DateTime(format=fmt)
    for value in (False, True):
        try:
            field.deserialize(value)
        except ValidationError:
            continue
        assert False, (fmt, value)
    for value in (0, 1, 17, 12.5):
        assert field.deserialize(value) == datetime.fromtimestamp(value / scale, timezone.utc).replace(tzinfo=None)
'''),
    'lock-markers': (2042576628, 'packaging', LOCK+'''with patch.object(markers, '_evaluate_markers', return_value=True) as observe:
    markers.Marker('"red" in extras').evaluate(context='lock_file')
environment = observe.call_args.args[1]
assert isinstance(environment['extras'], frozenset)
''', LOCK+'''for text in ('"red" in extras', '"blue" in dependency_groups'):
    marker = markers.Marker(text)
    with patch.object(markers, '_evaluate_markers', return_value=True) as observe:
        marker.evaluate(context='lock_file')
    values = observe.call_args.args[1]
    assert all(isinstance(values[k], frozenset) and len(values[k]) == 0 for k in ('extras','dependency_groups'))
    assert marker.evaluate(context='lock_file') is False
assert markers.Marker('"red" in extras').evaluate(environment={'extras':{'red'}}, context='lock_file') is True
assert markers.Marker('extra == ""').evaluate(context='metadata') is True
'''),
}


def rows():
    screening = {r['comment']: r for r in read(WORK/'screen.json')}
    result = {name: dict(screening[c], package=p, public=sample, hidden=holdout)
              for name,(c,p,sample,holdout) in CASES.items()}
    # Preserve the wider failing control and independently measure the historical scope.
    result['permutations']['reference'] = PERM+'''for values in ([None, 2, 'U'], ['a', 1, 2, 3], ['+', '+', 0, 1], [2, 2, 1]):
    assert set(distinct_permutations(iter(values))) == set(permutations(values))
'''
    return result


if __name__ == '__main__':
    jobs = [(r['repo'],r[k]) for r in rows().values() for k in ('before','after')]
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda args: archive(*args), jobs))
