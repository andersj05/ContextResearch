"""Reconcile the frozen pilot, its corrected row and the independent follow-ups offline."""
from collections import Counter
import gzip
import json
import sys

from . import actors, analysis, corrected, green, linkaudit, regrade, study, verify
from .intake import OUT, PACKAGE, read, save, sha


def require(condition,reason):
    if not condition: raise ValueError(reason)


def repeated(sub):
    grades=read(sub/"regrade.json")
    for name,rec in grades.items():
        old=read(sub/"grades"/(name+".json"))["states"]
        for role,h in rec["submissions"].items():
            check=rec["distinct_grades"][h]
            require(old[role]["source_sha256"]==h and old[role]["grade_pass"]==check["pass"] and
                    old[role]["grade"]["counts"]==check["counts"] and sorted(old[role]["grade"]["bad"])==sorted(check["bad"]),
                    "upstream regrade "+name+role)
    return sum(len(row["submissions"]) for row in grades.values())


def compile_result():
    original=verify.verify()
    require(green.build()==read(OUT/"green-approval.json"),"original green approvals")
    try:
        corrected.use_folder()
        one=verify.verify()
        require(green.build()==read(corrected.HERE/"green-approval.json"),"corrected green approvals")
    finally:
        for m in (analysis,green,study,verify,regrade):
            m.OUT=OUT
    links=linkaudit.summarize()
    require(links==read(OUT/"link-audit.json"),"link projection")
    example=read(OUT/"case-evidence.json")
    require(example["closure"]["issue"]["timelineItems"]["nodes"][-1]["closer"]["number"]==705 and
            all(v["status"]=="pass" for v in example["arrow_outcomes"].values()),"issue provenance")
    subsets=[OUT,corrected.HERE]
    original_summary,new_summary=(read(f/"summary.json") for f in subsets)
    aligned=[r for r in original_summary["issues"] if r["id"]!="arrow-1181"]
    combined=aligned+new_summary["issues"]
    rels=json.loads(gzip.decompress((OUT/"link-evidence.json.gz").read_bytes()))["development"]
    all_tasks={**read(OUT/"intake.json")["tasks"],**read(corrected.HERE/"intake.json")["tasks"]}
    for n,task in all_tasks.items():
        source=next(r for r in rels[task["repo"]] if r["pr"]==task["pr"])
        supported=task["issue"] in set(source["native"])|set(source["visible"])
        require(supported==(n!="arrow-1181"),"visible or native issue binding "+n)
    def count_scores(rows):
        return {a:sum(r["pass"][a] for r in rows) for a in ("first","A","B","C")}
    conflict=OUT/"conflict"
    frozen=read(conflict/"intake.json")
    outcome=read(conflict/"summary.json")
    original_packs=json.loads(gzip.decompress((OUT/"packets/final.json.gz").read_bytes()))["prompts"]
    binding=json.loads(gzip.decompress((conflict/"packets/final.json.gz").read_bytes()))
    source_files=json.loads(gzip.decompress((OUT/"source-files.json.gz").read_bytes()))
    arm_scores={}
    for ident in binding["order"]:
        name,arm,_=ident.split(".")
        require(frozen["screened"][name]["included"],"conflict eligibility")
        record=read(conflict/"episodes"/(ident+".json"))
        prompt=binding["prompts"][ident]
        require(prompt==original_packs[name+".C"]+"\n\nReview instruction\n"+frozen["directions"][arm] and
                sha(prompt.encode())==binding["sha256"][ident]==record["prompt_sha256"],"conflict packet "+ident)
        source=source_files[name]["base"]["source"]
        first=actors.edit(source,study.response(name+".first")["edits"])[0]
        next_source=actors.edit(first,(record.get("answer") or {}).get("edits",[]))[0]
        row=outcome["rows"][ident]
        require(sha(next_source.encode())==row["sha256"] and (first!=next_source)==row["changed"],"conflict edit")
        grade=row["grade"]
        passed=grade["rc"]==0 and grade["counts"].get("passed",0)>0 and not grade["bad"]
        require(passed==grade["pass"],"conflict grade")
        cell=arm_scores.setdefault(name,{}).setdefault(arm,Counter())
        cell.update(calls=1,passed=int(record["status"]=="answered" and passed),edits=int(first!=next_source))
    for name,arms in arm_scores.items():
        for arm,cell in arms.items():
            stored=outcome["by_issue"][name][arm]
            require(cell["calls"]==8 and all(stored[k]==v for k,v in cell.items()),"conflict aggregate")
    all_recs=[read(p) for sub in [*subsets,conflict] for p in (sub/"episodes").glob("*.json")]
    require(len({r["thread"] for r in all_recs})==len(all_recs),"global independent sessions")
    gc={}
    for sub in subsets: gc.update(read(sub/"green-approval.json")["issues"])
    del gc["arrow-1181"]
    gates={k:{"green":sum(v[k] for v in gc.values()),"green_incorrect":sum(v[k] and not v["graded_pass"] for v in gc.values()),
              "nongreen_correct":sum(not v[k] and v["graded_pass"] for v in gc.values())} for k in ("ordinary","reader","both")}
    actual_cost={}
    for arm in "ABC":
        tags=[r["id"] for r in combined]
        totals=Counter()
        for ident in tags:
            folder=corrected.HERE if ident in {r["id"] for r in new_summary["issues"]} else OUT
            prep="review" if arm=="A" else "reader"
            for role in ("first",prep,arm):
                rec=read(folder/"episodes"/(ident+"."+role+".json"))
                totals["tokens"]+=rec["usage"]["totalTokens"]
                totals["model_session_seconds"]+=rec["seconds"]
            local=read(folder/"public"/(ident+".review.json"))["ordinary"]
            obs=read(folder/"public"/(ident+".final.json"))[prep]["observation"]
            totals["public_seconds"]+=local["smoke"]["seconds"]+(local["public_suite"] or {}).get("seconds",0)+obs["seconds"]
            totals["format_seconds"]+=read(folder/"public"/(ident+".format.json"))[arm]/1e9
        actual_cost[arm]=dict(totals)
    return {"original":original,"replacement":one,"scores_frozen_ten":original_summary["successes"],
            "scores_nine_aligned":count_scores(aligned),"scores_corrected_ten":count_scores(combined),
            "corrected_issues":combined,"corrected_green":gates,"corrected_arm_costs":actual_cost,
            "corrected_reader_witnesses":[r["id"] for r in combined if r["checks"]["reader"]["base"] in
                ("exception","assertion failed") and r["checks"]["reader"]["reference"]=="pass"],
            "conflict":outcome["by_issue"],"conflict_keep_first":outcome["keep_first"],"link_groups":{g:r["total"] for g,r in links.items()},
            "repeated_genuine_submissions":sum(repeated(p) for p in subsets),"total_model_calls":len(all_recs),
            "total_actual_tokens":sum(rec.get("usage",{}).get("totalTokens",0) for rec in all_recs),
            "missing_usage":sum("usage" not in rec for rec in all_recs)}


if __name__=="__main__":
    data=compile_result()
    if sys.argv[1:]==["build"]: save(OUT/"all-results.json",data)
    else: require(data==read(OUT/"all-results.json"),"consolidated report")
    print(data["scores_corrected_ten"],data["total_model_calls"],data["total_actual_tokens"])
