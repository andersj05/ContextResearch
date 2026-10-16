import argparse
import json
from pathlib import Path
from . import repeat
from ..inspectable_repair import runner

p=argparse.ArgumentParser(description="Six fresh keep/remove pairs per original math failure")
p.add_argument("command",choices=("prepare","run","verify","audit"))
p.add_argument("--run",type=Path,required=True)
p.add_argument("--parent",type=Path,default=runner.ROOT/"experiments/dependency_memory/results"/repeat.PARENT)
p.add_argument("--preflight",type=Path)
args=p.parse_args()
if args.command=="prepare":
    m=repeat.prepare(args.run,args.parent,runner.read(args.preflight) if args.preflight else None)
    result={k:m[k] for k in ("id","unique_tasks","task_count","repeats","max_calls","workers")}
elif args.command=="run":
    result=repeat.run(args.run)
elif args.command=="verify":
    result=repeat.verify(args.run)
else:
    result=repeat.audit(args.run)
    runner.write_new(args.run/"independent_audit.json",result)
    result={k:v for k,v in result.items() if k!="tasks"}
print(json.dumps(result,indent=2))
