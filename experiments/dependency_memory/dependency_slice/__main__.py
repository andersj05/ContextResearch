import argparse
import json
from pathlib import Path
from . import study
from ..inspectable_repair import runner

p=argparse.ArgumentParser(description='Source-context retrieval development')
p.add_argument('command',choices=('prepare','validate','run','verify'))
p.add_argument('--run',type=Path,required=True);p.add_argument('--preflight',type=Path)
p.add_argument('--cohort-from',type=Path)
p.add_argument('--phase',choices=('calibration','confirmation'));p.add_argument('--replay',action='store_true')
a=p.parse_args()
if a.command=='prepare':
    m=study.prepare(a.run,runner.read(a.preflight),a.cohort_from);r={'id':m['id'],'tasks':len(m['tasks']),'max_calls':m['max_calls']}
elif a.command=='validate':r=study.validate(a.run)
elif a.command=='run':r=study.run(a.run,a.phase)
else:r=study.verify(a.run,a.phase,a.replay)
print(json.dumps(r,indent=2))
