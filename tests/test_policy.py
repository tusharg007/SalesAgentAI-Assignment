import json
import unittest
from pathlib import Path

from evals.review import CASES_FILE
from lap_agent.policy import CAP, END, State, step


class PolicyTests(unittest.TestCase):
    def test_cases(self):
        for case in json.loads(CASES_FILE.read_text(encoding="utf8")):
            state = State()
            for turn in case["turns"]:
                with self.subTest(case=case["id"], said=turn["say"]):
                    state, action = step(state, turn["event"])
                    self.assertEqual(action, turn["expect"])
            if state.action in END:
                self.assertEqual(step(state, {"verified": True})[0], state)
            if case["id"] == "cap_yes":
                self.assertEqual(state.facts["amount"], CAP)
            if case["id"] == "correction":
                self.assertEqual(state.facts["property"], "industrial")

    def test_verified_volunteered_failure_before_consent(self):
        state, action = step(State(), {"verified": True, "facts": {"income": "cash"}})
        self.assertEqual(action, "ineligible")
        self.assertTrue(state.verified)

    def test_rate_question_cannot_accept_cap(self):
        s, _ = step(State(), {"verified": True})
        s, action = step(s, {"consent": True, "facts": {"amount": 8_000_000}})
        self.assertEqual(action, "cap")
        s, action = step(s, {"consent": True})  # Generic assent, not a cap event.
        self.assertEqual(action, "cap")
        self.assertEqual(s.facts["amount"], 8_000_000)
        s, action = step(s, {"cap": "yes"})  # Explicit consent to 75 lakh.
        self.assertEqual(action, "ask:property")
        self.assertEqual(s.facts["amount"], CAP)

    def test_incomplete_callback_cannot_close(self):
        s, action = step(State(), {"contact": "busy"})
        self.assertEqual(action, "ask:callback")
        s, action = step(s, {"confirm": True})
        self.assertEqual(action, "ask:callback")
        s, action = step(s, {"callback": "2026-12-18T15:00:00+05:30"})
        self.assertEqual(action, "confirm:callback")
        _, action = step(s, {"confirm": True})
        self.assertEqual(action, "callback_close")


class TranscriptReviewTests(unittest.TestCase):
    def test_checker_entry_points(self):
        import subprocess
        import sys
        import tempfile
        from evals.review import CHECKS

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "review.json"
            cli = [sys.executable, "-B", "-m", "evals.review"]
            subprocess.run(cli + ["--template", str(path)], check=True)
            def check(code):
                result = subprocess.run(cli + ["--report", str(path)], capture_output=True)
                self.assertEqual(result.returncode, code, result.stdout)
            check(1)
            report = json.loads(path.read_text(encoding="utf8"))
            # Ephemeral artificial annotations test the checker itself.
            for run in report["runs"]:
                run.update(provider="test", agent_version="test", session_id=run["id"],
                           reviewer="test", opening="synthetic", mode="provider-text",
                           opening_private=True)
                for turn in run["turns"]:
                    turn.update(heard="test", reply="test", observed_action=turn["expected"],
                                checks=dict.fromkeys(CHECKS, True))
            def save():
                path.write_text(json.dumps(report), encoding="utf8")
            save()
            check(0)
            first = report["runs"][0]["turns"][0]
            first["checks"]["privacy"] = False
            save()
            check(1)
            first["checks"]["privacy"] = True
            report["runs"].pop()
            save()
            check(1)