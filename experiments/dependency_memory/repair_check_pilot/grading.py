"""Run public and private suites against one production file in disposable checkouts."""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
import difflib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET

from .intake import OUT, PROJECTS, WORK, read, save, sha

PYTHON = WORK/"runtime"/"Scripts/python.exe"
QUAL_DIR = WORK/"qualification-v2"
LEGACY_PYTHON = WORK/"runtime-tqdm"/"Scripts/python.exe"


def runtime(task):
    return LEGACY_PYTHON if task["package"]=="tqdm" else PYTHON


def qual_path(task):
    folder=WORK/"qualification-v3" if task["package"] in ("isort","tqdm") else QUAL_DIR
    return folder/(key(task)+".json")


RUNNER = """
import importlib, os, pathlib, sys
root=pathlib.Path.cwd().resolve()
sys.path[:0]=[str(root/'src'),str(root)]
if sys.argv[2] in ('smoke','probe'):
    allowed=[root,pathlib.Path(sys.base_prefix).resolve(),pathlib.Path(sys.prefix).resolve()]
    def guard(event,args):
        if event.startswith(('socket.','subprocess.')) or event in ('os.system','os.startfile'):
            raise PermissionError('operation outside public probe')
        if event in ('open','os.listdir','os.scandir') and args and isinstance(args[0],(str,bytes)):
            target=pathlib.Path(os.fsdecode(args[0])).resolve()
            if not any(target.is_relative_to(p) for p in allowed):
                raise PermissionError('path outside public probe')
            if event=='open' and len(args)>1 and isinstance(args[1],str) and any(s in args[1] for s in 'wax+'):
                raise PermissionError('write outside public check interface')
    sys.addaudithook(guard)
module=importlib.import_module(sys.argv[1])
if not pathlib.Path(module.__file__).resolve().is_relative_to(root): raise RuntimeError('nonlocal import')
if sys.argv[2]=='smoke':
    file=root/sys.argv[3]
    compile(file.read_bytes(),str(file),'exec')
    print('public import and compile passed')
elif sys.argv[2]=='probe':
    exec(compile((root/'.pilot/probe.py').read_bytes(),'<public-check>','exec'), {'__name__':'__main__'})
else:
    import pytest
    raise SystemExit(pytest.main(['-c',str(root/'.pilot/pytest.ini'),'--rootdir',str(root),'-q','--tb=short',
       '-p','pytest_mock.plugin','-p','no:cacheprovider','--junitxml',str(root/'.pilot/grade.xml'),
       '--basetemp',str(root/'.pilot/pytest-tmp'),*sys.argv[3:]]))
"""


def key(task):
    return f"{task['package']}-{task['pr']}"


def snapshot(task, rev):
    return WORK/"sources"/task[rev]


def code(task, rev):
    return (snapshot(task,rev)/task["file"]).read_text(encoding="utf-8-sig")


def sandbox_task(task, source, private, command, *, probe=None):
    start=time.monotonic()
    trials=WORK/"jobs"
    trials.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=key(task)+"-",dir=trials,ignore_cleanup_errors=True) as tmp:
        root=Path(tmp)
        shutil.copytree(snapshot(task,"base"),root,dirs_exist_ok=True)
        if private:
            for rel in task["assets"]:
                src=snapshot(task,"head")/rel
                dst=root/rel
                if src.is_file():
                    dst.parent.mkdir(parents=True,exist_ok=True)
                    shutil.copyfile(src,dst)
                elif dst.is_file():
                    dst.unlink()
        (root/task["file"]).write_text(source,encoding="utf8",newline="\n")
        support=root/".pilot"
        support.mkdir()
        (support/"pytest.ini").write_text("[pytest]\n",encoding="ascii")
        if probe is not None: (support/"probe.py").write_text(probe,encoding="utf8")
        env=os.environ.copy()
        env.update(PYTEST_DISABLE_PLUGIN_AUTOLOAD="1",TMP=str(support),TEMP=str(support),TMPDIR=str(support),
                   HYPOTHESIS_STORAGE_DIRECTORY=str(support/"hypothesis"),NO_COLOR="1",PYTHONIOENCODING="utf-8")
        timeout=20 if command[0]=="probe" else 120
        try:
            p=subprocess.run([str(runtime(task)),"-I","-B","-X","utf8","-c",RUNNER,task["package"],*command],
                             env=env,cwd=root,capture_output=True,timeout=timeout)
            output=(p.stdout+b"\n"+p.stderr).decode("utf8",errors="replace").replace(str(root),"<checkout>")
            output=output.replace(str(WORK),"<study-runtime>").replace(str(Path.home()),"<user-home>")
            rc=p.returncode
        except subprocess.TimeoutExpired:
            output,rc="timeout",124
        counts={}
        bad=[]
        xml=support/"grade.xml"
        if xml.exists():
            for elem in ET.parse(xml).getroot().iter("testcase"):
                status=next((s for s in ("error","failure","skipped") if elem.find(s) is not None),"passed")
                counts[status]=counts.get(status,0)+1
                if status in ("failure","error"):
                    bad.append([elem.get("classname","")+"::"+elem.get("name",""),status])
        clean="\n".join(line for line in output.splitlines() if line.strip())
        return {"command":command,"rc":rc,"counts":counts,"bad":bad,
                "tail":clean[-1100:],"seconds":round(time.monotonic()-start,4)}


def public_file(task):
    root=snapshot(task,"base")
    tokens=lambda s:set(re.findall(r"[a-z]{3,}",s.lower()))-{"test","tests","the","with","when","from"}
    target=tokens(task["file"]+" "+task["title"])
    paths=[p.relative_to(root).as_posix() for p in root.rglob("test*.py")
           if set(p.relative_to(root).parts[:-1]) & {"tests","test","testing"}]
    return min(paths,key=lambda p:(-len(tokens(Path(p).stem)&target),len(p),p)) if paths else None


def methods(text):
    found={}
    def visit(nodes, prefix=()):
        for n in nodes:
            if isinstance(n,ast.ClassDef):
                visit(n.body,(*prefix,n.name))
            elif isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith("test"):
                found["::".join((*prefix,n.name))]=ast.dump(n,include_attributes=False)
    visit(ast.parse(text).body)
    return found


def changed_nodes(task):
    selected=[]
    for rel in task["tests"]:
        before,after=(snapshot(task,r)/rel for r in ("base","head"))
        if not after.is_file(): continue
        few=methods(before.read_text(encoding="utf-8-sig")) if before.exists() else {}
        for name,body in methods(after.read_text(encoding="utf-8-sig")).items():
            if few.get(name)!=body:
                selected.append(rel+"::"+name)
    return selected


def clean_pass(x):
    return x["rc"]==0 and x["counts"].get("passed",0)>0 and not x["bad"]


def pin_qual(task):
    if not all((snapshot(task,r)/".study-ready").exists() for r in ("base","head")):
        return {"state":"need source","id":key(task)}
    for name in ("setup.py","setup.cfg","pyproject.toml","requirements.txt"):
        l,r=(snapshot(task,rev)/name for rev in ("base","head"))
        if l.is_file() and r.is_file() and l.read_bytes()!=r.read_bytes():
            # Keep changes for inspection. Most one-file fixes do not touch packaging.
            old=l.read_text(encoding="utf8",errors="replace").splitlines()
            new=r.read_text(encoding="utf8",errors="replace").splitlines()
            changes=[line[:200] for line in difflib.ndiff(old,new) if line.startswith(("+ ","- "))]
            if any(re.search(r"(install_requires|^\+ .*dependencies\s*=|^\+ [a-z][\w.-]*[<>=])",s,re.I) for s in changes):
                return {"state":"runtime dependency change","id":key(task),"metadata":name,"lines":changes[:12]}
    records=[]
    full=[p for p in task["tests"] if (snapshot(task,"head")/p).is_file()]
    for scope in (full,changed_nodes(task)):
        if not scope or (records and scope==full): continue
        head=sandbox_task(task,code(task,"head"),True,["suite",*scope])
        base=sandbox_task(task,code(task,"base"),True,["suite",*scope]) if clean_pass(head) else None
        records.append({"scope":scope,"head":head,"base":base})
        if base and base["rc"]==1 and base["counts"].get("failure",0)>0 and not base["counts"].get("error"):
            return {"state":"qualified","id":key(task),"scope":scope,"ordinary_test":public_file(task),"runs":records}
    return {"state":"control did not qualify","id":key(task),"runs":records}


def qualify_project(mod):
    pool=read(WORK/"metadata"/mod/"pool.json")
    report=[]
    passed=0
    for t in pool:
        if t["reason"]!="metadata eligible": continue
        receipt=qual_path(t)
        q=read(receipt) if receipt.exists() else pin_qual(t)
        report.append((key(t),q["state"]))
        if q["state"]=="need source": break
        if not receipt.exists(): save(receipt,q)
        if q["state"]=="qualified": passed+=1
        if passed==3: break
    return mod,report


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("action",choices=["qualify"])
    p.add_argument("--projects",nargs="+",default=list(PROJECTS.values()))
    args=p.parse_args()
    with ThreadPoolExecutor(max_workers=4) as pool:
        for result in pool.map(qualify_project,args.projects): print(result,flush=True)
