"""Local checkout construction and offline execution, shared by both arms."""
from pathlib import Path
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from ..repair_check_pilot.intake import read
from .frame import PACKAGE, WORK
from .sources import archive, checkout, members

PYTHON = WORK / "runtime/Scripts/python.exe"


def replace(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".trace-writing")
    tmp.write_bytes(data)
    os.replace(tmp, path)


def tree(task, role, private=False):
    root = WORK / "trees" / task["id"] / role
    ready = root.parent / (role + ".ready")
    if ready.exists():
        return root
    def link(source, dest):
        if os.path.exists(dest):
            return dest
        try:
            os.link(source, dest)
        except OSError:
            shutil.copyfile(source, dest)
        return dest
    shutil.copytree(checkout(task), root, copy_function=link, dirs_exist_ok=True)
    if private:
        with ZipFile(archive(task, "head")) as z:
            entries = members(z)
            for rel in task["assets"]:
                dest = root / rel
                if rel in entries:
                    replace(dest, z.read(entries[rel]))
                elif dest.is_file():
                    dest.unlink()
    ready.touch()
    return root


def accepted(task):
    with ZipFile(archive(task, "head")) as z:
        return z.read(members(z)[task["file"]])


def run(task, root, mode, *, check="", scope=(), timeout=65):
    start = time.monotonic()
    scratch_root = WORK / "scratch"
    scratch_root.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch_root, ignore_cleanup_errors=True) as tmp:
        scratch = Path(tmp)
        (scratch / "pytest.ini").write_text("[pytest]\n", encoding="ascii")
        env = {k:v for k,v in os.environ.items() if k.upper() in {"SYSTEMROOT","WINDIR","COMSPEC","SYSTEMDRIVE","PROCESSOR_ARCHITECTURE","NUMBER_OF_PROCESSORS"}}
        env.update(TEMP=tmp, TMP=tmp, TMPDIR=tmp, HOME=tmp, USERPROFILE=tmp, APPDATA=tmp, LOCALAPPDATA=tmp,
                   PATH=str(PYTHON.parent) + os.pathsep + str(Path(env.get("SystemRoot", "C:/Windows")) / "System32"),
                   PYTEST_DISABLE_PLUGIN_AUTOLOAD="1", HYPOTHESIS_STORAGE_DIRECTORY=str(scratch / "hypothesis"),
                   MPLCONFIGDIR=str(scratch / "mpl"), MPLBACKEND="Agg", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
        spec = dict(package=task["package"], scratch=tmp, mode=mode, check=check, scope=scope)
        def clean(value):
            for path, label in [(str(root), "<checkout>"), (tmp, "<scratch>"), (str(WORK), "<runtime>"),
                                (str(PACKAGE), "<harness>"), (str(Path.home()), "<home>")]:
                value = re.sub(re.escape(path), lambda m: label, value, flags=re.I)
                value = re.sub(re.escape(path.replace("\\", "/")), lambda m: label, value, flags=re.I)
            return value.strip()
        try:
            proc = subprocess.run([str(PYTHON), "-I", "-B", "-X", "utf8", str(PACKAGE / "worker.py")],
                                  cwd=root, input=json.dumps(spec).encode(), capture_output=True, timeout=max(0.05, timeout), env=env)
            diagnostic = clean((proc.stdout + proc.stderr).decode("utf8", "replace"))
            rc = proc.returncode
        except subprocess.TimeoutExpired:
            rc, diagnostic = 124, "execution timed out"
        result = {"rc": rc, "detail": diagnostic[-2400:]}
        if mode == "test":
            cases = {}
            xml = scratch / "grade.xml"
            if xml.exists():
                for case in ET.parse(xml).iter("testcase"):
                    name = case.get("classname", "") + "::" + case.get("name", "")
                    cases[name] = next((s for s in ("error", "failure", "skipped") if case.find(s) is not None), "passed")
            result["cases"] = cases
        elif (scratch / "example.json").exists() and rc == 0:
            result.update(read(scratch / "example.json"))
            result["detail"] = clean(result["detail"])
        else:
            result.update(status="timeout" if rc == 124 else "host failure", frames=[], assertions=0)
        result["seconds"] = round(time.monotonic() - start, 6)
        return result
