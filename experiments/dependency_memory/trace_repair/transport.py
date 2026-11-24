"""Dispatch already prepared text packets. This process never executes repository code."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import time

from ..handoff_reuse import model_session
from ..repair_check_pilot.intake import read, save, sha
from .frame import OUT

CLIENT = {"version": "codex-cli 0.169.1", "sha256": "f76f94d08b0793bfa129ae62c09341ee32ae96d57e69968ae6b8d7c71a20d8c4"}
STRING = {"type": "string"}
INTEGER = {"type": "integer"}


def schema(fields):
    return {"type": "object", "properties": fields, "required": list(fields), "additionalProperties": False}


WRITER = schema({"check": STRING, "expected": STRING})
ACTION = schema({"op": {"type": "string", "enum": ["search", "read", "edit", "rerun", "test", "finish"]},
                 "path": STRING, "query": STRING, "start": INTEGER, "end": INTEGER, "text": STRING})
EDITOR = schema({"note": STRING, "actions": {"type": "array", "items": ACTION}})
WRITER_PROMPT = """Write one small Python assertion for the original issue below. Use only its public description.
Exercise the reported in-memory behavior with the public package API on a concrete input. Include all necessary imports.
An assertion must actually check the requested result. If the original operation should succeed, call it and check its
result or an explicitly described property. For an expected public exception use a simple try/except and an assertion.
Do not use files, processes, network, private attributes, broad exception suppression, timing tricks or source inspection.
Output an empty check if the report does not specify a safe executable expectation. Do not suggest a repair.
"""


def now():
    return datetime.now(timezone.utc).isoformat()


def prepare(kind, identity, prompt):
    data = {"identity": identity, "kind": kind, "prompt": prompt, "sha256": sha(prompt.encode())}
    path = OUT / "packets" / kind / f"{identity}.json"
    if path.exists():
        if data != read(path):
            raise ValueError(f"Previously prepared packet changed: {identity}")
    else:
        save(path, data)


def dispatch(kind, batch):
    from . import frame
    exe, client = model_session.client()
    if client != CLIENT:
        raise ValueError("Pinned client differs")
    model_session.BASE = "Use the supplied public material and the specified answer format to perform this programming task."
    model_session.SCHEMA = WRITER if kind == "writer" else EDITOR
    if kind == "edit":
        manifest = read(OUT / "launch.json")
        for rel, digest in manifest["implementation"].items():
            if sha((frame.intake.ROOT / rel).read_bytes()) != digest:
                raise ValueError(f"Launch implementation changed: {rel}")
    packet_dir = OUT / "packets" / kind
    receipt_dir = OUT / "episodes" / kind
    receipt_dir.mkdir(exist_ok=True, parents=True)
    identities = read(batch)
    if len(identities) != len(set(identities)):
        raise ValueError("Duplicate identity in dispatch queue")

    def one(identity):
        if not identity.replace("-", "").replace("_", "").isalnum():
            raise ValueError("Unexpected identity")
        receipt = receipt_dir / f"{identity}.json"
        if receipt.exists():
            return
        packet = read(packet_dir / f"{identity}.json")
        prompt = packet["prompt"]
        if (packet["kind"] != kind or packet["identity"] != identity or sha(prompt.encode()) != packet["sha256"]
                or len(prompt.encode()) > 36000):
            raise ValueError(f"Invalid public packet: {identity}")
        start = time.monotonic()
        with model_session.session(exe) as (server, thread, metadata):
            record = {"identity": identity, "status": "admitted", "model": metadata, "client": client,
                      "thread": thread, "prompt_sha256": packet["sha256"], "utc": now()}
            with receipt.open("x", encoding="utf-8") as handle:
                json.dump(record, handle)
            called = time.monotonic()
            try:
                reply = model_session.generate(server, thread, prompt)
                record.update(usage=reply["usage"], turn=reply["turn_id"], answer=json.loads(reply["text"]),
                              status="answered")
            except Exception as error:
                record.update(status="unavailable", error=f"{type(error).__name__}: {error}"[:180])
            record.update(seconds=round(time.monotonic() - start, 6), generation_seconds=round(time.monotonic() - called, 6))
            save(receipt, record)
        print(identity, record["status"], flush=True)
    groups = {}
    for identity in identities:
        pair = identity.rsplit("-", 2)[0] if kind == "edit" else identity
        groups.setdefault(pair, []).append(identity)
    def run_pair(group):
        for identity in group:
            one(identity)
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(run_pair, groups.values()))


if __name__ == "__main__":
    from pathlib import Path
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("kind", choices=["writer", "edit"])
    p.add_argument("batch", type=Path)
    args = p.parse_args()
    dispatch(args.kind, args.batch)
