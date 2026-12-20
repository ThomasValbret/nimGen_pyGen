"""Explicit local playtest capture, separate from the causal and persistence paths."""

import json
from pathlib import Path
import re

EVENTS = {"view", "explain", "agenda", "world", "blur", "focus", "end"}
LAYERS = {"individu", "agenda-reference"}


class Capture:
    def __init__(self, path, session_name, condition, profile):
        if not re.fullmatch(r"[a-zA-Z0-9_-]{1,48}", session_name or ""):
            raise ValueError("Un pseudonyme de séance est requis.")
        self.file = Path(path).open("x", encoding="utf-8")
        self.write({"type": "header", "session": session_name, "condition": condition,
                    "profile": profile, "timing": "intervalle de visibilité navigateur",
                    "human_measures": None})

    def write(self, entry):
        self.file.write(json.dumps(entry, ensure_ascii=False, allow_nan=False) + "\n")
        self.file.flush()

    def record(self, payload, world):
        event, view, millis = (payload[key] for key in ("event", "layer", "visible_ms"))
        if event not in EVENTS or view not in LAYERS or type(millis) is not int or not 0 <= millis <= 7_200_000:
            raise ValueError("Événement de séance invalide.")
        self.write({"type": event, "layer": view, "visible_ms": millis,
                    "tick": world["tick"], "revision": world["revision"]})

    def action(self, outcome, payload, before, fact=None):
        value = payload.get("value")
        if payload.get("kind") == "reserve" and isinstance(value, list):
            value = value[0] if value else None
        self.write({"type": "attempt", "kind": payload.get("kind"), "option": value,
                    "layer": "agenda-reference" if payload.get("kind") == "reserve" else "individu",
                    "outcome": outcome, "tick": before["tick"], "revision": before["revision"],
                    "result_tick": fact["tick_after"] if fact else None,
                    "actor_receipt_ids": fact["actor_receipt_ids"] if fact else []})
