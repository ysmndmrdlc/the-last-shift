"""The six challenges.

Each function returns True (solved), False (failed) or None (walked away).
The engine logs the result and applies the time penalty for failing.
"""

import hashlib

from engine.ui import line, say

# ---- 1. Phishing: spot the fake email

EMAILS = [  # sender, subject, body. The first one is the attack.
    ("support@hollowcreek-example.help", "Sensor update required tonight",
     "Your licence ends in 1 hour. Sign in with your admin password to install the update. "
     "Do not tell your supervisor."),
    ("hr@hollowcreek.example", "Holiday schedule",
     "The December rota is on the notice board. Nothing to click."),
    ("r.vega@hollowcreek.example", "Turbine 2 is LOUD again",
     "Urgent!!! Bring earplugs. I mean it."),
    ("backup@hollowcreek.example", "Nightly backup finished",
     "312 files copied to the archive. No action is needed."),
]


def phishing(game):
    emails = game.state.random_for("phishing").sample(EMAILS, len(EMAILS))
    say("Four messages arrived before everything went red. One of them let somebody in.")
    for sender, subject, body in emails:
        line(f"From: {sender}", "cyan")
        line(f"Subject: {subject}")
        say(body)
    pick = game.choose("Which message is the attack?", [mail[1] for mail in emails])
    if emails[pick] != EMAILS[0]:
        say("It is exactly what it claims to be. Look at who each one is really from.", "yellow")
        return False
    say("The address ends in hollowcreek-example.help, not hollowcreek.example. One person "
        "opened it, at 23:41: Theo Park, systems.", "green")
    game.note("Theo opened a fake 'support' email that asked for a password.")
    return True


# ---- 2. Log analysis: find the break-in

def make_logins(rng):
    """Return (list of (address, result), the intruder's address)."""
    intruder, forgetful, staff, scanner = [f"10.0.4.{n}" for n in rng.sample(range(10, 99), 4)]
    logins = [(intruder, "FAILED")] * 4 + [(scanner, "FAILED")] * 5
    logins += [(staff, "SUCCESS"), (forgetful, "FAILED")]
    rng.shuffle(logins)
    return logins + [(forgetful, "SUCCESS"), (intruder, "SUCCESS")], intruder


def log_analysis(game):
    logins, intruder = make_logins(game.state.random_for("logs"))
    say("The login history for the admin account. Someone kept guessing until it worked.")
    for minute, (address, result) in enumerate(logins, start=10):
        line(f"  01:{minute}  admin  {address}  {result}", "green")
    addresses = sorted({address for address, _ in logins})
    if addresses[game.choose("Which address is the intruder?", addresses)] != intruder:
        say("Harmless. The real session is still alive. Look for many failures AND a "
            "success.", "yellow")
        return False
    say("You cut the connection. It came from inside the building, down in the maintenance "
        "tunnel. Someone is here. The core login unlocks.", "green")
    game.note("The intruder is in the maintenance tunnel.")
    return True


# ---- 3. Caesar cipher: open the safe

CODE_WORDS = ["GRANITE", "LANTERN", "HARVEST", "COMPASS", "ORCHARD", "THUNDER"]


def caesar(text, shift):
    """Move every letter along the alphabet by `shift` places."""
    return "".join(chr((ord(ch) - 65 + shift) % 26 + 65) if ch.isalpha() else ch for ch in text)


def cipher(game):
    rng = game.state.random_for("cipher")
    word = rng.choice(CODE_WORDS)
    message = caesar(f"THE READINGS ARE FAKE. THE SAFE WORD IS {word}", rng.randint(3, 22))
    say("A note is taped to the safe. Every letter has been moved along the alphabet by the "
        "same amount.")
    line(f"  {message}", "magenta")
    say("Type the safe word, a number from 1 to 25 to shift the letters back that far "
        "(1 minute), or 'leave'.", "dim")
    while True:
        answer = game.ask("Safe word: ").upper()
        if answer == "LEAVE":
            return None
        if answer.isdecimal():
            game.state.spend(1)
            game.check_limits()
            line(f"  {caesar(message, -int(answer))}", "magenta")
            continue
        if answer != word:
            line("The safe beeps twice. Wrong.", "yellow")
            return False
        say("The safe opens. The original readings show a healthy dam. WARDEN has been shown "
            "one that is about to break.", "green")
        game.give("evidence_drive")
        return True


# ---- 4. Password hash: log in to the core

BIRDS = ["heron", "osprey", "kestrel"]
WORDS = BIRDS + ["turbine", "spillway", "winter", "granite", "password", "reservoir"]


def short_hash(word):
    return hashlib.sha256(word.encode()).hexdigest()[:12]


def core_login(game):
    password = game.state.random_for("hash").choice(BIRDS)
    say("The intruder's tools are still on screen: the hash of the core password, and the "
        "words they were trying.")
    line(f"  hash:  {short_hash(password)}", "magenta")
    line(f"  words: {', '.join(sorted(WORDS))}", "green")
    say("Type 'hash WORD' to see a word's hash (2 minutes), a word alone to log in with it, "
        "or 'leave'.", "dim")
    while True:
        answer = game.ask("core> ").lower()
        if answer == "leave":
            return None
        if answer.startswith("hash "):
            game.state.spend(2)
            game.check_limits()
            line(f"  {answer[5:]} -> {short_hash(answer[5:])}", "magenta")
            continue
        if answer != password:
            line("ACCESS DENIED. The terminal locks for 10 minutes.", "yellow")
            return False
        say("ACCESS GRANTED. A door you had taken for a wall slides open.", "green")
        return True


# ---- 5. Fight: read the move, pick the answer

PIKE_MOVES = {
    "He lifts the wrench high over his head.": "Step aside",
    "He lowers his shoulder and charges.": "Brace against the wall",
    "He stops to wipe the water from his eyes.": "Strike",
}


def fight_pike(game):
    state, rng = game.state, game.state.random_for("pike")
    strength, light_used = 3, False
    say("Pike lifts a pipe wrench. Watch what he does, then answer it.")
    while strength > 0:
        move = rng.choice(list(PIKE_MOVES))
        line(move, "yellow")
        options = list(PIKE_MOVES.values()) + ["Run back to the turbine hall"]
        if "flashlight" in state.inventory and not light_used:
            options.append("Shine the flashlight in his eyes (once)")
        answer = options[game.choose("What do you do?", options)]
        if answer.startswith("Run"):
            return False
        if answer.startswith("Shine"):
            light_used = True
            strength -= 1
            line("He reels back, one arm over his face.", "green")
        elif answer == PIKE_MOVES[move]:
            strength -= 2 if answer == "Strike" and "crowbar" in state.inventory else 1
            line("It works. He staggers.", "green")
        else:
            state.change_health(-20)
            line(f"The wrench finds you. Health {state.health}.", "red")
            game.check_limits()
    say("Pike sits down in the water. 'They only wanted the land,' he says. 'Nobody was going "
        "to sell.'", "green")
    return True


# ---- 6. Valves: reach the exact pressure

VALVES = {"Red valve (+35)": 35, "Blue valve (-20)": -20, "Yellow valve (+15)": 15}
TARGETS = [75, 90, 105, 125]  # All reachable from 40 in six turns.


def valves(game):
    target = game.state.random_for("valves").choice(TARGETS)
    pressure = 40
    say(f"The gates lock when the gauge reads exactly {target}. You have six turns before the "
        "pipe bursts.")
    for turns_left in range(6, 0, -1):
        line(f"GAUGE {pressure}   TARGET {target}   TURNS LEFT {turns_left}", "magenta")
        pressure += list(VALVES.values())[game.choose("Turn which valve?", list(VALVES))]
        if pressure == target:
            return True
    game.state.change_health(-15)
    say("The pipe vents scalding water across your arms. (-15 health)", "red")
    return False


CHALLENGES = {
    "phishing": phishing,
    "log_analysis": log_analysis,
    "cipher": cipher,
    "core_login": core_login,
    "fight_pike": fight_pike,
    "valves": valves,
}
