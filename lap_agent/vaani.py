"""Render a synthetic Vaani agent profile, optionally create it in the key owner's account."""
import argparse
import json
import os
import re
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, build_opener, HTTPRedirectHandler

from .voice_tools import KB

ROOT = Path(__file__).resolve().parents[1]


def profile(language, stack=None):
    values = dict(company_name="Aangan Capital", agent_name="Neha", customer_name="Mira",
                  agent_gender="female", language_to_speak={"en": "English", "hi": "Hindi"}[language],
                  current_date="", current_day="", current_time="", conversation_history="",
                  customer_utterance="", additional_context_from_rag="")
    prompt = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m[1]],
                    (ROOT / "prompts" / "system-prompt.txt").read_text(encoding="utf8"))
    senses = {"language": language, "auto_detect": False}
    if stack:
        if stack.keys() - {"ears", "brain", "mouth"}:
            raise ValueError("Stack file accepts ears, brain and mouth only")
        senses.update(stack)
    greeting = ("नमस्ते, मेरा नाम नेहा है। क्या मेरी बात मीरा से हो रही है?"
                if language == "hi" else "Hi, this is Neha. Am I speaking with Mira?")
    return {
        "agent_display_name": f"Aangan LAP sandbox {language}",
        "config": {
            "persona": {
                "agent_gender": "female",
                "identity": {
                    "system_prompt": prompt,
                    "greeting_message": {
                        "agent_message": greeting,
                        "interruptible": True,
                    },
                },
                "senses_capabilities": senses,
            },
            "training": {
                "know_how": {
                    "faq": {
                        "What existing-customer offer is available?": KB["offer"],
                        "Which ownership arrangements are accepted?": KB["ownership"],
                        "What documents are needed?": KB["documents"],
                        "What tenure is available?": KB["tenure"],
                        "How can I get an exact rate?": KB["rates"],
                    },
                },
            },
            "experience": {
                "conversational_experience": {
                    "eagerness_to_speak": "balanced",
                    "bg_noise": {"enabled": False},
                },
                "settings": {
                    "call_settings": {
                        "enable_voicemail_detection": True,
                        "action": "hang_up",
                        "max_call_duration": 3,
                    },
                },
            },
        },
    }


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--language", choices=("en", "hi"), default="en")
    p.add_argument("--stack", type=Path, help="Optional Vaani ears/brain/mouth config JSON")
    p.add_argument("--actions", type=Path, help="Private persona.actions object from your own Vaani sandbox")
    p.add_argument("--create", action="store_true", help="Create an agent using VAANI_API_KEY")
    args = p.parse_args()
    body = profile(args.language, json.loads(args.stack.read_text(encoding="utf8")) if args.stack else {})
    if args.actions:
        if not args.create:
            p.error("Use --actions only with --create so tool credentials cannot enter a preview.")
        body["config"]["persona"]["actions"] = json.loads(args.actions.read_text(encoding="utf8"))
    if not args.create:
        print(json.dumps(body, indent=2))
    else:
        key = os.environ.get("VAANI_API_KEY")
        if not key:
            sys.exit("Set VAANI_API_KEY locally for your own evaluator workspace.")
        req = Request("https://api.vaanivoice.ai/api/create-agent", data=json.dumps(body).encode(),
                      headers={"X-API-Key": key, "Content-Type": "application/json"})
        try:
            with build_opener(NoRedirect()).open(req, timeout=20) as response:
                saved = json.load(response)
            print("Agent ID:", saved["agent_id"])
            for warning in saved.get("warnings", []):
                print("Provider warning:", warning)
        except HTTPError as exc:
            sys.exit(f"Vaani returned HTTP {exc.code}. Inspect your workspace before retrying.")
        except (URLError, TimeoutError, ValueError, KeyError):
            sys.exit("Creation outcome uncertain. Check the agent list before retrying.")
