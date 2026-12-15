"""THE LAST SHIFT, a text adventure. Run with: python main.py"""

from game_engine import Game
from security import AuditLog


def main():
    audit = AuditLog("audit_log.txt")
    Game(audit).main_menu()
    print()
    print("Good night.")


if __name__ == "__main__":
    main()
