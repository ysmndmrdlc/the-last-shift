"""Printing helpers: colour and text wrapping."""

import os
import sys
import textwrap
import time

COLORS = {"red": 31, "green": 32, "yellow": 33, "magenta": 35, "cyan": 36, "dim": 2, "bold": 1}
WIDTH = 76
os.system("")  # Turns on colours in the Windows terminal.


def line(text="", color=None):
    """Print one line, coloured when the output is a real terminal."""
    if color and sys.stdout.isatty():
        text = f"\033[{COLORS[color]}m{text}\033[0m"
    print(text)


def say(text, color=None):
    """Print wrapped paragraphs, with a short pause after each row."""
    for paragraph in text.strip().split("\n\n"):
        for row in textwrap.wrap(" ".join(paragraph.split()), WIDTH):
            line(row, color)
            if sys.stdout.isatty():
                time.sleep(0.05)
        print()


def title(text):
    line(f"\n── {text} ".ljust(WIDTH, "─"), "cyan")
