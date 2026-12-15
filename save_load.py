"""Cyber Pack: save and load, with a tamper check.

The save file has one value on each line, and the hash of all of them on
the last line:

    server_room          location
    terminal             path
    35                   minutes
    ...
    HASH 3f9a...         the hash of every line above
"""

import os

from security import make_hash
from state import GameState


def join_list(items):
    """Turn a list into one line of text: ["a", "b"] becomes "a,b"."""
    text = ""
    for item in items:
        if text != "":
            text = text + ","
        text = text + str(item)
    return text


def split_list(text):
    """Turn one line of text back into a list: "a,b" becomes ["a", "b"]."""
    if text == "":
        return []
    return text.split(",")


def save_game(state, filename):
    """Save the game: one value on each line, then the hash of them all."""
    lines = [
        state.location,
        state.path,
        str(state.minutes),
        str(state.health),
        str(state.mistakes),
        join_list(state.inventory),
        join_list(state.flags),
        join_list(state.visited),
        "|".join(state.journal),     # Journal entries contain commas, so use "|".
        join_list(state.email_order),
        join_list(state.logins),
        state.intruder,
        state.cipher_word,
        str(state.cipher_shift),
        state.password,
        str(state.valve_target),
    ]
    data = "\n".join(lines)
    with open(filename, "w") as file:
        file.write(data + "\n")
        file.write("HASH " + make_hash(data) + "\n")


def load_game(filename):
    """Return (state, "OK"), or (empty state, reason) if the save can't be trusted."""
    if not os.path.exists(filename):
        return GameState(), "NO_SAVE"

    with open(filename, "r") as file:
        lines = []
        for line in file:
            lines.append(line.strip())

    if len(lines) != 17 or lines[16][:5] != "HASH ":
        return GameState(), "SAVE_DAMAGED"

    # Hash the data again. If someone edited it, the hashes won't match.
    data = "\n".join(lines[:16])
    if make_hash(data) != lines[16][5:]:
        return GameState(), "SAVE_TAMPERED"

    state = GameState()
    try:
        state.location = lines[0]
        state.path = lines[1]
        state.minutes = int(lines[2])
        state.health = int(lines[3])
        state.mistakes = int(lines[4])
        state.inventory = split_list(lines[5])
        state.flags = split_list(lines[6])
        state.visited = split_list(lines[7])
        if lines[8] == "":
            state.journal = []
        else:
            state.journal = lines[8].split("|")
        for number in split_list(lines[9]):
            state.email_order.append(int(number))
        state.logins = split_list(lines[10])
        state.intruder = lines[11]
        state.cipher_word = lines[12]
        state.cipher_shift = int(lines[13])
        state.password = lines[14]
        state.valve_target = int(lines[15])
    except ValueError:      # A number line does not contain a number.
        return GameState(), "SAVE_DAMAGED"
    return state, "OK"
