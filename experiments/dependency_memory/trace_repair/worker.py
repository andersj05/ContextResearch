"""Execute one public example or test selection in an isolated Python process."""
import ast
import collections
import importlib
import json
import os
from pathlib import Path
import sys
import traceback


def guard(root, scratch):
    def norm(path):
        return os.path.normcase(os.path.abspath(os.fsdecode(path)))

    readable = [norm(p) for p in (root, scratch, sys.prefix, sys.base_prefix)]
    if os.name == "nt":
        readable.append(norm(Path(os.environ["SystemRoot"]) / "Fonts"))
    scratch_path = norm(scratch)
    def check(value, writing):
        if not isinstance(value, (str, bytes)):
            return
        path = norm(value)
        if path == norm(os.devnull):
            return
        for allowed in ([scratch_path] if writing else readable):
            if path == allowed or path.startswith(allowed + os.sep):
                return
        raise PermissionError("operation outside the checkout and runtime")

    def audit(event, args):
        if event.startswith(("socket.", "subprocess.")) or event in (
            "os.system", "os.startfile", "os.spawn", "os.exec", "os.link", "os.symlink"
        ):
            raise PermissionError("outside the in-memory study interface")
        if event == "open":
            check(args[0], bool(args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC)))
        elif event in ("os.listdir", "os.scandir", "os.chdir") and args:
            check(args[0], False)
        elif event in ("os.remove", "os.rmdir", "os.mkdir", "os.chmod", "os.utime"):
            check(args[0], True)
        elif event == "os.rename":
            check(args[0], True)
            check(args[1], True)
    sys.addaudithook(audit)


def example(check, root, package_dir, tracing):
    class Assertions(ast.NodeTransformer):
        def visit_Assert(self, node):
            marker = ast.copy_location(ast.parse("_trace_assertions.append(1)").body[0], node)
            return [marker, node]

    root_prefix = str(root) + os.sep
    package_prefix = os.path.normcase(str(package_dir) + os.sep)
    files = {}
    exits = collections.OrderedDict()
    def trace(frame, event, arg):
        filename = frame.f_code.co_filename
        if filename not in files:
            rel = filename[len(root_prefix):].replace(os.sep, "/")
            files[filename] = (rel if os.path.normcase(filename).startswith(package_prefix)
                               and not {"tests", "testing", "test"}.intersection(rel.split("/")[:-1]) else "")
        rel = files[filename]
        if not rel or frame.f_code.co_name.startswith("<") or not frame.f_code.co_flags & 2:
            return None
        if event == "return":
            key = (rel, frame.f_code.co_firstlineno, frame.f_code.co_qualname)
            exits[key] = frame.f_lineno
            exits.move_to_end(key)
            if len(exits) > 8:
                exits.popitem(last=False)
        return trace

    source = compile(ast.fix_missing_locations(Assertions().visit(ast.parse(check))), "<public-example>", "exec")
    reached = []
    detail = ""
    try:
        if tracing:
            sys.settrace(trace)
        namespace = {"__name__": "__main__", "_trace_assertions": reached}
        exec(source, namespace)
        if not reached:
            for name, func in namespace.copy().items():
                if name.startswith("test_") and callable(func) and getattr(func, "__module__", "") == "__main__":
                    func()
        status = "pass" if reached else "unreached"
    except Exception as exc:
        status = "assertion failed" if isinstance(exc, AssertionError) else "exception"
        detail = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__.tb_next, limit=-6))
    finally:
        sys.settrace(None)
    return {"status": status, "assertions": len(reached), "detail": detail,
            "frames": [[*key, line] for key, line in reversed(exits.items())]}


def main():
    spec = json.load(sys.stdin)
    root = Path.cwd()
    scratch = Path(spec["scratch"])
    sys.path[:0] = [str(root / "src"), str(root)]
    guard(root, scratch)
    package = importlib.import_module(spec["package"])
    pkgdir = Path(package.__file__).resolve().parent
    if not pkgdir.is_relative_to(root):
        raise ValueError("expected package from the selected checkout")
    if spec["mode"] == "test":
        import pytest
        return pytest.main(["-c", str(scratch / "pytest.ini"), "--rootdir", str(root), "--confcutdir", str(root),
                            "-q", "--tb=short", "--disable-warnings", "-p", "pytest_mock.plugin", "-p", "no:cacheprovider",
                            "--junitxml", str(scratch / "grade.xml"), "--basetemp", str(scratch / "tmp"), *spec["scope"]])
    result = example(spec["check"], root, pkgdir, spec["mode"] == "trace")
    (scratch / "example.json").write_text(json.dumps(result), encoding="utf8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
