import argparse
import json
from pathlib import Path
from . import batch
from ..inspectable_repair import runner, math_audit

parser = argparse.ArgumentParser(description="Frozen 120-task math batch")
parser.add_argument("command",choices=("prepare","run","verify","audit"))
parser.add_argument("--run",type=Path,required=True)
parser.add_argument("--preflight",type=Path)
parser.add_argument("--fixture",action="store_true")
args = parser.parse_args()
if args.command == "prepare":
    result = batch.prepare(args.run,runner.read(args.preflight) if args.preflight else None,args.fixture)
    result = {k:result[k] for k in ("id","task_count","max_calls","workers","tasks_sha256")}
elif args.command == "run":
    result = batch.run(args.run)
elif args.command == "verify":
    result = batch.verify(args.run)
else:
    result = math_audit.audit(args.run)
    runner.write_new(args.run/"independent_audit.json",result)
    result = {k:v for k,v in result.items() if k != "tasks"}
print(json.dumps(result,indent=2))
