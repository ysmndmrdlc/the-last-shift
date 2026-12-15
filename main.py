"""THE LAST SHIFT, a text adventure. Run with: python main.py"""

from game_engine import Game
from security import AuditLog


def main():
    audit = AuditLog("audit_log.txt")
    game = Game(audit)
    game.main_menu()
    print("")
    print("Good night.")


if __name__ == "__main__":
    main()
