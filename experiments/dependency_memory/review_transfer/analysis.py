"""Reconcile the allocated editors, public inputs, applied methods and temporal grades offline."""
from collections import Counter
from itertools import product

from ..repair_check_pilot.intake import read, save, sha
from ..review_editors.live import FIELDS, valid_usage
from ..trace_repair.transport import CLIENT
from .capture import unpack
from .design import ARMS, CASES, render, schedule, submission
from .frame import OUT
from .reviews import adjudications


def pairing(left, right):
    wins = sum(a > b for a,b in zip(left,right,strict=True))
    losses = sum(a < b for a,b in zip(left,right,strict=True))
    signs = list(product((-1,1),repeat=wins+losses))
    extremes = sum(abs(sum(s)) >= abs(wins-losses) for s in signs)
    return dict(wins=wins,losses=losses,ties=len(left)-wins-losses,
                conditional_two_sided_p=extremes/len(signs))


def screen():
    contracts = read(OUT/"test-contracts.json")
    judgments = adjudications()
    assert judgments == read(OUT/"review-judgments.json")
    assert [r["id"] for r in contracts] == [r["id"] for r in judgments]
    classes, patterns = [], []
    for row in contracts:
        for path, file in row["files"].items():
            for a in file["assertions"]:
                if not a["equivalent_in_parent"]:
                    record = dict(id=row["id"],test=a["test"],path=path,type=a["type"])
                    classes.append(record)
                    if a["pattern"] or a["captured_checks"]:
                        patterns.append(record)
    word = read(OUT/"wording.json")
    counts = {k:{g:sum(v=="passed" for v in record[g]["cases"].values()) for g in ("upstream","type_only")}
              for k,record in word["runs"].items()}
    assert all(len(record[g]["cases"])==2 for record in word["runs"].values() for g in ("upstream","type_only"))
    assert len(unpack(OUT/"test-diffs.json.gz")) == sum(len(r["files"]) for r in contracts)
    return dict(prs=len(judgments),messages=sum(r["n_messages"] for r in judgments),
                eligible_review_prs=[r["id"] for r in judgments if r["eligible"]],
                test_files=sum(len(r["files"]) for r in contracts),class_assertions=classes,
                message_assertions=patterns,wording=counts)


def run():
    manifest = read(OUT/"formatting-freeze.json")
    grades = read(OUT/"formatting-editors.json")
    materials = read(OUT/"formatting-methods.json")
    sources = read(OUT/"formatting-sources.json")
    controls = read(OUT/"formatting-controls.json")
    assert manifest["schedule"] == schedule([case for case in CASES if controls[case]["qualified"]])
    threads = set()
    totals, records = {}, []
    for case in manifest["qualified"]:
        rows = [r for r in manifest["schedule"] if r["case"]==case]
        grade = grades[case]
        assert set(grade["invalid"]) | (set(grade["labels"])-{"start","next"}) == {r["id"] for r in rows}
        assert grade["qualified"] and all(grade["labels"][k]==controls[case]["labels"][k] for k in ("start","next"))
        sums = {}
        blocks = {}
        for arm in ARMS:
            method = materials[case]["start"]["method"]
            raw = render(case,sources[case],method,arm).encode()
            assert (OUT/"packets"/f"{case}-{arm}.txt").read_bytes()==raw
            assert sha(raw)==manifest["packets"][case+"-"+arm]["sha256"]
            counts = Counter()
            usage = Counter()
            seconds = 0.
            passes = []
            for row in sorted((r for r in rows if r["arm"]==arm),key=lambda r:r["block"]):
                key = row["id"]
                counts["assigned"] += 1
                record = dict(id=key, public=False, historical={})
                path = OUT/"episodes"/(key+".json")
                if path.exists():
                    ep = read(path)
                    counts["attempted"] += 1
                    assert ep["thread"] not in threads and ep["prompt_sha256"]==sha(raw) and ep["client"]==CLIENT
                    assert ep["model"]["prior_turns"]==ep["model"]["active_mcp"]==ep["model"]["project_instructions"]==0
                    assert ep["model"]["model"]=="gpt-5.6-luna" and ep["effort"]=="low"
                    threads.add(ep["thread"])
                    if valid_usage(ep.get("usage")):
                        counts["with_usage"] += 1
                        usage.update(ep["usage"])
                    counts["answered"] += ep.get("status")=="answered"
                    seconds += ep.get("seconds",0.)
                if key not in grade["invalid"]:
                    digest = grade["labels"][key]
                    assert sha(submission(case,ep["answer"],method).encode())==digest
                    v = grade["runs"][digest]
                    counts["applicable"] += 1
                    counts["edited"] += digest!=grade["labels"]["start"]
                    record["public"] = v["passed_public"]
                    counts["public"] += record["public"]
                    for target,g in v["historical"].items():
                        ok = all(x=="passed" for x in g["cases"].values())
                        record["historical"][target] = ok
                        counts[target] += ok
                        counts["public_and_"+target] += ok and record["public"]
                records.append(record)
                passes.append(int(record["public"]))
            blocks[arm] = passes
            sums[arm] = dict(counts=dict(counts),tokens={f:usage[f] for f in FIELDS},seconds=round(seconds,4))
        totals[case] = dict(arms=sums,decision_full=pairing(blocks["decision"],blocks["full"]),
                            full_without=pairing(blocks["full"],blocks["without"]))
    cal = read(OUT/"episodes/calibration.json")
    assert cal["thread"] not in threads and valid_usage(cal["usage"])
    return dict(screen=screen(),editors=totals,patches=records,distinct_editor_threads=len(threads),
                calibration_tokens=cal["usage"])


def verify():
    result = run()
    if result != read(OUT/"summary.json"):
        raise ValueError("saved transfer summary differs from the primary records")
    return result


if __name__ == "__main__":
    result = run()
    if (OUT/"summary.json").exists():
        verify()
    else:
        save(OUT/"summary.json",result)
    print({name:{arm:a["counts"] for arm,a in v["arms"].items()} for name,v in result["editors"].items()})
