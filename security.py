"""Cyber Pack: input validation, hashing and the audit log."""

import hashlib
import os
import datetime

# Mixed into every hash. Someone who edits a file without knowing this word
# cannot make a matching hash.
SECRET = "hollow-creek-1961"


def make_hash(text):
    """Return the SHA-256 hash of SECRET + text."""
    return hashlib.sha256((SECRET + text).encode()).hexdigest()


def clean(text, limit=80):
    """Remove line breaks and "|" from input, so it can't break a log line."""
    result = ""
    for letter in text:
        if letter != "\n" and letter != "|":
            result = result + letter
    return result.strip()[:limit]


def parse_choice(text, highest):
    """Return a number from 1 to highest, or 0 if the input is invalid."""
    try:
        number = int(text)
    except ValueError:
        return 0
    if number < 1 or number > highest:
        return 0
    return number


class AuditLog:
    """Writes audit_log.txt.

    Every line ends with a hash of the line and of the hash before it.
    Changing or deleting an earlier line breaks the chain.
    """

    def __init__(self, filename):
        self.filename = filename

    def read(self):
        """Return a list of [text, hash] pairs, one for each line."""
        rows = []
        if not os.path.exists(self.filename):
            return rows
        with open(self.filename, "r") as file:
            for row in file:
                parts = row.strip().split(" | ")
                if len(parts) == 2:
                    rows.append(parts)
                else:
                    rows.append([row.strip(), ""])
        return rows

    def write(self, event, details=""):
        rows = self.read()
        previous = ""
        if len(rows) > 0:
            previous = rows[-1][1]
        time = str(datetime.datetime.now())[:19]  # e.g. 2026-12-15 16:48:02
        text = time + " - " + event
        if details != "":
            text = text + " - " + details
        line_hash = make_hash(previous + text)[:16]
        with open(self.filename, "a") as file:
            file.write(text + " | " + line_hash + "\n")

    def find_edit(self):
        """Return the number of the first edited line, or 0 if all are intact."""
        previous = ""
        number = 1
        for row in self.read():
            text = row[0]
            line_hash = row[1]
            if line_hash != make_hash(previous + text)[:16]:
                return number
            previous = line_hash
            number = number + 1
        return 0

    def happened(self, event, detail):
        """True if this event, with this detail, was ever logged.

        A line looks like: time - event - detail - detail
        The event must be the second part exactly, so text that a player
        typed (which is logged as INPUT_INVALID) can never count.
        """
        for row in self.read():
            parts = row[0].split(" - ")
            if len(parts) > 2 and parts[1] == event:
                for part in parts[2:]:
                    if part == detail:
                        return True
        return False
