"""Plan conservative same-file repair groups and return their source context."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.dependency_memory.batched_context import planner
from experiments.dependency_memory.literal_context import selector

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('path',type=Path);p.add_argument('roots',nargs='+');a=p.parse_args()
    source=a.path.read_text(encoding='utf-8');out=planner.plan(source,a.roots);index=selector.index(source)
    out['contexts']=[selector.select(index,source,roots) for roots in out['groups']]
    print(json.dumps(out,ensure_ascii=False,indent=2))
