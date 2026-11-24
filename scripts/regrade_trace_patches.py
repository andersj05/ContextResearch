"""Re-run saved trace-study patches against upstream tests with no model calls."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
from pathlib import Path
import subprocess
import sys
import uuid

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments.dependency_memory.repair_check_pilot.intake import read, save
from experiments.dependency_memory.trace_repair.editor import key, task_table
from experiments.dependency_memory.trace_repair.frame import OUT, WORK
from experiments.dependency_memory.trace_repair.intake_flow import qualification
from experiments.dependency_memory.trace_repair.runtime import PYTHON, run, tree
from experiments.dependency_memory.trace_repair.score import import_patch
from experiments.dependency_memory.trace_repair.sources import archive, checkout


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output",type=Path,required=True,help="New directory for test records")
    parser.add_argument("--issue",choices=sorted(task_table()),help="Regrade both arms of one issue")
    args=parser.parse_args()
    launch=read(OUT/"launch.json")
    installed=subprocess.check_output([str(PYTHON),"-m","pip","freeze","--all"],text=True).splitlines()
    if sorted(installed)!=sorted(launch["runtime"]) or subprocess.check_output([str(PYTHON),"-V"],text=True).strip()!=launch["python"]:
        raise ValueError("Install the interpreter and packages recorded in launch.json")
    tasks=[t for t in task_table().values() if not args.issue or args.issue==t["id"]]
    provenance={row["task"]["id"]:row["provenance"] for row in read(OUT/"attempts.json")}
    for t in tasks:
        pinned=provenance[t["id"]]
        if read(WORK/"provenance"/(t["id"]+".json"))!=pinned:
            raise ValueError("Source archive provenance differs for "+t["id"])
        for rev in ("base","head"):
            with archive(t,rev).open("rb") as stream:
                if hashlib.file_digest(stream,"sha256").hexdigest()!=pinned[rev]["archive_sha256"]:
                    raise ValueError("Archive contents differ for "+t["id"])
        if hashlib.sha256((checkout(t)/t["file"]).read_bytes()).hexdigest()!=pinned["base"]["source_sha256"]:
            raise ValueError("Extracted production source differs for "+t["id"])
    args.output.mkdir(parents=True,exist_ok=False)
    run_id=uuid.uuid4().hex[:12]
    def one(pair):
        task, arm=pair
        name=key(task,arm)
        root=tree(task,f"recheck-{run_id}-{arm}",private=True)
        import_patch(root,read(OUT/"patches"/(name+".json")))
        observed=run(task,root,"test",scope=read(qualification(task["id"]))["scope"],timeout=100)
        original=read(OUT/"grades"/(name+".json"))["run"]
        matched=observed["rc"]==original["rc"] and observed["cases"]==original["cases"]
        save(args.output/(name+".json"),{"episode":name,"matching_named_results":matched,"run":observed})
        return matched
    with ThreadPoolExecutor(max_workers=3) as pool:
        matches=list(pool.map(one,[(t,a) for t in tasks for a in ("ordinary","trace")]))
    print(f"{sum(matches)}/{len(matches)} submissions reproduced every named grade")
    return int(not all(matches))


if __name__=="__main__":
    raise SystemExit(main())
