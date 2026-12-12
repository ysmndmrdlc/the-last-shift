"""Cyber Pack: save and load, with a tamper check."""

import json

from engine.state import GameState
from security.security import sign


def save_game(state, path, key):
    """Save the game as JSON next to a signature of its contents."""
    data = json.dumps(vars(state))
    path.write_text(json.dumps({"data": data, "signature": sign(key, data)}, indent=2))


def load_game(path, key):
    """Return (state, "OK"), or (None, reason) if the save can't be trusted."""
    if not path.exists():
        return None, "NO_SAVE"
    try:
        save = json.loads(path.read_text())
        if save["signature"] != sign(key, save["data"]):
            return None, "SAVE_TAMPERED"
        state = GameState()
        vars(state).update(json.loads(save["data"]))
        return state, "OK"
    except (ValueError, KeyError, TypeError, AttributeError):
        return None, "SAVE_DAMAGED"
