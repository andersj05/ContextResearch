"""Regenerate the two-bit games, charged log comparisons and regression-coverage audit."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from ..paired_receipts import replay
from . import comparison_replay, pathspec_subtests, progressive, regression_coverage, two_bit


PACKAGE = Path(__file__).resolve().parent
OUT = replay.RESULTS / "two_bit_handoff_2026-11-24" / "evidence.json"


def backend_counts():
    recovery = replay.read(OUT.with_name("backend-recovery.json"))
    if recovery["wheels_sha256"] != pathspec_subtests.WHEELS:
        raise ValueError("Backend wheel bindings changed")
    local = pathspec_subtests.build()
    for field in ("input_bindings", "test_sha256", "original_case"):
        if any(recovery[phase][field] != local[field] for phase in ("without", "with")):
            raise ValueError("Recovery used different source or regression inputs")
    result = {}
    for phase in ("without", "with"):
        table = {}
        for role, run in recovery[phase]["variants"].items():
            if run["production_sha256"] != local["variants"][role]["production_sha256"]:
                raise ValueError("Recovery used different production bytes")
            if phase == "without" and run["events"] != local["variants"][role]["events"]:
                raise ValueError("Isolated standard-library replication differs from the matched control")
            leaf = Counter()
            configurations = Counter()
            identities = set()
            for row in run["events"]:
                context = row["contexts"]
                backend = context[0]["labels"][0]
                spec = context[1]["parameters"]["spec"] if len(context) == 2 else None
                if (backend, spec) in identities:
                    raise ValueError("Duplicate backend/configuration event")
                identities.add((backend, spec))
                (leaf if spec else configurations)[row["status"]] += 1
            table[role] = {"leaf_comparisons": dict(leaf), "enclosing_configurations": dict(configurations)}
        result[phase] = table
    return result


def build():
    controller = comparison_replay.build()
    paths = [PACKAGE / f for f in ("TWO_BIT_PROTOCOL.md", "PREFIX_PROTOCOL.md", "REGRESSION_COVERAGE.md",
                                   "BACKEND_RECOVERY.md", "two_bit.py", "comparison_replay.py", "equality.py",
                                   "progressive.py", "regression_coverage.py", "pathspec_subtests.py",
                                   "two_bit_evidence.py", "literal.py", "archive.py", "timing.py", "finite.py")]
    paths += [replay.OUT / "grade-inputs.json", replay.OUT / "reference-transfer.json",
              OUT.with_name("backend-recovery.json"), PACKAGE.parents[2] / "scripts/record_subtests.py"]
    return {"kind": "zero-error games, archived scoped verdicts and a real upstream regression replay",
            "new_model_calls": 0, "bindings": {p.name: sha256(p.read_bytes()).hexdigest() for p in paths},
            "finite": two_bit.build(), "controller": controller, "prefix": progressive.build(controller),
            "regression_coverage": regression_coverage.build(), "backend_check": backend_counts()}


def verify():
    data = build()
    if data != replay.read(OUT):
        raise ValueError("Two-bit or repair-evidence result differs from its saved evidence")
    return {"two_bit_child_games": sum(x["games"] for x in data["finite"]["pair_graphs"]),
            "two_bit_parent_families": sum(x["families"] for x in data["finite"]["two_cut"]),
            "two_bit_candidate_grades": sum(x["candidates"] for x in data["controller"].values()),
            "progressive_log_cohorts": len(data["prefix"]["summary"]),
            "pathspec_backend_comparisons_per_repair": data["backend_check"]["with"]["reader"]["leaf_comparisons"]["passed"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "check"))
    if parser.parse_args().action == "build":
        replay.save(OUT, build())
    else:
        print(json.dumps(verify()))
