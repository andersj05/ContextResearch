"""Build or verify the two proof checks and two archived-workload replays."""

import argparse
from hashlib import sha256
import json

from . import enumerate_codes, replay, sparse


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def build():
    inputs = replay.OUT / "grade-inputs.json"
    grades = replay.read(inputs)
    bindings = ("PROTOCOL.md", "SPARSE_PROTOCOL.md", "model.py", "enumerate_codes.py", "sparse.py",
                "replay.py", "evidence.py")
    return {
        "kind": "mathematical enumerations and retrospective queries to recorded grades",
        "new_model_calls": 0, "new_grades": 0, "new_timing_trials": 0,
        "implementation_sha256": {name: digest(replay.PACKAGE / name) for name in bindings},
        "grade_inputs_sha256": digest(inputs),
        "prior_offline_summary_sha256": digest(replay.HANDOFF / "summary.json"),
        "finite": enumerate_codes.check(), "earlier_companions": replay.available_companions(),
        "grade_replay": replay.grade_replay(grades), "sparse_round_trips": sparse.audit_small(),
        "sparse_replay": sparse.replay_sparse(grades),
    }


def verify():
    report = build()
    if report != replay.read(replay.OUT / "verification.json"):
        raise ValueError("Recomputed paired-receipt evidence differs from the saved result")
    return {"uniform_ternary_maps": report["finite"]["single_uniform_pair"]["3"]["labeled_maps"],
            "two_pair_parent_maps": report["finite"]["two_pair_parent_maps"],
            "sparse_round_trips": report["sparse_round_trips"],
            "held_out_patches": report["sparse_replay"]["0"]["patches"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "check", "hydrate", "check-raw"))
    action = parser.parse_args().action
    if action == "check":
        print(json.dumps(verify(), indent=2))
    elif action == "build":
        replay.save(replay.OUT / "verification.json", build())
    elif action == "hydrate":
        replay.save(replay.OUT / "grade-inputs.json", replay.extract_grades())
    elif replay.extract_grades() != replay.read(replay.OUT / "grade-inputs.json"):
        raise ValueError("Historical primary grade and compact input disagree")
