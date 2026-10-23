import argparse
import json
from pathlib import Path
from . import probe

p=argparse.ArgumentParser(description='Frozen public-verifier recovery; never restart a started phase.')
p.add_argument('command',choices=('prepare','validate','run','verify'))
p.add_argument('--run',type=Path,required=True)
p.add_argument('--parent',type=Path)
p.add_argument('--replay',action='store_true')
a=p.parse_args()
if a.command=='prepare':
    if not a.parent:p.error('--parent is required')
    result=probe.prepare(a.run,a.parent)
    result={k:v for k,v in result.items() if k not in ('tasks','protocol','source_bindings','preflight')}
elif a.command=='validate':result=probe.validate(a.run)
elif a.command=='run':result=probe.run(a.run)
else:result=probe.verify(a.run,replay=a.replay)
print(json.dumps(result,indent=2))
