"""Extract source context for named functions, with full-file fallback metadata."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.dependency_memory.dependency_slice import selector

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('path',type=Path);p.add_argument('roots',nargs='+')
    a=p.parse_args();source=a.path.read_text(encoding='utf-8');saved=selector.index(source)
    result=selector.select(saved,source,a.roots)
    result['index_bytes']=selector.retained_bytes(saved)
    print(json.dumps(result,indent=2,ensure_ascii=False))
