"""Reconstruct the prespecified grades and token accounting from frozen artifacts."""
from collections import Counter

from ..repair_check_pilot.intake import read, sha
from ..review_editors.live import CALIBRATION, FIELDS, valid_usage
from ..review_transfer.analysis import pairing
from ..review_transfer.design import submission
from ..review_transfer.grades import COUNTS
from ..review_transfer.grid import cells
from ..trace_repair.transport import CLIENT
from .checks import CALLERS, arguments
from .common import ARMS, CASES, OUT, PRIOR, save_once
from .design import SEEDS, packets, schedule


def scores(case, entry, reference):
    scores_by_method = {}
    for key, result in entry["runs"].items():
        mismatches = {}
        for group, observed in result["outputs"].items():
            expected = reference[group]
            mismatches[group] = [i for i, (x, y) in enumerate(zip(observed, expected, strict=True)) if x != y]
        assert mismatches == result["mismatch_indices"]
        assert len(result["revised"]) == COUNTS[case][1]
        public = result["public_status"] == "pass" and result["public_assertions"] == COUNTS[case][0]
        primary = public and not mismatches["primary"]
        scores_by_method[key] = dict(public=public, revised=all(x == "passed" for x in result["revised"].values()),
                                     primary=primary, extension=not mismatches["extension"],
                                     joint=primary and not mismatches["extension"],
                                     comparison_example=0 not in mismatches["examples"],
                                     targeted_example=1 not in mismatches["examples"])
    return scores_by_method


def reconstruct():
    manifest, controls, grades, obs = (read(OUT / (name + ".json")) for name in ("freeze", "controls", "editors", "observations"))
    materials = read(PRIOR / "formatting-methods.json")
    plan = schedule()
    assert manifest["schedule"] == plan and manifest["seeds"] == SEEDS
    cal = read(OUT / "episodes/calibration.json")
    assert cal["status"] == "answered" and valid_usage(cal["usage"]) and cal["prompt_sha256"] == sha(CALIBRATION.encode())
    threads = {cal["thread"]}
    assert cal["client"] == CLIENT and cal["model"]["model"] == "gpt-5.6-luna"
    totals, studies = Counter(), {}
    records = []
    for case in CASES:
        entry = grades[case]
        assert controls[case]["inputs"] == entry["inputs"] == arguments(case)
        assert entry["caller_sha256"] == sha(CALLERS[case].encode())
        for label in ("start", "next"):
            digest = sha(materials[case][label]["method"].encode())
            assert entry["labels"][label] == controls[case]["labels"][label] == digest
            assert entry["runs"][digest] == controls[case]["runs"][digest]
        assert set(entry["runs"]) == set(entry["labels"].values())
        expected = entry["runs"][entry["labels"]["next"]]["outputs"]
        assert expected["primary"] == [value for _, value in cells(case, historical=True)]
        assert expected["examples"] == obs[case]["values"]
        outcomes = scores(case, entry, expected)
        assert outcomes[entry["labels"]["next"]]["joint"]
        assert not outcomes[entry["labels"]["start"]]["primary"]
        texts = packets(case, obs[case])
        arms, binary = {}, {}
        for arm in ARMS:
            key = case + "-" + arm
            raw = texts[arm].encode()
            assert (OUT / "packets" / (key + ".txt")).read_bytes() == raw
            assert manifest["packets"][key] == {"sha256": sha(raw), "bytes": len(raw)}
            counts, usage, times, values = Counter(), Counter(), [], []
            for row in (r for r in plan if r["case"] == case and r["arm"] == arm):
                identity = row["id"]
                ep_path = OUT / "episodes" / (identity + ".json")
                disposition = entry["invalid"].get(identity)
                counts["assigned"] += 1
                if ep_path.exists():
                    ep = read(ep_path)
                    assert ep["thread"] not in threads and ep["id"] == identity and ep["frozen_at"] == cal["frozen_at"]
                    assert ep["prompt_sha256"] == sha(raw) and ep["client"] == CLIENT and ep["model"] == cal["model"]
                    assert ep["model"]["active_mcp"] == ep["model"]["project_instructions"] == ep["model"]["prior_turns"] == 0
                    assert ep["effort"] == "low"
                    threads.add(ep["thread"])
                    counts["attempted"] += 1
                    counts["answered"] += ep["status"] == "answered"
                    if valid_usage(ep.get("usage")):
                        counts["with_usage"] += 1
                        usage.update(ep["usage"])
                    times.append(ep.get("seconds", 0))
                else:
                    assert disposition == "not dispatched"
                verdict = {}
                if disposition is None:
                    assert ep_path.is_file() and ep["status"] == "answered"
                    method = submission(case, ep["answer"], materials[case]["start"]["method"])
                    digest = sha(method.encode())
                    assert digest == entry["labels"][identity]
                    verdict = outcomes[digest]
                    counts["applicable"] += 1
                    counts.update({k: int(v) for k, v in verdict.items()})
                else:
                    assert identity not in entry["labels"]
                values.append(verdict.get("primary", False))
                records.append(dict(id=identity, case=case, arm=arm, block=row["block"], invalid=disposition,
                                    scores=verdict))
            arms[arm] = dict(counts=dict(counts), usage={f: usage[f] for f in FIELDS},
                             summed_editor_seconds=round(sum(times), 4))
            binary[arm] = values
            totals.update(usage)
        studies[case] = {"arms": arms, "targeted_vs_comparison": pairing(binary["targeted"], binary["comparison"]),
                         "targeted_vs_decision_descriptive": pairing(binary["targeted"], binary["decision"])}
    raw_ps = sorted((v["targeted_vs_comparison"]["conditional_two_sided_p"], case) for case, v in studies.items())
    lower = 0
    for idx, (p, case) in enumerate(raw_ps):
        lower = min(1., max(lower, (len(raw_ps) - idx) * p))
        studies[case]["targeted_vs_comparison"]["holm_two_sided_p"] = lower
    assert len(threads) == 1 + sum(v["counts"].get("attempted", 0) for s in studies.values() for v in s["arms"].values())
    assert {p.stem for p in (OUT / "episodes").glob("*.json")} <= {r["id"] for r in plan} | {"calibration"}
    return dict(cases=studies, records=records, editor_usage=dict(totals), calibration_usage=cal["usage"],
                distinct_editors=len(threads)-1, freeze_commit=cal["frozen_at"])


def verify():
    result = reconstruct()
    assert result == read(OUT / "summary.json")
    return result


if __name__ == "__main__":
    result = reconstruct()
    save_once(OUT / "summary.json", result)
    for case, study in result["cases"].items():
        print(case, {arm: v["counts"] for arm, v in study["arms"].items()}, study["targeted_vs_comparison"])
    print("Editor usage", result["editor_usage"])
