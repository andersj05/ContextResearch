"""Cold offline audit of actor inputs, actual source submissions, grades and costs."""
from collections import Counter
import gzip
import json
from pathlib import Path
import sys

from . import actors
from .analysis import ablations
from .grading import code, snapshot
from .intake import OUT, PACKAGE, read, sha
from .study import compact


def export_sources():
    all_sources={}
    for name,t in read(OUT/"intake.json")["tasks"].items():
        pins={}
        for rev in ("base","head"):
            tree=snapshot(t,rev)
            licenses={f.name:f.read_text(encoding="utf-8-sig",errors="replace") for f in tree.iterdir()
                      if f.is_file() and f.name.lower().startswith(("license","copying","notice"))}
            if not licenses: raise ValueError("No upstream license for "+name)
            pins[rev]={"oid":t[rev],"path":t["file"],"source":code(t,rev),"licenses":licenses}
        all_sources[name]=pins
    dest=OUT/"source-files.json.gz"
    with dest.open("xb") as writer: writer.write(gzip.compress(json.dumps(all_sources).encode(),mtime=0))


def require(ok,what):
    if not ok: raise ValueError(what)


def verify():
    frozen=read(OUT/"intake.json")
    pins=json.loads(gzip.decompress((OUT/"source-files.json.gz").read_bytes()))
    summary=read(OUT/"summary.json")
    rows={r["id"]:r for r in summary["issues"]}
    tasks=frozen["tasks"]
    require(set(tasks)==set(pins)==set(rows),"issue alignment")
    for file,digest in frozen["implementation"].items():
        require(sha((PACKAGE/file).read_bytes())==digest,"frozen implementation "+file)
    for mod,group in frozen["audit"].items():
        count=sum(r.get("control",{}).get("state")=="qualified" for r in group["screened"])
        require(count==group["admitted"]==sum(t["package"]==mod for t in tasks.values()),"intake count "+mod)
    episodes={f.stem:read(f) for f in (OUT/"episodes").glob("*.json")}
    threads={r["thread"] for r in episodes.values()}
    require(len(threads)==len(episodes)==6*len(tasks),"actor conservation")
    role_groups={"first":["first"],"review":["review","reader"],"final":["A","B","C"]}
    prompts={}
    for phase,roles in role_groups.items():
        pack=json.loads(gzip.decompress((OUT/"packets"/(phase+".json.gz")).read_bytes()))
        expected={name+"."+role for name in tasks for role in roles}
        require(set(pack["order"])==set(pack["prompts"])==expected and len(pack["order"])==len(expected),"frozen order")
        for identity,body in pack["prompts"].items():
            e=episodes[identity]
            require(e["stage"]==phase and e["model"]["model"]==frozen["model"] and
                    sha(body.encode())==pack["sha256"][identity]==e["prompt_sha256"],identity)
            require(e["model"]["active_mcp"]==e["model"]["prior_turns"]==0,"external access "+identity)
            if e["status"]=="answered":
                u=e["usage"]
                require(u["inputTokens"]+u["outputTokens"]==u["totalTokens"],"meter "+identity)
        prompts.update(pack["prompts"])
    scores=Counter()
    metered=Counter()
    unique_files=0
    for name,t in tasks.items():
        actual=read(OUT/"grades"/(name+".json"))["states"]
        def edits(role):
            return (episodes[name+"."+role].get("answer") or {}).get("edits",[])
        base,gold=(pins[name][rev]["source"] for rev in ("base","head"))
        require(sha(base.encode())==t["base_source_sha256"] and sha(gold.encode())==t["head_source_sha256"],"source "+name)
        first=actors.edit(base,edits("first"))[0]
        outputs={"base":base,"reference":gold,"first":first,**ablations(base,gold)}
        outputs.update({arm:actors.edit(first,edits(arm))[0] for arm in "ABC"})
        require(set(outputs)==set(actual),"submitted source states "+name)
        unique_files+=len({sha(s.encode()) for s in outputs.values()})
        for label,src in outputs.items():
            state=actual[label]
            grade=state["grade"]
            passing=grade["rc"]==0 and grade["counts"].get("passed",0)>0 and not grade["bad"]
            require(grade["command"]==["suite",*t["scope"]] and state["grade_pass"]==passing,"grade "+name)
            require(state["source_sha256"]==sha(src.encode()),"patch "+name+" "+label)
            if label in ("first","A","B","C"):
                success=passing and episodes[name+"."+label]["status"]=="answered"
                require(rows[name]["pass"][label]==success,"outcome "+name)
                scores[label]+=success
        require(not actual["base"]["grade_pass"] and actual["reference"]["grade_pass"],"source controls "+name)
        log=compact(read(OUT/"public"/(name+".review.json")))
        chk=compact(read(OUT/"public"/(name+".final.json"))["reader"])
        b="\n\nCommand log and review\n"+log+"\n"+chk
        c="\n\nHandoff check\n"+chk+"\n\nCommand log and review\n"+log
        pb,pc=(prompts[name+"."+role] for role in "BC")
        require(pb.endswith(b) and pc.endswith(c) and pb[:-len(b)]==pc[:-len(c)],"matched evidence "+name)
        for arm in "ABC":
            for role in ("first","review" if arm=="A" else "reader",arm):
                metered[arm]+=episodes[name+"."+role].get("usage",{}).get("totalTokens",0)
    require(dict(scores)==summary["successes"],"aggregate outcome")
    require(all(summary["costs_per_deployed_arm"][a]["tokens"]==metered[a] for a in "ABC"),"aggregate cost")
    return {"issues":len(tasks),"unique_threads":len(threads),"unique_sources_within_issues":unique_files}


if __name__=="__main__":
    if sys.argv[1:]==["export-sources"]: export_sources()
    else: print(verify())
