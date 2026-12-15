"""Cyber Pack: save and load, with a tamper check."""

import json
import os

from security import make_hash
from state import state_from_dict


def save_game(state, filename):
    """Save the game as JSON, together with a hash of its contents."""
    data = json.dumps(state.to_dict())
    save = {"data": data, "hash": make_hash(data)}
    with open(filename, "w") as file:
        json.dump(save, file, indent=2)


def load_game(filename):
    """Return (state, "OK"), or (None, reason) if the save can't be trusted."""
    if not os.path.exists(filename):
        return None, "NO_SAVE"

    try:
        with open(filename, "r") as file:
            save = json.load(file)
        data = save["data"]
        saved_hash = save["hash"]
    except ValueError:      # The file is not valid JSON.
        return None, "SAVE_DAMAGED"
    except KeyError:        # "data" or "hash" is missing.
        return None, "SAVE_DAMAGED"
    except TypeError:       # The JSON is not a dictionary.
        return None, "SAVE_DAMAGED"

    # Hash the data again. If someone edited it, the hashes won't match.
    if make_hash(data) != saved_hash:
        return None, "SAVE_TAMPERED"

    try:
        state = state_from_dict(json.loads(data))
    except KeyError:
        return None, "SAVE_DAMAGED"
    return state, "OK"
