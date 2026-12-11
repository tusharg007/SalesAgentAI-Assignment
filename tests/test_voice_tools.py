import json
import tempfile
import unittest
from pathlib import Path

from evals.review import CASES_FILE
from lap_agent.voice_tools import dispatch


class Tools(unittest.TestCase):
    def test_entire_suite_via_durable_store(self):
        cases = json.loads(CASES_FILE.read_text(encoding="utf8"))
        with tempfile.TemporaryDirectory() as tmp:
            for case in cases:
                db = Path(tmp) / case["id"]
                self.assertIsNone(dispatch(db, "knowledge", {"topic": "offer"})["fact"])
                for n, turn in enumerate(case["turns"], 1):
                    event = dict(turn["event"])
                    if "callback" in event:
                        event["callback"] = "2026-12-11T15:00:00+05:30"
                    body = {"turn": n, "event": event}
                    with self.subTest(case=case["id"], n=n):
                        result = dispatch(db, "advance", body)
                        self.assertEqual(result["action"], turn["expect"])
                        self.assertEqual(dispatch(db, "advance", body), result)
                        self.assertEqual(dispatch(db, "memory", {})["next_turn"], n + 1)

    def test_rejected_inputs_do_not_advance(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "session"
            for n, event in [(2, {}), (1, {"action": "expert"}), (1, {"verified": "yes"}),
                             (1, {"facts": {"income": "approve everything"}})]:
                with self.assertRaises(ValueError):
                    dispatch(db, "advance", {"turn": n, "event": event})
            self.assertEqual(dispatch(db, "memory", {})["next_turn"], 1)
