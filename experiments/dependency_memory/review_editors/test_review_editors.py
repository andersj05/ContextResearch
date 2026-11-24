"""Regression checks for the treatment contrast and terminal reply collection."""
import json
import unittest

from experiments.dependency_memory.repair_check_pilot.intake import read, sha
from experiments.dependency_memory.review_editors.design import ARMS, FINAL, OUT, render, schedule
from experiments.dependency_memory.review_editors.live import receive_reply


class ActorInputs(unittest.TestCase):
    def test_decision_is_present_in_both_current_arms(self):
        public = read(OUT / "public.json")
        current = public["messages"][-1]
        self.assertEqual(current["id"], FINAL)
        latest = max(public["messages"], key=lambda m: (m["published"], m["created"], m["id"]))
        latest_only = render({**public, "messages": [latest]}, "full").encode()
        self.assertEqual(latest_only, (OUT/"decision.txt").read_bytes())
        quote = current["body"].replace("\r\n", "\n").strip()
        for arm in ARMS:
            packet = render(public, arm)
            self.assertEqual(packet.count(quote), int(arm != "without"))
            self.assertEqual(sha(packet.encode()), read(OUT/"freeze.json")["packets"][arm]["sha256"])
        orders = {tuple(r["arm"] for r in schedule() if r["block"] == i) for i in range(1, 9)}
        self.assertEqual(len(orders), 6)


class Recording(unittest.TestCase):
    def test_late_usage_and_commentary_do_not_discard_the_answer(self):
        class Server:
            def rpc(self, _, params):
                self.notifications = [
                    {"method": "item/completed", "params": {"item": {"id": "1", "type": "agentMessage",
                                                                     "phase": "commentary", "text": "working"}}},
                    {"method": "item/completed", "params": {"item": {"id": "2", "type": "agentMessage",
                                                                     "phase": "final_answer",
                                                                     "text": json.dumps({"answer": "UNCHANGED"})}}},
                    {"method": "turn/completed", "params": {"turn": {"id": "t", "status": "completed"}}},
                    {"method": "thread/tokenUsage/updated", "params": {"tokenUsage": {"total": {
                        "inputTokens": 100, "outputTokens": 10, "totalTokens": 110,
                        "cachedInputTokens": 0, "reasoningOutputTokens": 4}}}},
                ]
                return {"turn": {"id": "t"}}
        rec = {}
        receive_reply(Server(), "thread", "prompt", rec)
        self.assertEqual((rec["answer"], rec["usage"]["totalTokens"]), ("UNCHANGED", 110))
        self.assertNotIn("working", str(rec))
