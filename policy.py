"""Offline reference policy over interpreted events. No external side effects."""
from copy import deepcopy
from dataclasses import dataclass, field
from math import isfinite
from typing import Literal, TypedDict


class Event(TypedDict, total=False):
    contact: Literal["wrong", "voicemail", "stop", "busy", "decline"]
    verified: bool
    consent: bool
    unclear: bool
    callback: str
    confirm: bool
    intent: Literal["fresh", "transfer", "ambiguous"]
    cap: Literal["yes", "no"]
    facts: dict[str, object]


@dataclass
class State:
    verified: bool = False
    willing: bool = False
    facts: dict[str, object] = field(default_factory=dict)
    action: str = "verify"
    callback: str = ""
    retries: int = 0


END = {"private_close", "opt_out", "close", "callback_close", "transfer", "ineligible", "expert"}
FIELDS = ("property", "owner", "originals", "amount", "job", "income", "value", "tenure")
OPTIONS = {"property": {"residential", "commercial", "industrial"},
           "owner": {"sole", "joint"}, "job": {"salaried", "self-employed"}, "income": {"bank"}}
CAP = 7_500_000


def decision(s: State, e: Event) -> str:
    contact = e.get("contact")
    if contact == "stop":
        return "opt_out"
    if contact in {"wrong", "voicemail"}:
        return "private_close"
    if contact == "decline" or e.get("consent") is False:
        return "close"
    if contact == "busy" or s.action in {"ask:callback", "confirm:callback"}:
        if e.get("callback"):
            s.callback = e["callback"]
            return "confirm:callback"
        if s.action == "confirm:callback" and e.get("confirm"):
            return "callback_close"
        if e.get("confirm") is False:
            s.callback = ""
        return "confirm:callback" if s.callback else "ask:callback"
    if not s.verified and not e.get("verified"):
        return "verify"
    first = not s.verified
    s.verified = True
    s.facts.update({k: v for k, v in e.get("facts", {}).items() if k in FIELDS})
    if e.get("intent") == "transfer":
        return "transfer"
    if s.action == "clarify:purpose" and e.get("intent") != "fresh":
        return "close"
    if e.get("intent") == "ambiguous":
        return "clarify:purpose"
    unclear = []
    for k, v in s.facts.items():
        if v is None:
            unclear.append(k)
        elif k in OPTIONS and v not in OPTIONS[k]:
            return "ineligible"
        elif k == "originals" and v is False:
            return "ineligible"
        elif k == "originals" and v is not True:
            unclear.append(k)
        elif k in {"amount", "value", "tenure"}:
            if type(v) not in (float, int) or not isfinite(v) or v <= 0:
                unclear.append(k)
            elif k == "tenure" and not 3 <= v <= 15:
                return "ineligible"
    if first:
        return "offer"
    s.willing |= e.get("consent") is True
    if not s.willing:
        return "offer"
    amount = s.facts.get("amount")
    if "amount" not in unclear and amount is not None and amount > CAP:
        if s.action == "cap" and e.get("cap") == "no":
            return "close"
        if s.action != "cap" or e.get("cap") != "yes" or "amount" in e.get("facts", {}):
            return "cap"
        s.facts["amount"] = CAP
    if unclear:
        return "clarify:" + unclear[0]
    return next(("ask:" + k for k in FIELDS if k not in s.facts), "expert")


def step(state: State, event: Event) -> tuple[State, str]:
    s = deepcopy(state)
    if s.action in END:
        return s, s.action
    if event.get("unclear") and not event.get("contact") and len(event) == 1:
        s.retries += 1
        if s.retries <= 2:
            return s, "repeat"
        s.action = "close"
    else:
        s.action = decision(s, event)
        s.retries = s.retries + 1 if s == state else 0
        if s.retries > 2:
            s.action = "close"
    return s, s.action
