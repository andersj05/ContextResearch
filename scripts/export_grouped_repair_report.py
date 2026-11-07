"""Build a plain-language, offline replay page from the frozen October 23 run.

Reads saved records only. Does not import the model runner or execute repairs.
The output is a standalone HTML file that also works without an HTTP server.
"""
import argparse
import ast
from collections import Counter
import difflib
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "experiments/dependency_memory/results/batched_context_2026-10-23"
TEMPLATE = Path(__file__).with_name("templates") / "grouped_repair_report.html"
ARMS = ("serial_full", "batch_full", "batch_slice")
LABELS = ("One at a time · full file", "Together · full file", "Together · selected code")

# Editorial descriptions are separate from the exact requests, replies and scores.
NOTES = {
    1: ("Pack bytes and check a query", "One function put numbers into bytes in the wrong order. Another accepted a query it should reject."),
    2: ("Read packed numbers", "Two functions needed to read the right pieces of a packed message and reject malformed data."),
    3: ("Check a lookup table", "The table checker needed to reject invalid numbers and repeated responses."),
    4: ("Read the set bits", "A function read a binary mask from the wrong end, returning the wrong positions."),
    5: ("Find the smallest unsafe sets", "A set qualifies only when every immediate smaller set is safe. The checker needed to enforce that rule."),
    6: ("Check strategies and assign colors", "These functions check whether one strategy works for an entire set and assign colors under a set of restrictions."),
    7: ("Add two polynomials", "The function needed to add matching coefficients and handle inputs of different lengths."),
    8: ("Calculate a value and trim zeros", "For 7 − 2x at x = −1, the answer is 9. The first one-at-a-time repair returned −9. A public test caught it, and the next reply fixed the order of calculation. The other function removes zeros from the end of a coefficient list."),
    9: ("Multiply and simplify polynomials", "One function should multiply two polynomials. The other divides a polynomial's coefficients by their greatest common factor. Two separate bugs in the same file could be repaired in one request."),
    10: ("Raise a polynomial to a power", "One function handles whole-number powers. The other repeatedly removes a factor of (1 − x) and reports what remains."),
    11: ("Keep records in the requested order", "The request builder reversed a list it should have preserved. Both grouped approaches missed that bug on their first try. The test caught it; a second reply fixed it. Grouping cost more tokens on this job."),
    12: ("Validate a request", "The function needed to reject requests that did not match the specified fields, values and types."),
    13: ("Fit a byte limit and keep chosen fields", "One function checks whether a record fits a byte limit. The other keeps only the fields requested by a small selection rule."),
    14: ("Find field names and validate paths", "One function extracts literal field names from Python code. The other checks that the requested field paths are valid."),
    15: ("Build a request and check its answer", "The request builder needed to preserve the required settings and record order. The answer checker needed to return valid selected keys in sorted order."),
    16: ("Create job names", "The function should accept only a job count of 6 or 12 and return names such as job-00 and job-01."),
    17: ("Describe the allowed answer format", "The function needed to specify an answer with at most two distinct valid job keys."),
    18: ("Read the latest test result and parse JSON", "One function must use the most recent matching test receipt, even when an earlier run passed. The JSON parser must reject duplicate keys and nonstandard number values."),
    19: ("Grade a reported result", "The grader needed to compare an answer against the saved evidence and distinguish wrong answers from malformed ones."),
    20: ("Validate receipts and task requirements", "Two validators needed to reject malformed records and task descriptions before those records could be used as evidence."),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def functions(source):
    lines = source.splitlines()
    return {node.name: "\n".join(lines[node.lineno - 1:node.end_lineno])
            for node in ast.parse(source).body
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def collect():
    manifest = read(RUN / "manifest.json")
    analysis = read(RUN / "collection/analysis.json")
    independent = read(RUN / "collection/independent_audit.json")
    require(independent["passed"], "Saved independent replay did not pass")
    require(manifest["model"] == "gpt-5.6-luna" and manifest["effort"] == "low", "Unexpected model")
    calls = [read(path) for path in sorted((RUN / "collection/calls").glob("*.json"))]
    terminals = [read(path) for path in sorted((RUN / "collection/terminals").glob("*.json"))]
    require(len(calls) == 76 and len(terminals) == 60, "Incomplete frozen run")
    require(len({c["call_id"] for c in calls}) == len(calls), "Duplicate call")
    policies = []
    for arm, label in zip(ARMS, LABELS):
        records = [c for c in calls if c["arm"] == arm]
        require(all(c["status"] == "received" for c in records), "Unknown response")
        total = sum(c["usage"]["input_tokens"] + c["usage"]["output"] for c in records)
        uncached = total - sum(c["usage"]["cached_input"] for c in records)
        require(total == analysis["total_tokens"][arm] == independent["total_tokens"][arm], "Token total mismatch")
        require(uncached == analysis["uncached_input_plus_output"][arm] == independent["uncached_input_plus_output"][arm], "Uncached total mismatch")
        member_count = sum(sum(g["score"] for g in t["member_grades"].values()) for t in terminals if t["arm"] == arm)
        job_count = sum(all(g["score"] == 1 for g in t["member_grades"].values()) for t in terminals if t["arm"] == arm)
        require(member_count == analysis["correct_members"][arm] == 32 and job_count == 20, "Quality mismatch")
        policies.append(dict(id=arm, label=label, calls=len(records), tokens=total,
                             uncached=uncached, retries=sum(c["attempt"] > 1 for c in records),
                             members=member_count, jobs=job_count, usage=analysis["usage"][arm]))
    jobs = []
    for task in sorted(manifest["tasks"], key=lambda t: t["id"]):
        number = int(task["id"].rsplit("-", 1)[1])
        title, description = NOTES[number]
        row = next(row for row in analysis["rows"] if row["job_id"] == task["id"])
        job = dict(id=task["id"], number=number, title=title, description=description,
                   file=task["file"], roots=task["roots"], selection=task["selection"],
                   members=[{k: member[k] for k in ("id", "root", "requirements", "mutation")}
                            for member in task["members"]], policies={}, conditions=row["conditions"])
        for arm in ARMS:
            records = sorted([c for c in calls if c["job_id"] == task["id"] and c["arm"] == arm],
                             key=lambda c: (c["stage"], c["attempt"]))
            require(len(records) == row["conditions"][arm]["admissions"], "Job count mismatch")
            require(sum(c["usage"]["input_tokens"] + c["usage"]["output"] for c in records)
                    == row["conditions"][arm]["tokens"], "Job token mismatch")
            enriched = []
            for call in records:
                request, response = json.loads(call["request"]), json.loads(call["text"])
                before, after = functions(request["source.py"]), functions(response["answer"])
                changes = []
                for name, code in after.items():
                    require(name in call["allowed_names"] and name in before, "Unexpected replacement")
                    diff = list(difflib.unified_diff(before[name].splitlines(), code.splitlines(),
                                                    fromfile="Before", tofile="Model reply", lineterm=""))
                    changes.append(dict(name=name, before=before[name], after=code, diff=diff))
                enriched.append(dict(record=call, changes=changes,
                                     source_bytes=len(request["source.py"].encode("utf-8")),
                                     source_mode="selected" if arm == "batch_slice" and call["attempt"] == 1 else "full"))
            terminal = next(t for t in terminals if t["job_id"] == task["id"] and t["arm"] == arm)
            artifact_wire = json.dumps(terminal["artifact"], ensure_ascii=True, allow_nan=False, separators=(",", ":"))
            require(hashlib.sha256(artifact_wire.encode("utf-8")).hexdigest() == terminal["candidate_sha256"], "Artifact hash mismatch")
            job["policies"][arm] = dict(calls=enriched, terminal=terminal)
        job["has_retry"] = any(c["record"]["attempt"] > 1 for p in job["policies"].values() for c in p["calls"])
        jobs.append(job)
    require(Counter(len(job["roots"]) for job in jobs) == {2: 12, 1: 8}, "Grouping mismatch")
    source_paths = [RUN / "manifest.json", RUN / "collection/analysis.json", RUN / "collection/independent_audit.json",
                    ROOT / "experiments/dependency_memory/batched_context/PROTOCOL.md"]
    source_paths += sorted((RUN / "collection/calls").glob("*.json"))
    source_paths += sorted((RUN / "collection/terminals").glob("*.json"))
    sources = {p.relative_to(ROOT).as_posix(): sha(p) for p in source_paths}
    return dict(model=manifest["model"], effort=manifest["effort"], date="October 23, 2026",
                policies=policies, jobs=jobs, analysis=analysis, independent_audit=independent,
                protocol=(source_paths[3]).read_text(encoding="utf-8"), source_hashes=sources,
                report_checks=dict(exact_calls=76, terminal_artifact_hashes=60, new_model_calls=0,
                                   arithmetic_matches_saved_analysis=True,
                                   note="This page checks saved records and arithmetic. Test execution was performed by the saved independent audit, not by this page."))


def export(output):
    output = Path(output)
    # Regeneration is allowed only in the ignored preview area.
    require(output.resolve().is_relative_to((ROOT / "build").resolve()), "Report output must be under build/")
    data = collect()
    payload = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False).replace("<", "\\u003c").replace("&", "\\u0026")
    script = TEMPLATE.with_suffix(".js").read_text(encoding="utf-8")
    html = TEMPLATE.read_text(encoding="utf-8").replace("<!--REPORT_DATA-->", payload)
    html = html.replace("<!--REPORT_SCRIPT-->", "<script>\n" + script + "\n</script>")
    require("<!--REPORT_DATA-->" not in html and html.count('id="report-data"') == 1, "Template substitution failed")
    embedded = html.split('<script id="report-data" type="application/json">', 1)[1].split("</script>", 1)[0]
    require(json.loads(embedded) == data, "Embedded records differ")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(html, encoding="utf-8", newline="\n")
    return dict(path=str(output.resolve()), bytes=output.stat().st_size, **data["report_checks"])


def serve(output, port):
    """Loopback preview with one allowlisted file and no filesystem browsing."""
    class ReportHandler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass

        def do_GET(self):
            if self.headers.get("Host") not in {f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"}:
                self.send_error(403)
                return
            if self.path.split("?", 1)[0] not in {"/", "/index.html"}:
                self.send_error(404)
                return
            body = Path(output).read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(body)

    with ThreadingHTTPServer(("127.0.0.1", port), ReportHandler) as server:
        print(f"Report: http://127.0.0.1:{server.server_port}", flush=True)
        print("Read-only saved replay. Ctrl+C stops the preview.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "build/grouped-repair-report/index.html")
    parser.add_argument("--serve", action="store_true", help="Preview this one report on localhost")
    parser.add_argument("--port", type=int, default=0, help="Local port; 0 chooses an available port")
    args = parser.parse_args()
    print(json.dumps(export(args.output), indent=2))
    if args.serve:
        serve(args.output, args.port)
