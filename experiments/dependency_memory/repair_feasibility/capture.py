"""Fetch one immutable public challenge release. Never execute downloaded files."""
import base64
from io import BytesIO
from pathlib import PurePosixPath
import re
import subprocess
import tarfile
from urllib.request import urlopen
from .data import OUT,save,sha

REPO='jkoppel/QuixBugs'


def capture():
    if (OUT/'sources.json.gz').exists(): raise ValueError('Source already pinned')
    commit=subprocess.check_output(['gh','api',f'repos/{REPO}/commits/HEAD','--jq','.sha'],text=True).strip()
    if not re.fullmatch(r'[0-9a-f]{40}',commit): raise ValueError('Missing immutable revision')
    with urlopen(f'https://codeload.github.com/{REPO}/tar.gz/{commit}',timeout=90) as stream: raw=stream.read()
    files={}
    with tarfile.open(fileobj=BytesIO(raw),mode='r:gz') as tar:
        for member in tar:
            parts=PurePosixPath(member.name).parts[1:]
            if not member.isfile() or not parts: continue
            name='/'.join(parts)
            if not (re.fullmatch(r'(correct_python_programs|python_programs)/[a-z0-9_]+\.py',name)
                    or re.fullmatch(r'json_testcases/[a-z0-9_]+\.json',name)
                    or len(parts)==1 and (name.lower().startswith('license') or name in ('README.md','tester.py'))):
                continue
            content=tar.extractfile(member).read()
            files[name]=dict(base64=base64.b64encode(content).decode(),sha256=sha(content))
    if not any(n.lower().startswith('license') for n in files): raise ValueError('Missing upstream license')
    save(OUT/'sources.json.gz',dict(repo=REPO,commit=commit,archive_sha256=sha(raw),files=files))
    print(commit,len(files),flush=True)


if __name__=='__main__': capture()
