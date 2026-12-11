"""One synthetic call per server instance. Durable, ordered, idempotent tool results."""
import hmac
import json
import os
import sqlite3
from contextlib import closing
from dataclasses import asdict
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from math import isfinite
from pathlib import Path

from .policy import END, State, step

KB = {
    "offer": "Existing customers may request up to 75 lakh rupees, subject to verification.",
    "ownership": "Both sole and joint ownership are accepted for this offer.",
    "documents": "Original property documents must be available for verification.",
    "tenure": "The repayment period is three to fifteen years inclusive.",
    "rates": "A senior loan expert can discuss exact rates after preliminary qualification.",
}
ENUMS = {"contact": {"wrong", "voicemail", "stop", "busy", "decline"},
         "intent": {"fresh", "transfer", "ambiguous"}, "cap": {"yes", "no"}}
FACTS = {"property": {"residential", "commercial", "industrial", "agricultural", "other"},
         "owner": {"sole", "joint", "none"}, "job": {"salaried", "self-employed", "other"},
         "income": {"bank", "cash"}}


def validate(event):
    flags = {"verified", "consent", "confirm", "unclear"}
    if not isinstance(event, dict) or event.keys() - (flags | ENUMS.keys() | {"callback", "facts"}):
        raise ValueError("unknown event field")
    for key, value in event.items():
        if key in flags and type(value) is not bool:
            raise ValueError(key)
        if key in ENUMS and (type(value) is not str or value not in ENUMS[key]):
            raise ValueError(key)
        if key == "callback":
            instant = datetime.fromisoformat(value)
            if instant.utcoffset() is None:
                raise ValueError("callback needs timezone")
    facts = event.get("facts", {})
    if not isinstance(facts, dict) or facts.keys() - (FACTS.keys() | {"amount", "tenure", "value", "originals"}):
        raise ValueError("invalid facts")
    for key, value in facts.items():
        if value is None:
            continue
        if key in FACTS:
            if type(value) is not str or value not in FACTS[key]:
                raise ValueError(key)
        elif key == "originals":
            if type(value) is not bool:
                raise ValueError(key)
        elif type(value) not in (int, float) or not isfinite(value):
            raise ValueError(key)


def dispatch(db_path, operation, data):
    with closing(sqlite3.connect(db_path, timeout=4)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS turns (n INTEGER PRIMARY KEY, event TEXT, state TEXT, action TEXT)")
        db.execute("BEGIN IMMEDIATE")
        row = db.execute("SELECT n,state FROM turns ORDER BY n DESC LIMIT 1").fetchone()
        number, state = (row[0], State(**json.loads(row[1]))) if row else (0, State())
        if operation == "memory" and data == {}:
            return {"next_turn": number + 1, **asdict(state)}
        if operation == "knowledge" and set(data) == {"topic"}:
            return {"fact": KB.get(data["topic"]) if state.verified and state.action not in END else None}
        if operation != "advance" or set(data) != {"turn", "event"} or type(data["turn"]) is not int:
            raise ValueError("invalid request")
        n, event = data["turn"], data["event"]
        validate(event)
        payload = json.dumps(event, sort_keys=True)
        prior = db.execute("SELECT event,action FROM turns WHERE n=?", (n,)).fetchone()
        if prior and prior[0] == payload:
            return {"turn": n, "action": prior[1]}
        if n != number + 1 or state.action in END:
            raise ValueError("turn conflict or session closed")
        state, action = step(state, event)
        db.execute("INSERT INTO turns VALUES(?,?,?,?)", (n, payload, json.dumps(asdict(state)), action))
        return {"turn": n, "action": action}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        if not hmac.compare_digest(self.headers.get("Authorization", ""), "Bearer " + self.server.secret):
            self.send_error(403)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 8192:
                raise ValueError("body size")
            result = dispatch(self.server.database, self.path.removeprefix("/"), json.loads(self.rfile.read(length)))
            body = json.dumps(result).encode()
        except (ValueError, KeyError, TypeError, OverflowError, AttributeError):
            self.send_error(400, "Invalid input or turn conflict")
            return
        except sqlite3.Error:
            self.send_error(503, "Storage unavailable")
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("database", type=Path)
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    secret = os.environ.get("LAP_TOOL_SECRET", "")
    if len(secret) < 32 or not secret.isascii():
        parser.error("Set a random ASCII LAP_TOOL_SECRET of at least 32 characters")
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        server.secret, server.database = secret, args.database
        server.serve_forever()
