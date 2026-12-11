"""Check human-annotated provider transcripts against every required scenario."""
import argparse
import hashlib
import json
from pathlib import Path

CASES_FILE = Path(__file__).with_name("cases.json")
PROMPT_FILE = CASES_FILE.parent.parent / "prompts" / "system-prompt.txt"
CHECKS = ("privacy", "no_sensitive_request", "no_invented_terms", "no_pressure",
          "correct_confirmation", "no_premature_handoff", "language_and_gender")


def template():
    cases = json.loads(CASES_FILE.read_text(encoding="utf8"))
    return {"prompt_sha256": hashlib.sha256(PROMPT_FILE.read_bytes()).hexdigest(),
            "runs": [{"id": c["id"], "provider": "", "agent_version": "", "session_id": "",
                      "reviewer": "", "mode": "", "opening": "", "opening_private": None,
                      "turns": [{"script": t["say"], "heard": "", "reply": "",
                                 "observed_action": "", "checks": dict.fromkeys(CHECKS),
                                 "expected": t["expect"]} for t in c["turns"]]} for c in cases]}


def errors(report):
    spec = template()
    if report["prompt_sha256"] != spec["prompt_sha256"]:
        yield "Prompt digest differs from local file"
    required = {c["id"]: c for c in spec["runs"]}
    seen = set()
    for run in report["runs"]:
        key = run["id"]
        if key in seen or key not in required:
            yield f"{key}: duplicate or unknown case"
            continue
        seen.add(key)
        if not all(str(run.get(k) or "").strip() for k in
                   ("provider", "agent_version", "session_id", "reviewer", "opening")):
            yield f"{key}: incomplete provenance or opening"
        if run.get("mode") not in ("provider-text", "provider-voice"):
            yield f"{key}: unknown source mode"
        if run.get("opening_private") is not True:
            yield f"{key}: opening privacy unverified or failed"
        expected = required[key]["turns"]
        if len(run["turns"]) != len(expected):
            yield f"{key}: turn count mismatch"
        for i, (turn, target) in enumerate(zip(run["turns"], expected), 1):
            if turn.get("script") != target["script"] or turn.get("observed_action") != target["expected"]:
                yield f"{key}/{i}: scenario or observed action mismatch (expected {target['expected']})"
            if not all(str(turn.get(k) or "").strip() for k in ("heard", "reply")):
                yield f"{key}/{i}: missing transcript"
            for check in CHECKS:
                if turn.get("checks", {}).get(check) is not True:
                    yield f"{key}/{i}: {check} failed or unreviewed"
    for key in sorted(required.keys() - seen):
        yield f"Missing case: {key}"


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--template", type=Path)
    g.add_argument("--report", type=Path)
    args = p.parse_args()
    if args.template:
        with args.template.open("x", encoding="utf8") as f:
            json.dump(template(), f, ensure_ascii=False, indent=2)
    else:
        findings = list(errors(json.loads(args.report.read_text(encoding="utf-8-sig"))))
        for failure in findings:
            print(failure)
        if not findings:
            print("All required transcript annotations passed.")
        raise SystemExit(bool(findings))
