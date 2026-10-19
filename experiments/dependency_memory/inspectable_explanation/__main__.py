import argparse
import json
from pathlib import Path
from . import study
from ..inspectable_repair import runner

p=argparse.ArgumentParser(description="Frozen 240-task failed-explanation study")
p.add_argument("command",choices=("prepare","run","verify"))
p.add_argument("--run",type=Path,required=True)
p.add_argument("--preflight",type=Path)
a=p.parse_args()
if a.command=="prepare":
    m=study.prepare(a.run,runner.read(a.preflight) if a.preflight else None)
    result={k:m[k] for k in ("id","task_count","max_calls","workers","tasks_sha256")}
elif a.command=="run":
    result=study.run(a.run)
else:
    result={k:v for k,v in study.verify(a.run).items() if k!="tasks"}
print(json.dumps(result,indent=2))
