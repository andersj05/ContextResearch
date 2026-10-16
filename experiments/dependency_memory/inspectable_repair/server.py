"""Read-only localhost dashboard; no model launch or arbitrary filesystem API."""
import csv
from functools import partial
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit

from . import runner

ASSETS = Path(__file__).with_name("web")
RESULTS = runner.ROOT / "experiments" / "dependency_memory" / "results"


def library(root=runner.ROOT):
    with (root / "experiments" / "registry.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def run_paths(results=RESULTS):
    return {p.parent.name: p.parent for p in results.glob("*/manifest.json")
            if p.parent.name.startswith("inspectable_") and p.parent.resolve().is_relative_to(results.resolve())}


def read_report(root, study, index):
    allowed = study["entry_points"].split(";") + study["protocol_paths"].split(";")
    allowed = list(dict.fromkeys(p for p in allowed if p))
    if not 0 <= index < len(allowed):
        raise ValueError("Unknown document")
    path = (root / allowed[index]).resolve()
    if not path.is_relative_to(root.resolve()) or path.suffix.lower() not in {".md", ".json", ".csv", ".txt"} or path.stat().st_size > 2_000_000:
        raise ValueError("Document is not available in this viewer")
    return {"path": allowed[index], "text": path.read_text(encoding="utf-8"), "documents": allowed}


class Handler(BaseHTTPRequestHandler):
    def __init__(self, *args, results=RESULTS, root=runner.ROOT, **kwargs):
        self.results, self.root = Path(results), Path(root)
        super().__init__(*args, **kwargs)

    def log_message(self, *_):
        pass

    def send(self, status, body, content_type="application/json; charset=utf-8"):
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False, allow_nan=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        # Prevent DNS rebinding; do not expose local research to an arbitrary host.
        port = self.server.server_port
        if self.headers.get("Host") not in {f"127.0.0.1:{port}", f"localhost:{port}"}:
            return self.send(403, {"error": "Local requests only"})
        path = unquote(urlsplit(self.path).path)
        try:
            if path == "/api/runs":
                rows, errors = [], []
                for identity, folder in run_paths(self.results).items():
                    try:
                        data = runner.view(folder)
                        rows.append({k: data[k] for k in ("id", "title", "model", "effort", "created_utc", "evidence_kind", "status", "analysis")})
                    except (ValueError, OSError, KeyError):
                        errors.append({"id": identity, "error": "Run could not be read; original files are unchanged."})
                rows.sort(key=lambda r: (r["evidence_kind"] == "model", r["created_utc"]), reverse=True)
                return self.send(200, {"runs": rows, "errors": errors})
            if path.startswith("/api/runs/"):
                identity = path.removeprefix("/api/runs/")
                folder = run_paths(self.results).get(identity)
                if folder is None:
                    return self.send(404, {"error": "Unknown run"})
                return self.send(200, runner.view(folder))
            if path == "/api/studies":
                return self.send(200, {"studies": library(self.root)})
            if path.startswith("/api/studies/"):
                pieces = path.removeprefix("/api/studies/").split("/")
                if len(pieces) != 2 or not pieces[1].isdigit():
                    return self.send(404, {"error": "Unknown study document"})
                study = next((s for s in library(self.root) if s["study_id"] == pieces[0]), None)
                if not study:
                    return self.send(404, {"error": "Unknown study"})
                return self.send(200, read_report(self.root, study, int(pieces[1])))
            assets = {"/": ("index.html", "text/html; charset=utf-8"),
                      "/app.js": ("app.js", "text/javascript; charset=utf-8"),
                      "/styles.css": ("styles.css", "text/css; charset=utf-8"),
                      "/favicon.svg": ("favicon.svg", "image/svg+xml")}
            if path in assets:
                name, mime = assets[path]
                return self.send(200, (ASSETS / name).read_bytes(), mime)
            self.send(404, {"error": "Not found"})
        except (ValueError, KeyError, OSError):
            self.send(422, {"error": "Saved data could not be read. Check the original run files; no data was changed."})


def make_server(port=8765, results=RESULTS, root=runner.ROOT):
    return ThreadingHTTPServer(("127.0.0.1", port), partial(Handler, results=results, root=root))


def serve(port=8765):
    with make_server(port) as server:
        print(f"Context Lab: http://127.0.0.1:{server.server_port}", flush=True)
        print("Read-only recorded replay. Ctrl+C stops the server.", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
