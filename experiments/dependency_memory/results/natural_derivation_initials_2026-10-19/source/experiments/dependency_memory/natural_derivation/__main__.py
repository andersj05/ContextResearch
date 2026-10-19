import argparse
import json
from pathlib import Path
from . import study
from ..inspectable_repair import runner

p=argparse.ArgumentParser(description='Fresh natural derivation-error follow-up')
p.add_argument('command',choices=('prepare-initials','prepare-repairs','run','verify'))
p.add_argument('--run',type=Path,required=True);p.add_argument('--parent',type=Path);p.add_argument('--preflight',type=Path)
a=p.parse_args()
if a.command=='prepare-initials':
    m=study.prepare_initials(a.run,runner.read(a.preflight));r={k:m[k] for k in ('id','task_count','max_calls','cumulative_cap')}
elif a.command=='prepare-repairs':
    m=study.prepare_repairs(a.run,a.parent,runner.read(a.preflight));r={'id':m['id'],'max_calls':m['max_calls'],'natural_failures':len(m['decisions']),'targeted':sum(d['eligible'] for d in m['decisions'].values())}
elif a.command=='run':r=study.run(a.run)
else:r=study.verify(a.run)
print(json.dumps(r,indent=2))
