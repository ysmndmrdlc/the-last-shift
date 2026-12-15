"""Printing helpers."""

WIDTH = 70


def say(text):
    """Print a block of text and an empty line after it."""
    print(text.strip())
    print()


def title(text):
    """Print a heading like: == Control Room ========"""
    print()
    print("== " + text + " " + "=" * (WIDTH - len(text) - 4))
