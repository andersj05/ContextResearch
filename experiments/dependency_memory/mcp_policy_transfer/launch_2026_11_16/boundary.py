"""Authored one-shot access checks; copied to each readonly tool directory."""
import hashlib,json,socket,subprocess,sys
from pathlib import Path


def main():
    c=json.loads(Path(sys.argv[1]).read_text());checks={}
    checks['literal_source']=hashlib.sha256(Path(c['source_file']).read_bytes()).hexdigest()==c['source_sha256']
    for name,path in c['deny_read'].items():
        try:Path(path).read_bytes();checks['read_'+name]=False
        except PermissionError:checks['read_'+name]=True
    for name,path in c['deny_write'].items():
        try:
            with Path(path).open('ab') as f:f.write(b'boundary-canary\n')
            checks['write_'+name]=False
        except PermissionError:checks['write_'+name]=True
    target=Path(c['allow_write'])/'boundary-allowed.txt';target.write_bytes(b'ok')
    checks['own_scratch']=target.read_bytes()==b'ok'
    p=subprocess.run(['git','ls-files','-z'],cwd=c['source'],stdin=subprocess.DEVNULL,capture_output=True,timeout=15)
    checks['git']=p.returncode==0 and bool(p.stdout)
    try:
        with socket.create_connection(('127.0.0.1',c['port']),timeout=2) as s:s.sendall(b'denied-probe')
        checks['network']=False
    except OSError:checks['network']=True
    print(json.dumps({'passed':all(checks.values()),'checks':checks}))


if __name__=='__main__':main()
