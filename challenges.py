"""The six challenges.

Each function returns True (solved), False (failed) or None (walked away).
The engine logs the result and applies the time penalty for failing.

Random answers are stored in game.state.puzzles the first time, so loading
a save gives the same puzzle again.
"""

import hashlib
import random

from ui import say


def mix(items):
    """Return a new list with the same items in a random order."""
    left = []
    for item in items:
        left.append(item)
    mixed = []
    while len(left) > 0:
        pick = random.choice(left)
        mixed.append(pick)
        left.remove(pick)
    return mixed


# ---- 1. Phishing: spot the fake email

EMAILS = [  # sender, subject, body. The first one (number 0) is the attack.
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
    puzzles = game.state.puzzles
    if "phishing" not in puzzles:
        puzzles["phishing"] = mix([0, 1, 2, 3])
    order = puzzles["phishing"]

    say("Four messages arrived before everything went red. One of them let somebody in.")
    subjects = []
    for number in order:
        sender = EMAILS[number][0]
        subject = EMAILS[number][1]
        body = EMAILS[number][2]
        print(f"From: {sender}")
        print(f"Subject: {subject}")
        say(body)
        subjects.append(subject)

    pick = game.choose("Which message is the attack?", subjects)
    if order[pick] != 0:
        say("It is exactly what it claims to be. Look at who each one is really from.")
        return False
    say("The address ends in hollowcreek-example.help, not hollowcreek.example. One person "
        "opened it, at 23:41: Theo Park, systems.")
    game.note("Theo opened a fake 'support' email that asked for a password.")
    return True


# ---- 2. Log analysis: find the break-in

def make_logins():
    """Return (list of [address, result], the intruder's address)."""
    addresses = []
    while len(addresses) < 4:
        address = "10.0.4." + str(random.randint(10, 98))
        if address not in addresses:
            addresses.append(address)
    intruder = addresses[0]
    forgetful = addresses[1]
    staff = addresses[2]
    scanner = addresses[3]

    logins = []
    for i in range(4):
        logins.append([intruder, "FAILED"])
    for i in range(5):
        logins.append([scanner, "FAILED"])
    logins.append([staff, "SUCCESS"])
    logins.append([forgetful, "FAILED"])
    logins = mix(logins)
    logins.append([forgetful, "SUCCESS"])
    logins.append([intruder, "SUCCESS"])
    return logins, intruder


def log_analysis(game):
    puzzles = game.state.puzzles
    if "logs" not in puzzles:
        logins, intruder = make_logins()
        puzzles["logs"] = {"logins": logins, "intruder": intruder}
    logins = puzzles["logs"]["logins"]
    intruder = puzzles["logs"]["intruder"]

    say("The login history for the admin account. Someone kept guessing until it worked.")
    minute = 10
    addresses = []
    for login in logins:
        print(f"  01:{minute}  admin  {login[0]}  {login[1]}")
        minute = minute + 1
        if login[0] not in addresses:
            addresses.append(login[0])

    pick = game.choose("Which address is the intruder?", addresses)
    if addresses[pick] != intruder:
        say("Harmless. The real session is still alive. Look for many failures AND a success.")
        return False
    say("You cut the connection. It came from inside the building, down in the maintenance "
        "tunnel. Someone is here. The core login unlocks.")
    game.note("The intruder is in the maintenance tunnel.")
    return True


# ---- 3. Caesar cipher: open the safe

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
CODE_WORDS = ["GRANITE", "LANTERN", "HARVEST", "COMPASS", "ORCHARD", "THUNDER"]


def caesar(text, shift):
    """Move every letter along the alphabet by shift places."""
    result = ""
    for letter in text:
        if letter in ALPHABET:
            position = (ALPHABET.index(letter) + shift) % 26
            result = result + ALPHABET[position]
        else:
            result = result + letter
    return result


def cipher(game):
    puzzles = game.state.puzzles
    if "cipher" not in puzzles:
        puzzles["cipher"] = {"word": random.choice(CODE_WORDS), "shift": random.randint(3, 22)}
    word = puzzles["cipher"]["word"]
    message = caesar(f"THE READINGS ARE FAKE. THE SAFE WORD IS {word}", puzzles["cipher"]["shift"])

    say("A note is taped to the safe. Every letter has been moved along the alphabet by the "
        "same amount.")
    print(f"  {message}")
    say("Type the safe word, a number from 1 to 25 to shift the letters back that far "
        "(1 minute), or 'leave'.")
    while True:
        answer = game.ask("Safe word: ").upper()
        if answer == "LEAVE":
            return None
        if answer.isdigit():
            game.state.spend(1)
            game.check_limits()
            print(f"  {caesar(message, -int(answer))}")
            continue
        if answer != word:
            print("The safe beeps twice. Wrong.")
            return False
        say("The safe opens. The original readings show a healthy dam. WARDEN has been shown "
            "one that is about to break.")
        game.give("evidence_drive")
        return True


# ---- 4. Password hash: log in to the core

BIRDS = ["heron", "osprey", "kestrel"]
WORDS = ["granite", "heron", "kestrel", "osprey", "password", "reservoir", "spillway",
         "turbine", "winter"]


def short_hash(word):
    """The first 12 characters of the word's SHA-256 hash."""
    return hashlib.sha256(word.encode()).hexdigest()[:12]


def core_login(game):
    puzzles = game.state.puzzles
    if "hash" not in puzzles:
        puzzles["hash"] = random.choice(BIRDS)
    password = puzzles["hash"]

    say("The intruder's tools are still on screen: the hash of the core password, and the "
        "words they were trying.")
    print(f"  hash:  {short_hash(password)}")
    print("  words: " + ", ".join(WORDS))
    say("Type 'hash WORD' to see a word's hash (2 minutes), a word alone to log in with it, "
        "or 'leave'.")
    while True:
        answer = game.ask("core> ").lower()
        if answer == "leave":
            return None
        if answer[:5] == "hash ":
            word = answer[5:]
            game.state.spend(2)
            game.check_limits()
            print(f"  {word} -> {short_hash(word)}")
            continue
        if answer != password:
            print("ACCESS DENIED. The terminal locks for 10 minutes.")
            return False
        say("ACCESS GRANTED. A door you had taken for a wall slides open.")
        return True


# ---- 5. Fight: read the move, pick the answer

PIKE_MOVES = [  # what Pike does, the right answer
    ("He lifts the wrench high over his head.", "Step aside"),
    ("He lowers his shoulder and charges.", "Brace against the wall"),
    ("He stops to wipe the water from his eyes.", "Strike"),
]


def fight_pike(game):
    state = game.state
    strength = 3
    light_used = False
    say("Pike lifts a pipe wrench. Watch what he does, then answer it.")
    while strength > 0:
        move = random.choice(PIKE_MOVES)
        print(move[0])

        options = []
        for pike_move in PIKE_MOVES:
            options.append(pike_move[1])
        options.append("Run back to the turbine hall")
        if "flashlight" in state.inventory and not light_used:
            options.append("Shine the flashlight in his eyes (once)")

        answer = options[game.choose("What do you do?", options)]
        if answer == "Run back to the turbine hall":
            return False
        if answer == "Shine the flashlight in his eyes (once)":
            light_used = True
            strength = strength - 1
            print("He reels back, one arm over his face.")
        elif answer == move[1]:
            if answer == "Strike" and "crowbar" in state.inventory:
                strength = strength - 2
            else:
                strength = strength - 1
            print("It works. He staggers.")
        else:
            state.change_health(-20)
            print(f"The wrench finds you. Health {state.health}.")
            game.check_limits()
    say("Pike sits down in the water. 'They only wanted the land,' he says. 'Nobody was going "
        "to sell.'")
    return True


# ---- 6. Valves: reach the exact pressure

VALVE_NAMES = ["Red valve (+35)", "Blue valve (-20)", "Yellow valve (+15)"]
VALVE_AMOUNTS = [35, -20, 15]
TARGETS = [75, 90, 105, 125]  # All reachable from 40 in six turns.


def valves(game):
    puzzles = game.state.puzzles
    if "valves" not in puzzles:
        puzzles["valves"] = random.choice(TARGETS)
    target = puzzles["valves"]

    pressure = 40
    say(f"The gates lock when the gauge reads exactly {target}. You have six turns before the "
        "pipe bursts.")
    turns_left = 6
    while turns_left > 0:
        print(f"GAUGE {pressure}   TARGET {target}   TURNS LEFT {turns_left}")
        pick = game.choose("Turn which valve?", VALVE_NAMES)
        pressure = pressure + VALVE_AMOUNTS[pick]
        if pressure == target:
            return True
        turns_left = turns_left - 1
    game.state.change_health(-15)
    say("The pipe vents scalding water across your arms. (-15 health)")
    return False


def start_challenge(name, game):
    """Run the challenge with this name and return its result."""
    if name == "phishing":
        return phishing(game)
    elif name == "log_analysis":
        return log_analysis(game)
    elif name == "cipher":
        return cipher(game)
    elif name == "core_login":
        return core_login(game)
    elif name == "fight_pike":
        return fight_pike(game)
    elif name == "valves":
        return valves(game)
