"""Independently tabulate saved four-arm outcomes; no study-analysis imports."""
import argparse
from functools import lru_cache
from itertools import product
import hashlib
import json
from pathlib import Path
import re


@lru_cache(maxsize=None)
def signed_tail(a_only, b_only):
    distribution = {0: 1}
    for _ in range(a_only + b_only):
        following = {}
        for value,count in distribution.items():
            for step in (-1,1):
                following[value+step] = following.get(value+step,0) + count
        distribution = following
    cutoff = abs(a_only-b_only)
    return sum(count for value,count in distribution.items() if abs(value)>=cutoff) / 2**(a_only+b_only)


def audit(folder):
    manifest = json.loads((folder/"manifest.json").read_text(encoding="utf-8"))
    saved = json.loads((folder/"analysis.json").read_text(encoding="utf-8"))
    original = Path(__file__).resolve().parents[1]/manifest["parent_directory"] if "parent_directory" in manifest else folder
    truth = {t["task_id"]:t["expected"] for t in json.loads((original/"pre_live_audit.json").read_text(encoding="utf-8"))["tasks"]}
    calls = {p.stem:json.loads(p.read_text(encoding="utf-8")) for p in (folder/"calls").glob("*.json")}
    if original != folder:
        previous = {p.stem:json.loads(p.read_text(encoding="utf-8")) for p in (original/"calls").glob("*.json")}
        assert not set(previous)&set(calls)
        calls = {**previous,**calls}
    bits,valid = {},{}
    for identity,c in calls.items():
        if c["status"] != "received":
            continue
        try:
            v = json.loads(c["text"])
            good = (isinstance(v,dict) and set(v)=={"answer","explanation"} and all(type(x) is str for x in v.values())
                    and len(c["text"].encode("utf-8"))<=8192 and re.fullmatch(r"(?:0|[1-9][0-9]{0,29})",v["answer"]) is not None)
        except (ValueError,TypeError):
            good = False
        valid[identity] = good
        bits[identity] = int(bool(good and v["answer"]==truth[c["task_id"]]))
        assert bits[identity] == int(c["grade"]["correct"])
    checked = {}
    contrasts = (("answer_only","keep"),("remove","keep"),("explanation_only","remove"),("answer_only","remove"))
    for phase in ("discovery","confirmation"):
        selected = [t for t in manifest["tasks"] if t["phase"]==phase]
        eligible = [t for t in selected if valid.get(t["id"]+"--initial") and bits[t["id"]+"--initial"]==0]
        p = saved["phases"][phase]
        assert p["eligible"]==len(eligible)
        assert p["initial_known"]==sum(t["id"]+"--initial" in bits for t in selected)
        assert p["initial_correct"]==sum(bits.get(t["id"]+"--initial",0) for t in selected)
        for arm in ("keep","answer_only","explanation_only","remove"):
            ids = [t["id"]+"--"+arm for t in eligible if t["id"]+"--"+arm in bits]
            assert p["arms"][arm]["received"]==len(ids)
            assert p["arms"][arm]["correct"]==sum(bits[i] for i in ids)
        max_ps = []
        for (a,b),row in zip(contrasts,p["contrasts"]):
            pairs = [(bits.get(t["id"]+"--"+a),bits.get(t["id"]+"--"+b)) for t in eligible]
            complete = [(x,y) for x,y in pairs if x is not None and y is not None]
            w = sum(x>y for x,y in complete)
            l = sum(y>x for x,y in complete)
            assert row["complete_pairs"]==len(complete)
            assert row["cells"]["a_only"]==w and row["cells"]["b_only"]==l
            assert row["effect"]==((w-l)/len(complete) if complete else None)
            assert row["exact_p"]==(signed_tail(w,l) if complete else None)
            missing = sum(x is None for pair in pairs for x in pair)
            if missing>16:
                raise ValueError("Independent exhaustive missing-score check exceeds the 16-score envelope")
            effects,ps = [],[]
            for replacement in product((0,1),repeat=missing):
                it = iter(replacement)
                filled = [(next(it) if x is None else x,next(it) if y is None else y) for x,y in pairs]
                u,v = sum(x>y for x,y in filled),sum(y>x for x,y in filled)
                effects.append((u-v)/len(filled) if filled else None)
                ps.append(signed_tail(u,v))
            bounds = [min(effects),max(effects)] if eligible else None
            assert row["completion_bounds"]==bounds
            assert row["conservative_p"]==max(ps)
            max_ps.append(max(ps))
        # Compute each adjusted p by its closed-form max over ordered ranks.
        ranked = sorted(enumerate(max_ps),key=lambda x:x[1])
        adjusted = {}
        for rank,(index,value) in enumerate(ranked):
            adjusted[index] = min(1.,max((4-j)*q for j,(_,q) in enumerate(ranked[:rank+1])))
        assert [r["holm_conservative_p"] for r in p["contrasts"]]==[adjusted[i] for i in range(4)]
        checked[phase] = {"eligible":len(eligible),"independent_contrasts_checked":4,"arms":p["arms"]}
    known = [c for c in calls.values() if c["status"]=="received"]
    for d,c in zip(saved["phases"]["discovery"]["contrasts"],saved["phases"]["confirmation"]["contrasts"]):
        bounds=c["completion_bounds"]
        gate=bool(d["effect"] is not None and c["effect"] is not None and d["effect"]*c["effect"]>0
            and c["complete_pairs"]>=40 and abs(c["effect"])>=.15 and c["holm_conservative_p"]<=.05
            and bounds and (bounds[0]>0 or bounds[1]<0))
        assert c["candidate_confirmed"]==gate
    usage = {k:sum(c.get("usage",{}).get(k,0) for c in known) for k in ("input_tokens","cached_input","output","reasoning")}
    assert usage==saved["usage"]
    assert len(known)==saved["known_calls"] and len(calls)-len(known)==saved["unknown_calls"]
    assert len(calls)==saved["admissions"]
    return {"passed":True,"source_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "method":"Independent JSON response parsing, direct paired tabulation, signed-coin polynomial convolution, exhaustive missing-score assignment and closed-form Holm ranks.",
            "received_grades_checked":len(bits),"new_model_calls":0,"phases":checked,"usage":usage}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run",required=True,type=Path)
    p.add_argument("--output",required=True,type=Path)
    a=p.parse_args()
    result=audit(a.run)
    with a.output.open("x",encoding="utf-8",newline="\n") as f:
        json.dump(result,f,indent=2)
        f.write("\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("phases","usage")},indent=2))
