"""Post-collection arithmetic cross-check; no model or production analysis imports.

Run from any directory. Reads only the sealed files beside this script and
prints JSON. This additional audit does not change the frozen estimand.
"""
from collections import Counter
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json


def check():
    folder = Path(__file__).resolve().parent
    read = lambda name: json.loads((folder/name).read_text(encoding="utf-8"))
    manifest, report = read("manifest.json"), read("analysis.json")
    calls = {p.stem:json.loads(p.read_text(encoding="utf-8")) for p in (folder/"calls").glob("*.json")}
    events = [json.loads(line) for line in (folder/"events.jsonl").read_text(encoding="utf-8").splitlines()]
    assert events[-1]["type"] in {"completed","completed_with_gaps","stopped"}
    assert len(calls) == sum(e["type"] == "admitted" for e in events)
    known = [c for c in calls.values() if c["status"] == "received"]
    assert report["known_calls"] == len(known)
    assert report["unknown_calls"] == len(calls)-len(known)
    for call in known:
        metadata = call["metadata"]
        assert metadata["requested_model"] == metadata["session_model"] == "gpt-5.6-luna"
        assert metadata["effort"] == "low"
        inventory = metadata["mcp_inventory"]
        assert inventory["complete_inventory"] is True
        assert all(inventory[k] == 0 for k in ("tool_count","resource_count","resource_template_count"))
        assert set(metadata["protocol_observation"]["item_counts"]) <= {"userMessage","reasoning","agentMessage"}
        assert set(metadata["protocol_observation"]["server_error_codes"]) <= {"sessionBudgetExceeded"}
    for field,total in report["usage"].items():
        assert total == sum(c["usage"][field] for c in known)
    rows, pairs = [],Counter()
    for task in manifest["tasks"]:
        prefix = calls.get(task["id"]+"--initial",{})
        if prefix.get("grade",{}).get("status") != "incorrect":
            continue
        pair = []
        for arm in ("keep","remove"):
            call = calls.get(task["id"]+"--"+arm,{})
            pair.append(int(call["grade"]["correct"]) if call.get("status") == "received" else None)
        pairs[tuple(pair)] += 1
        rows.append({"task_id":task["id"],"keep":pair[0],"remove":pair[1]})
    complete = sum(n for pair,n in pairs.items() if None not in pair)
    c = report["comparison"]
    assert c["complete_pairs"] == complete and c["eligible"] == len(rows)
    assert c["wins"] == {"keep":pairs[1,0],"remove":pairs[0,1],"both_correct":pairs[1,1],"both_wrong":pairs[0,0],"incomplete":len(rows)-complete}
    if complete:
        assert c["remove_minus_keep"] == (pairs[0,1]-pairs[1,0])/complete
        # Construct the fair-coin distribution by integer convolution, rather
        # than reusing the production binomial-coefficient calculation.
        counts = [1]
        for _ in range(pairs[1,0]+pairs[0,1]):
            counts = [a+b for a,b in zip(counts+[0],[0]+counts)]
        p = min(Fraction(1),Fraction(2*sum(counts[:min(pairs[1,0],pairs[0,1])+1]),sum(counts)))
        assert c["exact_discordance_p"] == float(p)
    else:
        p = None
        assert c["remove_minus_keep"] is c["exact_discordance_p"] is None
    lower = sum((r["remove"] if r["remove"] is not None else 0)-(r["keep"] if r["keep"] is not None else 1) for r in rows)
    upper = sum((r["remove"] if r["remove"] is not None else 1)-(r["keep"] if r["keep"] is not None else 0) for r in rows)
    assert report["remove_minus_keep_bounds"] == ([lower/len(rows),upper/len(rows)] if rows else None)
    for field in ("family","level","first_arm"):
        for value,cell in report["by_"+field].items():
            selected = [t for t in manifest["tasks"] if str(t[field]) == value]
            eligible = {r["task_id"] for r in rows} & {t["id"] for t in selected}
            assert cell["planned"] == len(selected) and cell["eligible"] == len(eligible)
            for arm in ("keep","remove"):
                assert cell[arm+"_correct_complete"] == sum(r[arm] == 1 for r in rows if r["task_id"] in eligible and None not in (r["keep"],r["remove"]))
    start,end = (datetime.fromisoformat(events[i]["at"]) for i in (0,-1))
    return {"passed":True,"real_model_calls":0,"received_metadata_checked":len(known),
            "observed_tool_items":0,"paired_rows_checked":len(rows),"exact_p_fraction":str(p) if p is not None else None,
            "collection_wall_seconds":(end-start).total_seconds(),
            "audit_source_sha256":sha256(Path(__file__).read_bytes()).hexdigest(),"paired_rows":rows}


if __name__ == "__main__":
    print(json.dumps(check(),indent=2))
