"""Freeze the paired allocation, deliver public tools and retain submitted patches."""
import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import random
import subprocess
import time

from ..repair_check_pilot import actors, intake
from ..repair_check_pilot.intake import read, save, sha
from . import navigation as nav
from .frame import OUT, PACKAGE, PROJECTS, WORK, tests
from .intake_flow import PUBLIC_EXCLUSIONS, batches, qualification
from .runtime import PYTHON, replace, run, tree
from .sources import checkout
from .transport import CLIENT, prepare

RULE = """Repair the reported behavior on the buggy checkout. You may inspect and edit using the operations below.
You have four model turns total. Submit up to four operations in order per turn. Each operates on the current file, so subsequent line numbers reflect earlier edits. Finish as soon as you have a patch you would submit. On the last turn make any remaining edits before finish. An empty final submission keeps the current files.
search: literal case-insensitive text in query; path is an optional file or directory prefix; leave query empty to list filenames. read: path and inclusive start/end line numbers (0 for a default window). edit: existing production Python file, inclusive start/end, exact replacement text with indentation; insert before N with start=N,end=N-1. rerun: execute the issue example. test: an original Python test path, optionally with ::Class::test or ::test. finish: submit the current checkout. Put unused strings as empty and unused numbers as zero. Use the note to record your progress for the next turn. Each turn gets 10,000 bytes of tool observations; up to two extra example reruns and one public test invocation in total. No other shell or outside sources are available."""


def allocation():
    return read(OUT / "launch.json")["allocation"]


def task_table():
    return {t["id"]: t for t in read(OUT / "tasks.json")}


def key(task, arm):
    return task["id"] + "-" + arm


def starter(task, arm):
    path = OUT / "starters" / (key(task, arm) + ".json")
    if path.exists():
        return
    root = tree(task, arm)
    before = time.monotonic()
    evidence = read(qualification(task["id"]))
    obs = run(task, root, "trace" if arm == "trace" else "example", check=evidence["check"])
    if (obs["status"], obs["detail"]) != (evidence["public_base"]["status"], evidence["public_base"]["detail"]):
        raise ValueError("Starter did not reproduce the shared diagnostic: " + key(task, arm) + " " + obs["detail"])
    files = nav.inventory(root, task["package"])
    frames = obs["frames"]
    lookup = frames or nav.lexical(task, evidence["check"], root, files)
    snippet = nav.snippets(root, lookup)
    counts = Counter("/".join(p.split("/")[:-1][:2]) for p in files)
    inventory = f"{len(files)} Python files. Directory counts: " + ", ".join(f"{p} ({n})" for p,n in sorted(counts.items()))
    save(path, {"episode":key(task, arm), "lookup":lookup, "trace_fallback":arm == "trace" and not frames,
                "source":snippet, "source_bytes":len(snippet.encode()), "inventory":nav.cut(inventory,1700),
                "public_example":obs, "seconds":round(time.monotonic()-before,6)})


def history(task, arm, before=5):
    items = []
    for i in range(1,before):
        path = OUT / "operations" / (key(task,arm) + f"-r{i}.json")
        if not path.exists():
            break
        items.append(read(path))
    return items


def totals(kit, past):
    return {"tokens":sum(s["tokens"] or 0 for s in past), "seconds":kit["seconds"]+sum(s["seconds"] for s in past),
            "rerun":sum(s["rerun"] for s in past), "test":sum(s["test"] for s in past)}


def packet(task, arm, n):
    kit = read(OUT / "starters" / (key(task,arm) + ".json"))
    q = read(qualification(task["id"]))
    past = history(task, arm, n)
    if len(past) < n-1 or any(s["stop"] for s in past):
        return None
    cost = totals(kit, past)
    if cost["seconds"] >= 360 or cost["tokens"] >= 40000:
        return None
    opening = (RULE + "\n\nOriginal report\n" + task["title"] + "\n" + task["body"] +
               "\n\nFailing public example\n" + q["check"] + "\n\nDiagnostic\n" + q["public_base"]["detail"] +
               "\n\nSearchable inventory\n" + kit["inventory"] + "\n\nInitial source lookup\n" + kit["source"])
    status = (f"\n\nTurn {n} of 4. Remaining: {40000-cost['tokens']} charged tokens, "
              f"{max(0,360-cost['seconds']):.1f} active seconds, {2-cost['rerun']} reruns and {1-cost['test']} public test.")
    log = ""
    for s in past:
        log += f"\nTurn {s['round']} note: {s['note']}\n" + s["observation"] + "\n"
    return opening + nav.cut(log, max(0,36000-len((opening+status).encode())), tail=True) + status


def make_queue(n):
    table = task_table()
    queue = []
    for row in allocation():
        task, arm = table[row["id"]], row["arm"]
        prompt = packet(task,arm,n)
        if prompt is not None:
            ident = key(task,arm) + f"-r{n}"
            prepare("edit", ident, prompt)
            queue.append(ident)
    save(OUT / "queues" / f"edit-{n}.json",queue)
    print("round", n, "identities", len(queue))


def freeze():
    if (OUT / "launch.json").exists():
        raise ValueError("allocation already frozen")
    all_tasks = [t for batch in batches() for t in read(batch)]
    tasks = [t for t in all_tasks if read(qualification(t["id"]))["state"]=="qualified"]
    if len(tasks) != 12:
        from .intake_flow import next_wave
        count = len(batches())
        next_wave()
        if len(batches()) != count:
            raise ValueError("a prespecified intake wave remains")
    save(OUT / "tasks.json",tasks)
    save(OUT / "attempts.json", [{"task":t, "provenance":read(WORK/"provenance"/(t["id"]+".json"))} for t in all_tasks])
    screening = []
    for mod in PROJECTS.values():
        frame = read(WORK / "metadata" / mod / "screen.json")
        for r in frame["rows"]:
            item = r["task"]
            screening.append({"repo":frame["repo"],"pr":r["pr"],"created":r["created"],"reason":r["reason"],
                              "public_review":PUBLIC_EXCLUSIONS.get(item["id"]) if item else None,
                              "issue":item["issue"] if item else None})
    save(OUT / "screening.json",screening)
    rng = random.Random(2026112405)
    ids = [t["id"] for t in tasks]
    rng.shuffle(ids)
    order = [{"id":ident, "arm":arm} for j,ident in enumerate(ids)
             for arm in (("ordinary","trace") if j%2==0 else ("trace","ordinary"))]
    table = task_table()
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(lambda r: starter(table[r["id"]],r["arm"]),order))
    runtime = subprocess.check_output([str(PYTHON),"-m","pip","freeze","--all"],text=True).splitlines()
    common = PACKAGE.parent
    impl = [*PACKAGE.glob("*.py"), PACKAGE/"PROTOCOL.md", PACKAGE/"IMPLEMENTATION.md", PACKAGE/"requirements.txt",
            common/"handoff_reuse/model_session.py", common/"repair_check_pilot/actors.py",common/"repair_check_pilot/grading.py",
            common/"repair_check_pilot/intake.py",common/"repair_check_pilot/linkaudit.py",
            common/"rollback_pilot/subscription/process.py", common/"rollback_pilot/records.py"]
    data_files = [OUT/"tasks.json", OUT/"screening.json", *(OUT/"starters").glob("*.json"),
                  *(qualification(t["id"]) for t in all_tasks)]
    manifest = {"protocol_commit":"a839c9e7","seed":2026112405,"allocation":order,
                "client":CLIENT,"model":"gpt-5.6-luna","effort":"low","runtime":runtime,
                "python":subprocess.check_output([str(PYTHON),"-V"],text=True).strip(),
                "implementation":{p.relative_to(intake.ROOT).as_posix():sha(p.read_bytes()) for p in sorted(impl)},
                "input_sha256":{p.relative_to(OUT).as_posix():sha(p.read_bytes()) for p in sorted(data_files)}}
    save(OUT/"launch.json", manifest)
    make_queue(1)


def apply_edits(root, edits):
    for e in edits:
        data, status = actors.edit((root/e["path"]).read_text(encoding="utf8"),[e])
        if status != "applied":
            raise ValueError("saved edit cannot replay: " + status)
        replace(root/e["path"],data.encode())


def reset_files(task, root, past, current):
    touched = {e["path"] for s in past for e in s["edits"]} | set(current)
    for rel in touched:
        replace(root/rel,(checkout(task)/rel).read_bytes())
    for s in past:
        apply_edits(root,s["edits"])


def apply_one(task, arm, n):
    episode = key(task,arm)
    identity = episode+f"-r{n}"
    dest = OUT / "operations" / (identity+".json")
    if dest.exists():
        return
    receipt = read(OUT/"episodes/edit"/(identity+".json"))
    kit = read(OUT/"starters"/(episode+".json"))
    past = history(task,arm,n)
    if len(past)!=n-1:
        raise ValueError("nonconsecutive operation")
    cost = totals(kit,past)
    tokens = receipt.get("usage",{}).get("totalTokens")
    elapsed = receipt.get("seconds",0)
    stop = ""
    if receipt["status"] != "answered" or tokens is None:
        stop = "model unavailable"
    elif cost["tokens"]+tokens > 40000 or cost["seconds"]+elapsed >=360 or receipt["generation_seconds"]>120:
        stop = "model budget"
    actions = receipt.get("answer",{}).get("actions",[])
    root = tree(task,arm)
    files = nav.inventory(root,task["package"])
    current = [a["path"] for a in actions[:4] if a.get("op")=="edit" and a.get("path") in files and not tests(a["path"])]
    reset_files(task,root,past,current)
    edits,obs = [],[]
    reruns = tests_run = 0
    check = read(qualification(task["id"]))["check"]
    before = time.monotonic()
    for a in actions[:4] if not stop else ():
        op, path = a["op"],a["path"]
        query = a["query"]
        remaining = 360-cost["seconds"]-elapsed-(time.monotonic()-before)
        if remaining <= 0:
            stop = "active time"
            break
        label = op + " " + path
        if op == "finish":
            stop = "submitted"
            result = "Submitted current files."
        elif op == "search":
            result = nav.search(root,files,path,query)
            label += " " + query
        elif op == "read" and path in files:
            start = max(1,a["start"])
            end = min(start+219,a["end"]) if a["end"]>=start else start+79
            result = nav.numbered(nav.lines(root,path),start,end)
        elif op == "read" and path in ("", "."):
            result = nav.listing(files,query)
        elif op == "edit" and path in files and not tests(path):
            change = {k:a[k] for k in ("path","start","end","text")}
            data,result = actors.edit((root/path).read_text(encoding="utf8"),[change])
            if result == "applied":
                if time.monotonic()-before < 360-cost["seconds"]-elapsed:
                    replace(root/path,data.encode())
                    edits.append(change)
                else:
                    stop = "active time"
                    result = "Edit arrived after the active-time limit."
            label += f" {a['start']}-{a['end']}"
        elif op == "rerun" and cost["rerun"]+reruns < 2:
            reruns += 1
            result = run(task,root,"example",check=check,timeout=min(65,remaining))
            result = result["status"]+"\n"+result["detail"]
        elif op == "test" and cost["test"]+tests_run < 1 and path.split("::")[0] in files and tests(path.split("::")[0]):
            tests_run += 1
            result = run(task,root,"test",scope=[path],timeout=min(65,remaining))
            result = f"pytest exit {result['rc']}\n"+result["detail"]
        else:
            result = "Unavailable operation, path, or allowance."
        obs.append(nav.cut(label+"\n"+result, 5900))
        if stop:
            break
    seconds = elapsed+time.monotonic()-before
    if not stop and cost["seconds"]+seconds>=360:
        stop = "active time"
    if n==4 and not stop:
        stop = "turn limit"
    save(dest,dict(identity=identity,round=n,stop=stop,edits=edits,observation=nav.cut("\n\n".join(obs),10000),
                   note=nav.cut(receipt.get("answer",{}).get("note",""),1400),tokens=tokens,seconds=round(seconds,6),
                   rerun=reruns,test=tests_run))


def apply_round(n):
    table = task_table()
    queue = read(OUT/"queues"/f"edit-{n}.json")
    def one(identity):
        ident,arm,_ = identity.rsplit("-",2)
        apply_one(table[ident],arm,n)
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(one,queue))
    if n<4:
        make_queue(n+1)
    print("delivered operations for",len(queue),"identities")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["freeze","apply"])
    p.add_argument("round",nargs="?",type=int,choices=range(1,5))
    args=p.parse_args()
    if args.action=="freeze":
        freeze()
    else:
        apply_round(args.round)
