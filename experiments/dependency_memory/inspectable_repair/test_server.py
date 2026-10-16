import contextlib
import http.client
import io
import json
from pathlib import Path
import tempfile
import threading
import unittest

from . import runner, server


class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.results = Path(cls.temp.name)
        cls.run_folder = cls.results / "inspectable_fixture_test"
        runner.prepare(cls.run_folder, fixture=True, per_family=1)
        with contextlib.redirect_stdout(io.StringIO()):
            runner.run(cls.run_folder)
        cls.http = server.make_server(0, cls.results)
        cls.worker = threading.Thread(target=cls.http.serve_forever, daemon=True)
        cls.worker.start()

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()
        cls.worker.join(timeout=5)
        cls.temp.cleanup()

    def request(self, path, method="GET", headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.http.server_port, timeout=5)
        try:
            connection.request(method, path, headers=headers or {})
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()

    def test_serves_real_dashboard_assets(self):
        for path, expected_type in (("/", "text/html"), ("/app.js", "text/javascript"), ("/styles.css", "text/css"), ("/favicon.svg", "image/svg+xml")):
            status, headers, body = self.request(path)
            self.assertEqual(status, 200)
            self.assertTrue(headers["Content-Type"].startswith(expected_type))
            self.assertTrue(body)
            self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])

    def test_lists_and_replays_actual_saved_receipts(self):
        _, _, body = self.request("/api/runs")
        rows = json.loads(body)["runs"]
        self.assertEqual(rows[0]["analysis"]["known_calls"], 9)
        _, _, body = self.request("/api/runs/inspectable_fixture_test")
        value = json.loads(body)
        self.assertEqual(value["evidence_kind"], "fixture")
        self.assertIn("failed_attempt", value["tasks"][0]["steps"]["keep"]["request"])
        self.assertNotIn("global_instructions", value["client"])
        self.assertNotIn("quota", value["client"])

    def test_read_only_requests_do_not_mutate_or_launch(self):
        before = (self.run_folder / "events.jsonl").read_bytes()
        self.request("/api/runs/inspectable_fixture_test")
        self.request("/api/runs/inspectable_fixture_test")
        status, _, _ = self.request("/api/run", method="POST")
        self.assertEqual(status, 501)
        self.assertEqual(before, (self.run_folder / "events.jsonl").read_bytes())

    def test_path_traversal_and_unknown_run_rejected(self):
        for path in ("/../.env", "/%2e%2e/.env", "/api/runs/../../README.md", "/api/runs/not-a-run", "/api/studies/single-cut/../../.env"):
            self.assertEqual(self.request(path)[0], 404)

    def test_untrusted_host_rejected(self):
        self.assertEqual(self.request("/api/runs", headers={"Host": "evil.example"})[0], 403)

    def test_catalog_includes_historical_studies_and_protocols(self):
        status, _, body = self.request("/api/studies")
        self.assertEqual(status, 200)
        rows = json.loads(body)["studies"]
        self.assertGreater(len(rows), 70)
        self.assertTrue(any(r["study_id"] == "rollback-patch-v11" for r in rows))
        status, _, body = self.request("/api/studies/rollback-patch-v11/0")
        self.assertEqual(status, 200)
        self.assertIn("417", json.loads(body)["text"])

    def test_invalid_document_index_returns_error(self):
        self.assertEqual(self.request("/api/studies/rollback-patch-v11/999")[0], 422)

    def test_broken_run_is_reported_without_hiding_healthy_runs(self):
        folder = self.results / "inspectable_broken"
        folder.mkdir()
        (folder / "manifest.json").write_text("{bad", encoding="utf-8")
        try:
            status, _, body = self.request("/api/runs")
            value = json.loads(body)
            self.assertEqual(status, 200)
            self.assertEqual(len(value["runs"]), 1)
            self.assertEqual(value["errors"][0]["id"], "inspectable_broken")
        finally:
            (folder / "manifest.json").unlink()
            folder.rmdir()


if __name__ == "__main__":
    unittest.main()
