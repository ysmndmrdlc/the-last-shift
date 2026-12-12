# The Last Shift

**02:00. Every screen at Hollow Creek Dam turns red.** WARDEN, the AI that runs the dam, will open the gates at 06:00. A town is asleep below. You are the night-shift security intern, and you have four hours.

A text adventure in plain Python, made for the CYSE 130 final project.

![The login history puzzle](docs/screenshot.png)

**Team:** Yasemin Demirdalic (individual project)

## How to run

**In the browser:** https://the-last-shift-theta.vercel.app

**In the terminal:** you need Python 3.9 or newer. There is nothing to install.

```
python main.py
```

Use `python3 main.py` on a Mac. To run the tests: `python -m unittest`

At any prompt during a game: `i` inventory, `m` map, `j` journal, `s` save, `h` help, `q` save and quit.

## Features

- 3 opening paths and 7 endings
- 11 locations, 6 characters, 8 items and 6 challenges
- A clock: moving, talking and mistakes use up the night
- Puzzles that change every game
- WARDEN checks your real `audit_log.txt` before it decides whether to trust you

## Story paths

| Path | First move | What it changes |
|---|---|---|
| Find the guard | Security Office | Sgt. Cole trusts you at once and gives you her keycard |
| Get to a terminal | Server Room | You start beside Theo and the login history, the fastest way to WARDEN |
| Follow the voice | Main Corridor | You reach Dr. Okafor before she is badly hurt |

## Endings

| Ending | How to reach it |
|---|---|
| The Witness | Prove to WARDEN that it was lied to |
| Clean Shutdown | Use the shutdown token in the core |
| By Hand | Lock the gates with the old valves |
| The Long Horn | Drive to the town with the evidence |
| The Other Road | Drive away |
| 06:00 | Run out of time |
| Shift Over | Run out of health |

![Story flowchart](docs/flowchart.png)

## Locations

Control Room, Main Corridor, Security Office, Server Room, Archive, Research Lab, Turbine Hall, Maintenance Tunnel, Spillway Chamber, Loading Bay and WARDEN's Core.

## Characters

| Character | Where | What they do |
|---|---|---|
| Sgt. Dana Cole | Security Office | Gives the keycard once she trusts you |
| Theo Park | Server Room | Confesses if you are kind, which is a password clue and a witness for WARDEN |
| Dr. Imani Okafor | Research Lab | Gives the shutdown token |
| Rosa Vega | Turbine Hall | Gives the valve wheel, and the crowbar if you ask about danger |
| Pike | Maintenance Tunnel | Blocks the way: fight him or show him the evidence |
| WARDEN | Core | Decides two of the endings |

## Items

| Item | Used for |
|---|---|
| Flashlight | Entering the tunnel, and blinding Pike once |
| Cold Coffee | Restores 15 health |
| Medkit | Restores 50 health, or treats Dr. Okafor |
| Keycard | Opens the archive and the loading bay |
| Crowbar | Opens the lab door, and doubles your strikes |
| Valve Wheel | Turns the spillway valves |
| Evidence Drive | Convinces Pike, WARDEN and the town |
| Shutdown Token | Shuts WARDEN down |

## Challenges

Failing any challenge costs 10 minutes, and you can try again.

| Challenge | Where | What you do | Success | Extra cost of failing |
|---|---|---|---|---|
| Phishing email | Control Room | Find the fake among four emails | Learn how the attacker got in | |
| Login history | Server Room | Find the address that broke in | Unlocks the core login | |
| Coded safe | Archive | Break a Caesar cipher | Evidence Drive | |
| Password hash | Server Room | Match a hash to a word | Opens the core | |
| Pike | Tunnel | Read his move and answer it | Opens the spillway | 20 health per wrong answer |
| Valves | Spillway | Reach an exact pressure in six turns | By Hand ending | 15 health |

## Cyber Pack

**Input validation.** All input is cleaned, and menu choices are checked with `try/except`. An invalid answer shows a message and the menu again. Removing line breaks also stops a player from typing a fake log entry.

**Audit log.** Events are written to `audit_log.txt` with a time, a type and a result:

```
2026-12-11 21:04:10 - CHALLENGE_ATTEMPT - Puzzle=log_analysis - SUCCESS | 5f0c…
```

The code at the end signs the line together with the code before it. Changing or deleting an earlier line breaks the chain, and the game can tell which line was touched.

**Save and load with a tamper check.** The save is stored next to its signature. On loading, the signature is calculated again, and the save is rejected if they differ.

Signatures use HMAC, which is SHA-256 mixed with a secret key. With plain SHA-256, someone could edit the save and simply calculate a new hash. The key is created on your computer in `.game_key`.

**Limits.** Someone who can read `.game_key` can still forge a signature, and removing lines from the very end of the log is not detected. Fixing both would mean keeping the key and a copy of the log on another machine.

## Code

| File | What it does |
|---|---|
| `main.py` | Starts the game |
| `engine/` | Game loop, menus, game state and printing |
| `content/` | The story as dictionaries, and the characters |
| `systems/` | Inventory and challenges |
| `security/` | The Cyber Pack |
| `web/` | Runs the same Python files in the browser, using Pyodide |
| `tests/` | Plays the game to every ending, and 200 times with random input |
