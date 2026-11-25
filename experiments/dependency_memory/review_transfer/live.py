"""Dispatch the frozen formatting handoffs using the audited text-only subscription transport."""
import argparse
from pathlib import Path
import subprocess

from ..handoff_reuse import model_session
from ..repair_check_pilot.intake import ROOT, read, sha
from ..review_editors import live as transport
from ..trace_repair.transport import CLIENT
from .frame import OUT, PACKAGE


def verify_freeze():
    manifest = OUT/"formatting-freeze.json"
    launch_record = OUT/"transport-qualification.json"
    rel = launch_record.relative_to(ROOT).as_posix()
    commit = subprocess.check_output(["git","log","-1","--format=%H","--",rel],text=True).strip()
    if not commit:
        raise ValueError("packet allocation must already be committed")
    freeze = read(launch_record)["assignment_commit"]
    original = subprocess.check_output(["git","show",freeze+":"+manifest.relative_to(ROOT).as_posix()])
    if original.replace(b"\r\n",b"\n") != manifest.read_bytes().replace(b"\r\n",b"\n"):
        raise ValueError("allocation differs from the original predispatch freeze")
    for path in (manifest, launch_record, PACKAGE/"live.py", PACKAGE/"design.py", PACKAGE/"grades.py", PACKAGE/"FORMATTING.md",
                 OUT/"formatting-sources.json", OUT/"formatting-methods.json", OUT/"formatting-controls.json",
                 transport.__file__, model_session.__file__):
        path = Path(path)
        frozen = subprocess.check_output(["git","show",commit+":"+path.relative_to(ROOT).as_posix()])
        if frozen.replace(b"\r\n",b"\n") != path.read_bytes().replace(b"\r\n",b"\n"):
            raise ValueError(f"frozen launch dependency changed: {path.name}")
    return commit, read(manifest)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",choices=("calibration","editors"))
    args = p.parse_args()
    commit, manifest = verify_freeze()
    if not manifest["schedule"] or len(manifest["schedule"]) > 36:
        raise ValueError("invalid planned allocation")
    exe, info = model_session.client()
    if info != CLIENT:
        raise ValueError("native subscription client revision changed")
    transport.OUT = OUT
    model_session.BASE = "Use the supplied material to edit the requested Python method. Return your submission in the JSON answer string."
    if args.stage == "calibration":
        transport.episode(exe,info,"calibration",transport.CALIBRATION,commit)
        return
    calibration = read(OUT/"episodes/calibration.json")
    if (calibration["status"] != "answered" or not transport.valid_usage(calibration["usage"])
            or "def advance(" not in calibration["answer"]):
        raise ValueError("transport calibration did not qualify")
    tokens = misses = 0
    for row in manifest["schedule"]:
        key = row["case"]+"-"+row["arm"]
        raw = (OUT/"packets"/(key+".txt")).read_bytes()
        if len(raw) > 22_000 or sha(raw) != manifest["packets"][key]["sha256"]:
            raise ValueError("sealed actor packet differs")
        if misses >= 2 or tokens >= 260_000:
            print("prespecified stop",row["id"],misses,tokens)
            break
        rec = transport.episode(exe,info,row["id"],raw.decode(),commit)
        misses = 0 if rec["status"]=="answered" and transport.valid_usage(rec.get("usage")) else misses+1
        tokens += (rec.get("usage") or {}).get("totalTokens",0)
    print("reported editor tokens",tokens,flush=True)


if __name__ == "__main__":
    main()
