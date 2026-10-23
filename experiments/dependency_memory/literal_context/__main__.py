import argparse
import json
from pathlib import Path
from . import study
from ..inspectable_repair import runner

p=argparse.ArgumentParser(description='Literal-context fixed-benchmark development retest; no restart or resend.')
p.add_argument('command',choices=('prepare','validate','run','verify'))
p.add_argument('--run',type=Path,required=True);p.add_argument('--preflight',type=Path);p.add_argument('--replay',action='store_true')
a=p.parse_args()
if a.command=='prepare':
    if not a.preflight:p.error('--preflight required')
    result=study.prepare(a.run,runner.read(a.preflight));result={k:v for k,v in result.items() if k not in ('tasks','protocol','source_bindings','preflight')}
elif a.command=='validate':result=study.validate(a.run)
elif a.command=='run':result=study.run(a.run)
else:result=study.verify(a.run,replay=a.replay)
print(json.dumps(result,indent=2))
