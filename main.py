"""THE LAST SHIFT, a text adventure. Run with: python main.py"""

from game_engine import Game
from security import AuditLog


def main():
    audit = AuditLog("audit_log.txt")
    try:
        Game(audit).main_menu()
    except KeyboardInterrupt:  # The player pressed Ctrl+C.
        audit.write("GAME_CLOSED", "Interrupted")
    except EOFError:           # The terminal was closed.
        audit.write("GAME_CLOSED", "Interrupted")
    print()
    print("Good night.")


if __name__ == "__main__":
    main()
