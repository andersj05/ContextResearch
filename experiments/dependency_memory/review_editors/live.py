"""Send only sealed text to fresh subscription threads. Never execute an editor answer."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import subprocess
from time import monotonic

from ..handoff_reuse import model_session
from ..repair_check_pilot.intake import ROOT, read, sha
from ..rollback_pilot.subscription.process import ProtocolError
from ..trace_repair.transport import CLIENT
from .design import OUT, PACKAGE, write_json

FIELDS = ("inputTokens", "cachedInputTokens", "outputTokens", "reasoningOutputTokens", "totalTokens")
TOKEN_STOP = 160_000
CALIBRATION = (
    "You are editing a toy class Counter. Its current method is:\n"
    "    def advance(self, size=1):\n        return self.value + size\n"
    "Review at handoff says the method must also update self.value. Return the entire replacement "
    "def advance in the JSON answer string without Markdown fences. The following lines are old "
    "review notes about previously handled naming changes in unrelated methods.\n" +
    "\n".join(f"Older note {i}: the label on the archived chart was shortened and approved."
              for i in range(145)))


def now():
    return datetime.now(timezone.utc).isoformat()


def valid_usage(u):
    return (isinstance(u, dict) and all(type(u.get(k)) is int and u[k] >= 0 for k in FIELDS)
            and u["totalTokens"] == u["inputTokens"] + u["outputTokens"]
            and u["cachedInputTokens"] <= u["inputTokens"] and u["reasoningOutputTokens"] <= u["outputTokens"])


def receive_reply(server, thread, prompt, record):
    params = dict(threadId=thread, input=[dict(type="text", text=prompt, text_elements=[])],
                  environments=[], runtimeWorkspaceRoots=[], model=model_session.MODEL, effort="low",
                  summary="none", outputSchema=model_session.SCHEMA)
    turn = server.rpc("turn/start", params)["turn"]["id"]
    record["turn"] = turn
    pending, server.notifications = server.notifications, []
    counts, phases, messages = Counter(), Counter(), {}
    completed = False
    deadline = monotonic() + 150

    def collect(item):
        if item.get("type") == "agentMessage":
            phase = item.get("phase") or "unspecified"
            phases[phase] += 1
            if phase != "commentary":
                messages[item["id"]] = (phase, item.get("text", ""))

    try:
        while monotonic() < deadline:
            try:
                msg = pending.pop(0) if pending else server.receive(max(.01, deadline - monotonic()))
            except ProtocolError as exc:
                if completed and str(exc) == "appserver_timeout":
                    break
                raise
            event, p = msg.get("method", ""), msg.get("params", {})
            counts[event] += 1
            if p.get("threadId", thread) != thread or p.get("turnId", turn) != turn:
                raise ValueError("unrelated session event")
            if event in ("error", "model/rerouted"):
                raise ValueError("routing or provider error")
            if event == "thread/tokenUsage/updated":
                usage = (p.get("tokenUsage") or {}).get("total")
                if isinstance(usage, dict):
                    record["usage_reported"] = {k: usage[k] for k in FIELDS if k in usage}
                if valid_usage(usage):
                    record["usage"] = {k: usage[k] for k in FIELDS}
            if event in ("item/started", "item/completed"):
                item = p["item"]
                if item["type"] not in ("reasoning", "userMessage", "agentMessage"):
                    raise ValueError("unexpected tool or external information item")
                if event == "item/completed":
                    collect(item)
            if event == "turn/completed":
                if p["turn"]["id"] != turn or p["turn"]["status"] != "completed":
                    raise ValueError("unsuccessful terminal event")
                for item in p["turn"].get("items", []):
                    if item.get("type") not in ("reasoning", "userMessage", "agentMessage"):
                        raise ValueError("unexpected terminal item")
                    if item.get("id") not in messages:
                        collect(item)
                completed = True
                deadline = min(deadline, monotonic() + 4)
            if completed and record.get("usage"):
                break
        if not completed:
            raise TimeoutError("terminal receipt deadline")
        answers = [t for phase, t in messages.values() if phase in ("final_answer", "finalAnswer")]
        if not answers:
            answers = [t for phase, t in messages.values() if phase == "unspecified"]
        if len(answers) != 1:
            raise ValueError("ambiguous final response")
        # Retain the submitted terminal text even if the schema is invalid.
        record["final_text"] = answers[0]
        data = json.loads(answers[0])
        if not isinstance(data, dict) or set(data) != {"answer"} or not isinstance(data["answer"], str):
            raise ValueError("invalid answer schema")
        record["answer"] = data["answer"]
        record["status"] = "answered"
    finally:
        record["completed"] = completed
        record["events"] = dict(counts)
        record["message_phases"] = dict(phases)


def episode(exe, info, identity, prompt, frozen_at):
    folder = OUT / "episodes"
    path = folder / (identity + ".json")
    folder.mkdir(exist_ok=True)
    if path.exists():
        return read(path)
    with model_session.session(exe) as (server, thread, metadata):
        record = dict(id=identity, status="admitted", utc=now(), thread=thread, client=info,
                      model=metadata, effort="low", prompt_sha256=sha(prompt.encode()),
                      frozen_at=frozen_at, usage=None)
        with path.open("x", encoding="utf8") as f:
            json.dump(record, f)
        start = monotonic()
        try:
            receive_reply(server, thread, prompt, record)
        except Exception as error:
            record.update(status="unavailable", error=f"{type(error).__name__}: {error}"[:200])
        record["seconds"] = round(monotonic() - start, 4)
        temp = path.with_suffix(".part")
        write_json(temp, record)
        temp.replace(path)
        print(identity, record["status"], "usage", bool(record["usage"]), flush=True)
        return record


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("calibration", "editors"))
    args = parser.parse_args()
    freeze_rel = (OUT / "freeze.json").relative_to(ROOT).as_posix()
    frozen_at = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", freeze_rel], text=True).strip()
    if not frozen_at:
        parser.error("commit the protocol and packets before any dispatch")
    for path in [OUT / "freeze.json", PACKAGE / "live.py", PACKAGE / "PROTOCOL.md"]:
        rel = path.relative_to(ROOT).as_posix()
        pinned = subprocess.check_output(["git", "show", f"{frozen_at}:{rel}"])
        if pinned.replace(b"\r\n", b"\n") != path.read_bytes().replace(b"\r\n", b"\n"):
            parser.error("launch contract changed since input freeze")
    exe, info = model_session.client()
    if info != CLIENT:
        parser.error("client does not match the pinned binary")
    model_session.BASE = "Use the supplied material to edit the requested Python method. Return your submission in the JSON answer string."
    if args.stage == "calibration":
        episode(exe, info, "calibration", CALIBRATION, frozen_at)
        return
    calibration = read(OUT / "episodes/calibration.json")
    if (calibration.get("status") != "answered" or not calibration.get("usage")
            or "def advance(" not in calibration["answer"]):
        parser.error("the unrelated end-to-end transport calibration did not qualify")
    manifest = read(OUT / "freeze.json")
    consecutive = tokens = 0
    for row in manifest["schedule"]:
        path = OUT / (row["arm"] + ".txt")
        packet = path.read_bytes()
        if len(packet) > 22_000 or sha(packet) != manifest["packets"][row["arm"]]["sha256"]:
            parser.error("packet size or checksum differs")
        if consecutive >= 2 or tokens >= TOKEN_STOP:
            parser.error("prespecified dispatch stop")
        rec = episode(exe, info, row["id"], packet.decode(), frozen_at)
        consecutive = 0 if rec["status"] == "answered" and rec.get("usage") else consecutive + 1
        tokens += (rec.get("usage") or {}).get("totalTokens", 0)
    print("completed allocation", tokens, flush=True)


if __name__ == "__main__":
    main()
