"""THE LAST SHIFT, a text adventure. Run with: python main.py"""

from pathlib import Path

from engine.game_engine import Game
from security.security import AuditLog, load_key

FOLDER = Path(__file__).resolve().parent


def main():
    try:
        key = load_key(FOLDER / ".game_key")
        audit = AuditLog(FOLDER / "audit_log.txt", key)
        Game(audit, key, FOLDER / "savegame.json").main_menu()
    except (KeyboardInterrupt, EOFError):  # Ctrl+C, or the terminal was closed.
        audit.write("GAME_CLOSED", "Interrupted")
    except OSError as error:
        print(f"\nThe game can't read or write its files in this folder: {error}")
    print("\nGood night.")


if __name__ == "__main__":
    main()
