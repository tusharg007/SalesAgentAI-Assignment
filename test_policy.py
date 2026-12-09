import json
import unittest
from pathlib import Path
from policy import CAP, END, State, step


class PolicyTests(unittest.TestCase):
    def test_cases(self):
        for case in json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf8")):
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

class TranscriptReviewTests(unittest.TestCase):
    def test_checker_entry_points(self):
        import subprocess
        import sys
        import tempfile
        from review import CHECKS

        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "review.json"
            cli = [sys.executable, "-B", str(Path(__file__).with_name("review.py"))]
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