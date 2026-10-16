"""Independent post-collection tabulation; no collector/analysis imports or calls."""
from collections import Counter
from datetime import datetime
from pathlib import Path
import json


def audit(folder):
    folder=Path(folder)
    read=lambda path:json.loads(path.read_text(encoding="utf-8"))
    m=read(folder/"manifest.json")
    saved=read(folder/"analysis.json")
    certificates={x["task_id"]:x["expected"] for x in read(folder/"pre_live_audit.json")["tasks"]}
    calls={p.stem:read(p) for p in (folder/"calls").glob("*.json")}
    events=[json.loads(line) for line in (folder/"events.jsonl").read_text(encoding="utf-8").splitlines()]
    units=[]
    for task in m["tasks"]:
        row={"id":task["id"],"original":task["original_task_id"],"family":task["family"],
            "level":task["level"],"round":task["repetition"],"first_arm":task["first_arm"]}
        for arm in ("keep","remove"):
            call=calls.get(task["id"]+"--"+arm)
            if not call or call["status"]!="received":
                row[arm]=None
                continue
            row[arm]=call["grade"]["correct"]
            if call["grade"]["status"]!="invalid":
                assert row[arm]==(json.loads(call["text"])["answer"]==certificates[row["original"]])
            request=json.loads(call["request"])
            assert set(request)=={"instruction","task","feedback","failed_attempt"}
            assert request["task"]==task["prompt"]
            expected=m["baselines"][row["original"]]["initial"]["text"] if arm=="keep" else None
            assert request["failed_attempt"]==expected
        units.append(row)
    def tabulate(rows):
        complete=[r for r in rows if r["keep"] is not None and r["remove"] is not None]
        paired=Counter((r["keep"],r["remove"]) for r in complete)
        return {"planned":len(rows),"unique_tasks":len({r["original"] for r in rows}),
            "complete":len(complete),"keep_correct":sum(r["keep"] is True for r in rows),
            "remove_correct":sum(r["remove"] is True for r in rows),
            "keep_known":sum(r["keep"] is not None for r in rows),
            "remove_known":sum(r["remove"] is not None for r in rows),
            "keep_only":paired[True,False],"remove_only":paired[False,True],
            "both_correct":paired[True,True],"both_wrong":paired[False,False],
            "incomplete":len(rows)-len(complete)}
    total=tabulate(units)
    assert total["complete"]==saved["comparison"]["complete_pairs"]
    for key in ("both_correct","both_wrong","incomplete"):
        assert total[key]==saved["paired"][key]
    for arm in ("keep","remove"):
        assert total[arm+"_correct"]==saved["arms"][arm]["correct"]
        assert total[arm+"_known"]==saved["arms"][arm]["known"]
        assert total[arm+"_only"]==saved["paired"][arm+"_wins"]
    groups={}
    for key in ("family","level","round","first_arm","original"):
        result_key={"round":"repetition","original":"original_task_id"}.get(key,key)
        groups[key]={}
        for value in sorted({r[key] for r in units}):
            table=tabulate([r for r in units if r[key]==value])
            reference=saved["by_"+result_key][str(value)]
            assert table["complete"]==reference["complete_pairs"]
            assert table["unique_tasks"]==reference["unique_tasks"]
            for arm in ("keep","remove"):
                assert table[arm+"_correct"]==reference["arms"][arm]["correct"]
                assert table[arm+"_known"]==reference["arms"][arm]["known"]
            groups[key][str(value)]=table
    received=[c for c in calls.values() if c["status"]=="received"]
    usage={k:sum(c["usage"][k] for c in received) for k in ("input_tokens","cached_input","output","reasoning")}
    assert usage==saved["usage"]
    assert saved["known_calls"]==len(received)
    assert all(c["stage"] in {"keep","remove"} for c in calls.values())
    assert saved["initial_known"]==0 and saved["comparison"]["exact_discordance_p"] is None
    start=next(e["at"] for e in events if e["type"]=="started")
    stop=events[-1]["at"]
    directions={}
    for family in ("subsets","necklaces"):
        all_tasks=[value for key,value in groups["original"].items() if key.startswith(family+"-")]
        tasks=[t for t in all_tasks if t["complete"]==m["repeats"]]
        directions[family]={"keep_higher":sum(t["keep_correct"]>t["remove_correct"] for t in tasks),
            "remove_higher":sum(t["remove_correct"]>t["keep_correct"] for t in tasks),
            "tied":sum(t["remove_correct"]==t["keep_correct"] for t in tasks),
            "incomplete_original_tasks":len(all_tasks)-len(tasks)}
    return dict(passed=True,real_model_calls=0,new_calls=len(calls),received=len(received),
        overall=total,groups=groups,original_task_directions=directions,usage=usage,
        collection_wall_seconds=(datetime.fromisoformat(stop)-datetime.fromisoformat(start)).total_seconds(),
        summed_call_seconds=sum(c["elapsed_seconds"] for c in calls.values()),units=units)


if __name__=="__main__":
    folder=Path(__file__).resolve().parent
    result=audit(folder)
    with (folder/"summary_audit.json").open("x",encoding="utf-8",newline="\n") as stream:
        json.dump(result,stream,indent=2);stream.write("\n")
    print(json.dumps({k:v for k,v in result.items() if k not in {"units","groups"}},indent=2))
