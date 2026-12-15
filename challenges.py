"""The six challenges.

Each function returns "solved", "failed" or "left" (the player walked away).
The engine logs the result and applies the time penalty for failing.

Random answers are stored in game.state the first time, so loading a save
gives the same puzzle again.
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
     "Your licence ends in 1 hour. Sign in with your admin password to install the update. " +
     "Do not tell your supervisor."),
    ("hr@hollowcreek.example", "Holiday schedule",
     "The December rota is on the notice board. Nothing to click."),
    ("r.vega@hollowcreek.example", "Turbine 2 is LOUD again",
     "Urgent!!! Bring earplugs. I mean it."),
    ("backup@hollowcreek.example", "Nightly backup finished",
     "312 files copied to the archive. No action is needed."),
]


def phishing(game):
    state = game.state
    if len(state.email_order) == 0:
        state.email_order = mix([0, 1, 2, 3])

    say("Four messages arrived before everything went red. One of them let somebody in.")
    subjects = []
    for number in state.email_order:
        sender = EMAILS[number][0]
        subject = EMAILS[number][1]
        body = EMAILS[number][2]
        print("From: " + sender)
        print("Subject: " + subject)
        say(body)
        subjects.append(subject)

    pick = game.choose("Which message is the attack?", subjects)
    if state.email_order[pick] != 0:
        say("It is exactly what it claims to be. Look at who each one is really from.")
        return "failed"
    say("The address ends in hollowcreek-example.help, not hollowcreek.example. One person " +
        "opened it, at 23:41: Theo Park, systems.")
    game.note("Theo opened a fake 'support' email that asked for a password.")
    return "solved"


# ---- 2. Log analysis: find the break-in

def make_logins(state):
    """Fill state.logins with a random login history, and state.intruder."""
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
        logins.append(intruder + "/FAILED")
    for i in range(5):
        logins.append(scanner + "/FAILED")
    logins.append(staff + "/SUCCESS")
    logins.append(forgetful + "/FAILED")
    logins = mix(logins)
    # The last two lines are both successful logins, in a random order.
    for login in mix([forgetful + "/SUCCESS", intruder + "/SUCCESS"]):
        logins.append(login)

    state.logins = logins
    state.intruder = intruder


def log_analysis(game):
    state = game.state
    if len(state.logins) == 0:
        make_logins(state)

    say("The login history for the admin account. Someone kept guessing until it worked.")
    minute = 10
    addresses = []
    for login in state.logins:
        parts = login.split("/")      # "10.0.4.12/FAILED" becomes ["10.0.4.12", "FAILED"]
        print("  01:" + str(minute) + "  admin  " + parts[0] + "  " + parts[1])
        minute = minute + 1
        if parts[0] not in addresses:
            addresses.append(parts[0])

    pick = game.choose("Which address is the intruder?", addresses)
    if addresses[pick] != state.intruder:
        say("Harmless. The real session is still alive. Look for many failures AND a success.")
        return "failed"
    say("You cut the connection. It came from inside the building, down in the maintenance " +
        "tunnel. Someone is here. The core login unlocks.")
    game.note("The intruder is in the maintenance tunnel.")
    return "solved"


# ---- 3. Caesar cipher: open the safe

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
CODE_WORDS = ["GRANITE", "LANTERN", "HARVEST", "COMPASS", "ORCHARD", "THUNDER"]


def letter_position(letter):
    """Return where the letter is in the alphabet: A is 0, B is 1 ... Z is 25."""
    position = 0
    for alphabet_letter in ALPHABET:
        if alphabet_letter == letter:
            return position
        position = position + 1
    return -1


def caesar(text, shift):
    """Move every letter along the alphabet by shift places."""
    result = ""
    for letter in text:
        if letter in ALPHABET:
            position = (letter_position(letter) + shift) % 26
            result = result + ALPHABET[position]
        else:
            result = result + letter
    return result


def cipher(game):
    state = game.state
    if state.cipher_word == "":
        state.cipher_word = random.choice(CODE_WORDS)
        state.cipher_shift = random.randint(3, 22)
    message = caesar("THE READINGS ARE FAKE. THE SAFE WORD IS " + state.cipher_word,
                     state.cipher_shift)

    say("A note is taped to the safe. Every letter has been moved along the alphabet by the " +
        "same amount.")
    print("  " + message)
    say("Type the safe word, a number from 1 to 25 to shift the letters back that far " +
        "(1 minute), or 'leave'.")
    while True:
        answer = game.ask("Safe word: ", []).lower()
        if answer == "leave":
            return "left"
        if answer.isdigit():
            try:
                shift = int(answer)
            except ValueError:          # For example "²": isdigit() says yes, int() says no.
                shift = 0
            if shift < 1 or shift > 25:
                print("Type a number from 1 to 25.")
                continue
            state.spend(1)
            if game.check_limits():     # Time ran out.
                return "left"
            # Moving forward by 26 - shift is the same as moving back by shift.
            print("  " + caesar(message, 26 - shift))
            continue
        if answer != state.cipher_word.lower():
            print("The safe beeps twice. Wrong.")
            return "failed"
        say("The safe opens. The original readings show a healthy dam. WARDEN has been shown " +
            "one that is about to break.")
        game.give("evidence_drive")
        return "solved"


# ---- 4. Password hash: log in to the core

BIRDS = ["heron", "osprey", "kestrel"]
WORDS = ["granite", "heron", "kestrel", "osprey", "password", "reservoir", "spillway",
         "turbine", "winter"]


def short_hash(word):
    """The first 12 characters of the word's SHA-256 hash."""
    return hashlib.sha256(word.encode()).hexdigest()[:12]


def core_login(game):
    state = game.state
    if state.password == "":
        state.password = random.choice(BIRDS)

    say("The intruder's tools are still on screen: the hash of the core password, and the " +
        "words they were trying.")
    print("  hash:  " + short_hash(state.password))
    print("  words: " + ", ".join(WORDS))
    say("Type 'hash WORD' to see a word's hash (2 minutes), a word alone to log in with it, " +
        "or 'leave'.")
    while True:
        answer = game.ask("core> ", []).lower()
        if answer == "leave":
            return "left"
        if answer == "hash":
            print("Type a word after hash, for example: hash winter")
            continue
        if answer[:5] == "hash ":
            word = answer[5:]
            state.spend(2)
            if game.check_limits():     # Time ran out.
                return "left"
            print("  " + word + " -> " + short_hash(word))
            continue
        if answer != state.password:
            print("ACCESS DENIED. The terminal locks for 10 minutes.")
            return "failed"
        say("ACCESS GRANTED. A door you had taken for a wall slides open.")
        return "solved"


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
            return "failed"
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
            print("The wrench finds you. Health " + str(state.health) + ".")
            if game.check_limits():     # Health reached 0.
                return "failed"
    say("Pike sits down in the water. 'They only wanted the land,' he says. 'Nobody was going " +
        "to sell.'")
    return "solved"


# ---- 6. Valves: reach the exact pressure

VALVE_NAMES = ["Red valve (+35)", "Blue valve (-20)", "Yellow valve (+15)"]
VALVE_AMOUNTS = [35, -20, 15]
TARGETS = [75, 90, 105, 125]  # All reachable from 40 in six turns.


def valves(game):
    state = game.state
    if state.valve_target == 0:
        state.valve_target = random.choice(TARGETS)
    target = state.valve_target

    pressure = 40
    say("The gates lock when the gauge reads exactly " + str(target) + ". You have six turns " +
        "before the pipe bursts.")
    turns_left = 6
    while turns_left > 0:
        print("GAUGE " + str(pressure) + "   TARGET " + str(target) +
              "   TURNS LEFT " + str(turns_left))
        pick = game.choose("Turn which valve?", VALVE_NAMES)
        pressure = pressure + VALVE_AMOUNTS[pick]
        if pressure == target:
            return "solved"
        turns_left = turns_left - 1
    state.change_health(-15)
    say("The pipe vents scalding water across your arms. (-15 health)")
    return "failed"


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
