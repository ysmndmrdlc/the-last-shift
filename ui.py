"""Printing helpers."""

WIDTH = 70


def say(text):
    """Print each paragraph on one line, with an empty line after it.

    The line breaks inside a paragraph are removed, so the screen can
    wrap the text to its own width.
    """
    for paragraph in text.strip().split("\n\n"):
        one_line = ""
        for letter in paragraph:
            if letter == "\n":
                one_line = one_line + " "
            else:
                one_line = one_line + letter
        print(one_line)
        print("")


def title(text):
    """Print a heading like: == Control Room ========"""
    print("")
    print("== " + text + " " + "=" * (WIDTH - len(text) - 4))
