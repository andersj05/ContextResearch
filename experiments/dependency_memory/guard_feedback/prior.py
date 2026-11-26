"""Look up qualified repository names in pinned historical research files, including gzip."""
import gzip
import subprocess
from collections import defaultdict
from pathlib import PurePosixPath
from .common import PRIOR, OUT, save

NAMES = {
    'un33k/python-slugify': ['un33k/python-slugify'],
    'jpvanhal/inflection': ['jpvanhal/inflection'],
    'suor/funcy': ['suor/funcy'],
    'astanin/python-tabulate': ['astanin/python-tabulate','python-tabulate/python-tabulate'],
    'jsvine/pdfplumber': ['jsvine/pdfplumber'],
    'dgilland/pydash': ['dgilland/pydash'],
}
ROOTS = ['experiments','research','docs','paper','sources','provenance','scripts','source-notes']
SUFFIXES = {'.md','.txt','.json','.jsonl','.yaml','.yml','.csv','.tsv','.py','.gz','.toml','.rst','.html','.ndjson','.log','.patch','.diff'}


def audit():
    listing = subprocess.check_output(['git','ls-tree','-rz',PRIOR,'--',*ROOTS])
    paths = defaultdict(list)
    for line in listing.split(b'\0'):
        if not line:
            continue
        meta, raw = line.split(b'\t', 1)
        name = raw.decode()
        if PurePosixPath(name).suffix.lower() in SUFFIXES:
            paths[meta.split()[2]].append(name)
    terms = {k: [n.encode() for n in v] for k,v in NAMES.items()}
    hits = {k: [] for k in terms}
    compressed = count = size = 0
    with subprocess.Popen(['git','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        for oid, names in paths.items():
            proc.stdin.write(oid+b'\n')
            proc.stdin.flush()
            header = proc.stdout.readline().split()
            if header[:2] != [oid,b'blob']:
                raise ValueError(header)
            raw = proc.stdout.read(int(header[2]))
            if proc.stdout.read(1) != b'\n':
                raise ValueError('Malformed Git object')
            if raw[:2] == b'\x1f\x8b':
                raw = gzip.decompress(raw)
                compressed += 1
            count += 1
            size += len(raw)
            blob = raw.lower()
            for repo, keys in terms.items():
                if any(k in blob for k in keys):
                    hits[repo].extend(names)
        proc.stdin.close()
    data = dict(snapshot=PRIOR, roots=ROOTS, suffixes=sorted(SUFFIXES), files=sum(map(len,paths.values())),
                unique_blobs=count, gzip_blobs=compressed, expanded_bytes=size, aliases=NAMES, paths=hits)
    save(OUT/'historical-screen.json', data)
    print(count, compressed, {k: len(v) for k,v in hits.items()})


if __name__ == '__main__':
    audit()
