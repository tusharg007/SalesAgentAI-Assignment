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
