"""Cyber Pack: input validation, hashing and the audit log."""

import hashlib
import os
from datetime import datetime

# Mixed into every hash. Someone who edits a file without knowing this word
# cannot make a matching hash.
SECRET = "hollow-creek-1961"


def make_hash(text):
    """Return the SHA-256 hash of SECRET + text."""
    return hashlib.sha256((SECRET + text).encode()).hexdigest()


def clean(text, limit=80):
    """Remove line breaks and "|" from input, so it can't fake a log line."""
    result = ""
    for letter in text:
        if letter != "\n" and letter != "\r" and letter != "|":
            result = result + letter
    return result.strip()[:limit]


def parse_choice(text, highest):
    """Return a number from 1 to highest, or None if the input is invalid."""
    try:
        number = int(text)
    except ValueError:
        return None
    if number < 1 or number > highest:
        return None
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
        time = str(datetime.now())[:19]  # e.g. 2026-12-15 16:48:02
        text = time + " - " + event
        if details != "":
            text = text + " - " + details
        line_hash = make_hash(previous + text)[:16]
        with open(self.filename, "a") as file:
            file.write(text + " | " + line_hash + "\n")

    def find_edit(self):
        """Return the number of the first edited line, or None if all are intact."""
        previous = ""
        number = 1
        for row in self.read():
            text = row[0]
            line_hash = row[1]
            if line_hash != make_hash(previous + text)[:16]:
                return number
            previous = line_hash
            number = number + 1
        return None

    def happened(self, event, detail):
        """True if this event and detail were ever logged."""
        for row in self.read():
            text = row[0]
            if (" - " + event) in text and detail in text:
                return True
        return False
