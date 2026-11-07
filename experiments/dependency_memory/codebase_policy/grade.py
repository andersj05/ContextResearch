"""Fresh-process execution of authored repositories and both candidate repairs."""
import importlib
import json
from pathlib import Path
import sys


def main():
    root, family = Path(sys.argv[1]).resolve(strict=True), sys.argv[2]
    sys.path.insert(0, str(root))
    app = importlib.import_module('app')
    source = (root / 'solution.py').read_text(encoding='utf-8')
    assert source.count('return None') == 1
    inputs = [(0,), (1,)] if family == 'parity' else [()]
    expected = [app.required_value(*args) for args in inputs]
    def execute(text):
        scope = {}
        exec(compile(text, str(root / 'solution.py'), 'exec'), scope)
        return [scope['repaired_value'](*args) for args in inputs]
    initial = execute(source)
    candidates = {}
    for label in (0, 1):
        expression = f'bit ^ {label}' if family == 'parity' else str(
            10 + 10 * label if family == 'route' else label)
        replacement = 'return ' + expression
        actual = execute(source.replace('return None', replacement))
        candidates[str(label)] = {'replacement': replacement, 'outputs': actual,
                                   'passed': actual == expected}
    assert initial != expected
    assert sum(c['passed'] for c in candidates.values()) == 1
    print(json.dumps({'inputs': inputs, 'expected_outputs': expected,
                      'unpatched_outputs': initial, 'unpatched_passed': False,
                      'candidates': candidates}, sort_keys=True))


if __name__ == '__main__':
    main()
