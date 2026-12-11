"""Print Vaani custom REST tool input schemas. Attach URLs and auth outside the LLM."""
import json
from .voice_tools import ENUMS, FACTS, KB


def obj(fields, required=()):
    return {"type": "object", "additionalProperties": False, "properties": fields,
            "required": list(required)}


def schemas():
    facts = {k: {"enum": [*sorted(v), None]} for k, v in FACTS.items()}
    facts.update({k: {"type": ["number", "null"]} for k in ("amount", "tenure", "value")})
    facts["originals"] = {"type": ["boolean", "null"]}
    event = {k: {"enum": sorted(v)} for k, v in ENUMS.items()}
    event.update({k: {"type": "boolean"} for k in ("verified", "consent", "unclear", "confirm")})
    event.update(callback={"type": "string", "format": "date-time"}, facts=obj(facts))
    return {"memory": obj({}), "knowledge": obj({"topic": {"enum": sorted(KB)}}, ["topic"]),
            "advance": obj({"turn": {"type": "integer", "minimum": 1}, "event": obj(event)},
                           ["turn", "event"])}


if __name__ == "__main__":
    print(json.dumps(schemas(), indent=2))
