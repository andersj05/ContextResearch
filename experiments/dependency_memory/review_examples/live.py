"""Use the frozen packets in one-turn native sessions. This command only dispatches text."""
import argparse
from pathlib import Path
import subprocess

from ..handoff_reuse import model_session
from ..repair_check_pilot.intake import ROOT, read, sha
from ..review_editors import live as transport
from ..trace_repair.transport import CLIENT
from .common import OUT, PACKAGE
from .design import schedule


def frozen():
    manifest_path = OUT / "freeze.json"
    name = manifest_path.relative_to(ROOT).as_posix()
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", name], text=True).strip()
    if not commit:
        raise ValueError("The launch freeze has not been committed")
    paths = [manifest_path, OUT / "controls.json", OUT / "observations.json",
             PACKAGE / "PROTOCOL.md", PACKAGE / "live.py", PACKAGE / "design.py", PACKAGE / "common.py",
             PACKAGE / "checks.py", Path(transport.__file__), Path(model_session.__file__)]
    for path in paths:
        original = subprocess.check_output(["git", "show", commit + ":" + path.relative_to(ROOT).as_posix()])
        if path.read_bytes().replace(b"\r\n", b"\n") != original.replace(b"\r\n", b"\n"):
            raise ValueError("Launch dependency differs from freeze: " + path.name)
    manifest = read(manifest_path)
    if manifest["schedule"] != schedule() or len(manifest["schedule"]) != 36:
        raise ValueError("Schedule differs")
    return commit, manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibration", "editors"))
    stage = parser.parse_args().stage
    commit, manifest = frozen()
    exe, info = model_session.client()
    if info != CLIENT:
        raise ValueError("Unqualified client")
    transport.OUT = OUT
    model_session.BASE = "Use the supplied material to edit the requested Python method. Return your submission in the JSON answer string."
    if stage == "calibration":
        transport.episode(exe, info, "calibration", transport.CALIBRATION, commit)
        return
    calibration = read(OUT / "episodes/calibration.json")
    if (calibration.get("status") != "answered" or not transport.valid_usage(calibration.get("usage"))
            or "def advance(" not in calibration.get("answer", "")):
        raise ValueError("Calibration did not qualify")
    tokens = misses = 0
    for row in manifest["schedule"]:
        if tokens >= 225_000 or misses >= 2:
            print("Reached the prespecified resource or availability stop", flush=True)
            break
        key = row["case"] + "-" + row["arm"]
        raw = (OUT / "packets" / (key + ".txt")).read_bytes()
        if len(raw) > 22_000 or sha(raw) != manifest["packets"][key]["sha256"]:
            raise ValueError("The packet differs from the launch freeze")
        record = transport.episode(exe, info, row["id"], raw.decode(), commit)
        if any(s in record.get("error", "") for s in ("unexpected tool", "external information", "routing or provider")):
            raise ValueError("Generation routing or information-access drift")
        complete = record["status"] == "answered" and transport.valid_usage(record.get("usage"))
        misses = 0 if complete else misses + 1
        tokens += (record.get("usage") or {}).get("totalTokens", 0)
    print("Reported editor tokens", tokens, flush=True)


if __name__ == "__main__":
    main()
