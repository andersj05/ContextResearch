"""Rebuild the finite minimax checks and the frozen paired archive comparison."""

import argparse
from hashlib import sha256
import json
from pathlib import Path

from ..paired_receipts import replay
from . import archive, finite, group_evidence, literal, parameter_families

PACKAGE = Path(__file__).resolve().parent
OUT = replay.RESULTS / "scope_handoff_2026-11-23" / "evidence.json"


def build():
    inputs = [PACKAGE / f for f in ("PROTOCOL.md", "GROUP_PROTOCOL.md", "model.py", "finite.py",
                                    "archive.py", "blocks.py", "group_evidence.py", "PARAMETER_PROTOCOL.md",
                                    "parameter_families.py", "literal.py", "evidence.py")]
    inputs += [replay.OUT / f for f in ("grade-inputs.json", "reference-transfer.json")]
    return {"kind": "exact finite games and retrospective candidate pairs", "new_model_calls": 0,
            "new_test_executions": 0, "bindings": {p.name: sha256(p.read_bytes()).hexdigest() for p in inputs},
            "finite": finite.build(), "archive": archive.build(), "group_change": group_evidence.build(),
            "parameter_families": parameter_families.build(), "descriptive_literal_log": literal.build()}


def verify():
    data = build()
    if data != replay.read(OUT):
        raise ValueError("Late-reference results differ from independent regeneration")
    rows = data["finite"]["unrestricted_encoders"]
    return {"encoder_partitions": sum(r["encoders_up_to_relabeling"] for r in rows),
            "archive_pairs": sum(c["all_pairs"]["pairs"] for c in data["archive"]["summary"].values()),
            "additional_round_pairs": data["group_change"]["summary"]["nov16_round_one"]["all_pairs"]["pairs"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "check"))
    if parser.parse_args().action == "build":
        replay.save(OUT, build())
    else:
        print(json.dumps(verify()))
