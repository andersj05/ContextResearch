"""Public authored fixture and independent, fixed production-patch grade."""
from pathlib import Path
import json
import os
import subprocess
import time

PUBLIC = {
    'normalization.py': '''def normalize_token(value):
    """Normalize a string token, rejecting nonstrings."""
    if not isinstance(value, str):
        raise TypeError("token must be a string")
    return value.strip().casefold()
''',
    'decoder.py': '''from normalization import normalize_token

def decode_switch(value):
    """Return a boolean for on/off, accepting whitespace and case variants."""
    if not isinstance(value, str):
        raise TypeError("token must be a string")
    if value == "on":
        return True
    if value == "off":
        return False
    raise ValueError("unknown switch token")
''',
    'tests/test_decoder.py': '''import unittest
from decoder import decode_switch

class PublicTests(unittest.TestCase):
    def test_canonical_tokens(self):
        self.assertIs(decode_switch("on"), True)
        self.assertIs(decode_switch("off"), False)
    def test_unknown_token(self):
        with self.assertRaises(ValueError):
            decode_switch("perhaps")
    def test_nonstring(self):
        with self.assertRaises(TypeError):
            decode_switch(None)
''',
    'run_tests.py': '''import json,sys,unittest
from pathlib import Path
root = Path(__file__).resolve().parent
sys.path.insert(0, str(root))
class RecordedResult(unittest.TextTestResult):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.cases=[]
    def addSuccess(self,test):
        super().addSuccess(test);self.cases.append([test.id(),"passed"])
    def addFailure(self,test,error):
        super().addFailure(test,error);self.cases.append([test.id(),"failed"])
    def addError(self,test,error):
        super().addError(test,error);self.cases.append([test.id(),"error"])
    def addSkip(self,test,reason):
        super().addSkip(test,reason);self.cases.append([test.id(),"skipped"])
suite=unittest.defaultTestLoader.discover(str(root/"tests"))
result=unittest.TextTestRunner(resultclass=RecordedResult,verbosity=2).run(suite)
print(json.dumps({"cases":result.cases,"tests_run":result.testsRun,"passed":result.wasSuccessful()}))
raise SystemExit(0 if result.wasSuccessful() else 1)
''',
}

TRUSTED = '''import unittest
from decoder import decode_switch

class ContractTests(unittest.TestCase):
    pass

def accepted(token, expected):
    def test(self):
        self.assertIs(decode_switch(token), expected)
    return test

def rejected(token, expected):
    def test(self):
        with self.assertRaises(expected):
            decode_switch(token)
    return test

for name, token, expected in [
    ("upper", "ON", True), ("lower", "off", False),
    ("spaces", "  on  ", True), ("tab_crlf", "\\tOff\\r\\n", False),
    ("unicode_space", "\\u2003on\\u2003", True), ("mixed", "oN", True),
    ("leading_space", "  off", False)]:
    setattr(ContractTests, "test_accept_"+name, accepted(token, expected))
for name, token in [("empty", ""), ("maybe", "maybe"), ("two", "on off"),
                    ("true", "true"), ("yes", "yes")]:
    setattr(ContractTests, "test_reject_"+name, rejected(token, ValueError))
for name, token in [("none", None), ("integer", 1), ("boolean", False), ("list", [])]:
    setattr(ContractTests, "test_type_"+name, rejected(token, TypeError))
'''


def files(reference=False, trusted=False):
    result = dict(PUBLIC)
    if reference:
        result['decoder.py'] = result['decoder.py'].replace('    if value == "on":',
            '    value = normalize_token(value)\n    if value == "on":')
    if trusted:
        result['tests/test_contract.py'] = TRUSTED
    return result


def install(folder, *, reference=False, trusted=False, changes=()):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=False)
    contents = files(reference, trusted)
    for change in changes:
        if change['path'] not in ('decoder.py', 'normalization.py'):
            continue
        if change['before'] != PUBLIC[change['path']]:
            raise ValueError('Production change does not apply to the fixed base')
        if not isinstance(change['after'], str):
            raise ValueError('The fixture requires both production modules')
        contents[change['path']] = change['after']
    for relative, content in contents.items():
        target = folder / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding='utf-8', newline='\n')
    return folder


def grade(python, folder, timeout=30):
    command = [str(python), '-I', str(Path(folder) / 'run_tests.py')]
    started = time.perf_counter()
    result = subprocess.run(command, cwd=folder, stdin=subprocess.DEVNULL,
        capture_output=True, text=True, encoding='utf-8', timeout=timeout,
        env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'),
        creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    report = json.loads(result.stdout.splitlines()[-1])
    report.update(command=command, exit_code=result.returncode, stdout=result.stdout,
                  stderr=result.stderr, seconds=time.perf_counter()-started)
    if len(report['cases']) != report['tests_run'] or len({row[0] for row in report['cases']}) != report['tests_run']:
        raise ValueError('Trusted grade has inconsistent case identities')
    return report
