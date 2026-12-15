# The Last Shift (basic version)

**02:00. Every screen at Hollow Creek Dam turns red.** WARDEN, the AI that runs the dam, will open the gates at 06:00. A town is asleep below. You are the night-shift security intern, and you have four hours.

A text adventure in plain Python. This version is written using only the topics from CYSE 130 (Fall 2026): variables, strings, lists, dictionaries, tuples, conditionals, loops, functions, modules, files, classes and exceptions.

## How to run

**In the browser:** https://the-last-shift-theta.vercel.app (the same Python files, run with Pyodide)

**In the terminal:** you need Python 3. There is nothing to install. Open a terminal in this folder and run:

```
python main.py
```

Use `python3 main.py` on a Mac. The game writes `savegame.txt` and `audit_log.txt` in the folder you run it from.

At any prompt during a game: `i` inventory, `m` map, `j` journal, `s` save, `h` help, `q` save and quit (from the room menu).

## Files

| File | What it does |
|---|---|
| `main.py` | Starts the game |
| `game_engine.py` | The main loop, menus, scenes and endings |
| `state.py` | The `GameState` class: everything that gets saved |
| `story.py` | All scenes, endings and texts, as dictionaries |
| `npcs.py` | The six characters and their dialogue |
| `challenges.py` | The six puzzles and the fight |
| `inventory.py` | The eight items |
| `security.py` | Input validation, hashing and the audit log |
| `save_load.py` | Save and load with a tamper check |
| `ui.py` | Printing helpers |

## Cyber Pack

1. **Input validation:** `parse_choice()` uses `try/except ValueError`, so letters or wrong numbers never crash the game. The player is asked again.
2. **Audit log:** every important event is written to `audit_log.txt` with a timestamp. Each line ends with a SHA-256 hash of the line and the hash before it, so editing an old line is detected (main menu, "Check the audit log").
3. **Save with tamper check:** `savegame.txt` has one value on each line, like the save file example from class, and a SHA-256 hash of all of them on the last line. When loading, the hash is calculated again. If it doesn't match, the save is rejected as `SAVE_TAMPERED`.

## Story

3 opening paths, 7 endings, 11 locations, 6 characters, 8 items and 6 challenges.
