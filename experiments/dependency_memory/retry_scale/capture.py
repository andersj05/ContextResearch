"""Download the named public releases as data, checking immutable identities before use."""
import argparse
import base64
import hashlib
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime,timezone
from io import BytesIO
import json
from pathlib import PurePosixPath
import re
import subprocess
import tarfile
from time import sleep,time
from urllib.request import Request,urlopen
from .common import OUT,WORK,rank,read,save,sha

HF='nebius/SWE-rebench-leaderboard-trajectories'
REV='ed7fa382d5a6bbdd1524a0fde184f76fc88982e8'
ZENODO='17867301'


def request(url):
    return urlopen(Request(url,headers={'User-Agent':'ContextResearch-retry-study/1.0'}),timeout=120)


def get_json(url):
    with request(url) as response:
        return json.load(response)


def digest(path,algorithm='sha256'):
    with path.open('rb') as f:
        return hashlib.file_digest(f,algorithm).hexdigest()


def download(url,path,expected=None,algorithm='sha256',size=None):
    path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists() and (size is None or path.stat().st_size==size) and (not expected or digest(path,algorithm)==expected):
        return
    temp=path.with_suffix(path.suffix+'.part')
    for attempt in range(4):
        try:
            with request(url) as response,temp.open('wb') as f:
                while block:=response.read(1024*1024): f.write(block)
            if size is not None and temp.stat().st_size!=size: raise ValueError('Download size differs')
            if expected and digest(temp,algorithm)!=expected: raise ValueError('Download digest differs')
            temp.replace(path);return
        except Exception:
            if attempt==3: raise
            sleep(2**attempt)


def track():
    dest=OUT/'track-sources.json.gz'
    if dest.exists():return
    rev=subprocess.check_output(['gh','api','repos/exercism/python/commits/HEAD','--jq','.sha'],text=True).strip()
    if not re.fullmatch(r'[a-f0-9]{40}',rev):raise ValueError('Invalid commit')
    path=WORK/'releases'/'track.tar.gz'
    download('https://codeload.github.com/exercism/python/tar.gz/'+rev,path)
    files={}; exercises=set()
    with tarfile.open(path,'r:gz') as tar:
        for m in tar:
            parts=PurePosixPath(m.name).parts[1:]; rel='/'.join(parts)
            if len(parts)>=3 and parts[:2]==('exercises','practice'):exercises.add(parts[2])
            if not m.isfile():continue
            if not (parts[:2]==('exercises','practice') and len(parts)>=4
                    or rel in ('LICENSE','README.md','config.json')):continue
            if m.size>4_000_000: continue
            raw=tar.extractfile(m).read()
            files[rel]=dict(sha256=sha(raw),b64=base64.b64encode(raw).decode())
    if 'LICENSE' not in files:raise ValueError('Missing license')
    save(dest,dict(repo='exercism/python',commit=rev,archive_sha256=digest(path),
                   exercises=sorted(exercises),files=files))
    print('track',rev,len(exercises),len(files),flush=True)


def ci():
    root=WORK/'releases'; info=get_json('https://zenodo.org/api/records/'+ZENODO)
    row=next(r for r in info['files'] if r['key']=='MSR_Replication_Kit.7z')
    algo,expected=row['checksum'].split(':')
    if expected!='abf50d6111ca1cf9d59ce22bf1e6e0ac':raise ValueError('Release checksum drift')
    path=root/row['key'];download(row['links']['self'],path,expected,algo,row['size'])
    save(OUT/'ci-release.json',dict(record=ZENODO,doi=info.get('doi'),filename=row['key'],
         bytes=row['size'],md5=expected,sha256=digest(path),license=info['metadata'].get('license')))
    print('CI archive',path.stat().st_size,flush=True)


def traces():
    manifest=OUT/'trace-shards.json';base='https://huggingface.co/api/datasets/'+HF+'/tree/'+REV+'/data'
    configs=sorted(r['path'].split('/')[-1] for r in get_json(base) if r['type']=='directory')
    frame={}; chosen=[]
    for cfg in configs:
        entries=get_json(base+'/'+cfg+'?limit=1000')
        options=[{'path':r['path'],'bytes':r['size'],'sha256':r['lfs']['oid'],'config':cfg}
                 for r in entries if r['path'].endswith('.parquet')]
        if not options or len(entries)>=1000:raise ValueError('Incomplete shard listing')
        frame[cfg]=options
        chosen.extend(sorted(options,key=lambda r:rank('shard',r['path']))[:2])
    save(manifest,dict(dataset=HF,revision=REV,frame=frame,selected=chosen))
    def fetch(row):
        path=WORK/'releases'/row['path']
        url=f"https://huggingface.co/datasets/{HF}/resolve/{REV}/{row['path']}?download=true&study={int(time())}"
        download(url,path,row['sha256'],size=row['bytes'])
        print('trace shard',row['path'],path.stat().st_size,flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:list(pool.map(fetch,chosen))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('release',choices=('track','ci','traces'))
    {'track':track,'ci':ci,'traces':traces}[parser.parse_args().release]()
