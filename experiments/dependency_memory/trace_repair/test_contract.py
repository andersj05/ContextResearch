import difflib
import hashlib
from pathlib import Path
import tempfile
import unittest

from experiments.dependency_memory.trace_repair.navigation import snippets
from experiments.dependency_memory.trace_repair.score import exact_range, import_patch
from experiments.dependency_memory.trace_repair.worker import example


class TraceRepairContract(unittest.TestCase):
    def test_public_example_keeps_last_distinct_exits(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            pkg = root / "pkg"
            pkg.mkdir()
            code = "def inner():\n    return 3\ndef outer():\n    return inner()\n"
            path = pkg / "methods.py"
            scope = {}
            exec(compile(code,str(path),"exec"),scope)
            import sys
            from types import ModuleType
            from unittest.mock import patch
            module = ModuleType("trace_contract_fixture")
            module.outer = scope["outer"]
            check = "from trace_contract_fixture import outer\nassert outer() + outer() == 8"
            with patch.dict(sys.modules, {module.__name__:module}):
                plain = example(check,root,pkg,False)
                traced = example(check,root,pkg,True)
            self.assertEqual(plain["status"],"assertion failed")
            self.assertEqual(plain["detail"],traced["detail"])
            self.assertEqual([row[2:] for row in traced["frames"]],[["outer",4],["inner",2]])
            self.assertEqual(plain["frames"],[])

    def test_all_eight_locations_fit_utf8_budget(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            frames = []
            for i in range(8):
                name = f"file{i}.py"
                (root/name).write_text(("árvíz " * 55 + "\n") * 100, encoding="utf8")
                frames.append([name,3,"example",90])
            view = snippets(root,frames)
            self.assertLessEqual(len(view.encode()),8000)
            self.assertEqual(view.count("3: "),8)
            self.assertEqual(view.count("90: "),8)

    def test_independent_patch_import_including_hunks_and_insertions(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for old,new in [("", "a\n"),("a\n",""),("a\n","a\nb\n"),
                            ("1\n"+"x\n"*22+"2", "a\n"+"x\n"*22+"b")]:
                (root/"module.py").write_text(old, encoding="utf8",newline="\n")
                diff=list(difflib.unified_diff(old.splitlines(True),new.splitlines(True)))
                digest=hashlib.sha256(new.encode()).hexdigest()
                import_patch(root,{"module.py":{"unified_lines":diff,"utf8_sha256":digest}})
                self.assertEqual((root/"module.py").read_bytes(),new.encode())

    def test_sign_interval_boundary(self):
        self.assertEqual(exact_range(0,0),[0.,1.])
        self.assertAlmostEqual(exact_range(5,5)[0],.025**.2)
