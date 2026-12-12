"""Cyber Pack: input validation, signatures and the audit log."""

import hashlib
import hmac
import secrets
from datetime import datetime


def clean(text, limit=80):
    """Remove line breaks and control characters, so input can't fake a log line."""
    return "".join(ch for ch in text if ch.isprintable()).strip()[:limit]


def parse_choice(text, highest):
    """Return a number from 1 to highest, or None if the input is invalid."""
    try:
        number = int(text)
    except ValueError:
        return None
    return number if 1 <= number <= highest else None


def load_key(path):
    """Read the secret key, or create it the first time the game runs."""
    if not path.exists():
        path.write_text(secrets.token_hex(32))
    return path.read_text().encode()


def sign(key, text):
    """SHA-256 mixed with the secret key: without the key it can't be recreated."""
    return hmac.new(key, text.encode(), hashlib.sha256).hexdigest()


class AuditLog:
    """Each line is signed together with the signature before it.

    Changing or deleting any earlier line therefore breaks the chain.
    """

    def __init__(self, path, key):
        self.path = path
        self.key = key

    def read(self):
        """Return a list of (text, signature) pairs."""
        if not self.path.exists():
            return []
        rows = self.path.read_text(encoding="utf-8", errors="replace").splitlines()
        return [tuple(row.rpartition(" | ")[::2]) for row in rows]

    def write(self, event, *details):
        rows = self.read()
        previous = rows[-1][1] if rows else ""
        time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        text = " - ".join([time, event, *details])
        with open(self.path, "a", encoding="utf-8") as file:
            file.write(f"{text} | {sign(self.key, previous + text)[:16]}\n")

    def find_edit(self):
        """Return the number of the first edited line, or None if all are intact."""
        previous = ""
        for number, (text, signature) in enumerate(self.read(), start=1):
            if signature != sign(self.key, previous + text)[:16]:
                return number
            previous = signature
        return None

    def happened(self, event, detail):
        """True if this exact event and detail were ever logged."""
        rows = [text.split(" - ") for text, _ in self.read()]
        return any(row[1:2] == [event] and detail in row for row in rows)
