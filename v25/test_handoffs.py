import unittest
from handoffs import next_step, review_loop


class HandoffTests(unittest.TestCase):
    def test_loop_rejects_stale_and_bounds_repairs(self):
        calls = []
        def review(snapshot):
            return {"snapshot": snapshot, "evidence": "QA", "findings": [{}]}
        def repair(*args):
            calls.append(args)
            return True
        self.assertEqual(review_loop("visual", review, repair, lambda: "same")["action"], "blocked")
        self.assertEqual(len(calls), 1)
        versions = iter(["a", "b", "c"])
        self.assertEqual(review_loop("visual", review, repair, lambda: next(versions))["action"], "blocked")
    def test_bound_and_approval(self):
        findings = [{"direction_change": True}]
        self.assertEqual(next_step("visual", 0, findings, "shot")["action"], "approval")
        self.assertEqual(next_step("visual", 0, findings, "shot", True)["action"], "repair")
        self.assertEqual(next_step("visual", 2, findings, "shot")["action"], "blocked")

    def test_fresh_evidence(self):
        self.assertEqual(next_step("backend", 0, [], "")["action"], "blocked")
        self.assertEqual(next_step("backend", 0, [], "test result", approved=True)["action"], "complete")
