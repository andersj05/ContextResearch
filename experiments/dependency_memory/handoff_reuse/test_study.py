from collections import Counter
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import cases, rule, study, worker


class HandoffContracts(unittest.TestCase):
    def test_same_displayed_revision_rejects_modified_source(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            source = root / "library.py"
            source.write_bytes(b"value=1\n")
            cmd = ["literal", 5, 0]
            cfg = dict(project="fixture", offset=11, version="same")
            path = root / "receipt.json"
            path.write_bytes(worker.encode(dict(config=cfg, tree=worker.tree_id(root),
                                                entries={worker.key(cmd): ["returned", 1]})))
            self.assertEqual(worker.consume(cfg, root, [cmd], path)["hits"], [True])
            source.write_bytes(b"value=2\n")
            with patch.object(cases, "library", return_value=None), patch.object(cases, "observe", return_value=["returned", 2]):
                actual = worker.consume(cfg, root, [cmd], path)
            self.assertEqual((actual["hits"], actual["answers"]), ([False], [["returned", 2]]))

    def test_balanced_order_within_every_repository_workload(self):
        counts = Counter((b["project"],b["workload"],position,arm)
                         for b in study.schedule() for position,arm in enumerate(b["order"]))
        self.assertEqual(len(study.schedule()),126)
        self.assertEqual(set(counts.values()),{2})

    def test_gate_and_command_identity(self):
        self.assertFalse(rule.retain(1_999_999))
        self.assertTrue(rule.retain(2_000_000))
        for p in cases.OPS:
            old = set(map(worker.key, cases.commands(p)))
            new = set(map(worker.key, cases.request(p, "new-arguments")))
            self.assertFalse(old & new)
            self.assertEqual(len(old & set(map(worker.key,cases.request(p,"partial")))),3)

    def test_source_fingerprint_includes_relative_names(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            (p/"one.py").write_bytes(b"x")
            first = worker.tree_id(p)
            (p/"one.py").rename(p/"two.py")
            self.assertNotEqual(first,worker.tree_id(p))
