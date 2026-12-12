"""Plays the game automatically. Run with: python -m unittest"""

import contextlib
import io
import random
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from content.npcs import NPCS
from content.story import ENDINGS, SCENES
from engine.game_engine import Game
from engine.state import GameState
from security.save_load import load_game, save_game
from security.security import AuditLog, clean, load_key, parse_choice
from systems.challenges import (BIRDS, CHALLENGES, CODE_WORDS, PIKE_MOVES, TARGETS, caesar,
                                make_logins, short_hash)
from systems.inventory import ITEMS

VALVE_TURNS = {75: ["Red"], 90: ["Red", "Yellow"], 105: ["Red", "Yellow", "Yellow"],
               125: ["Red", "Red", "Yellow"]}


def new_game():
    folder = Path(tempfile.mkdtemp())
    key = load_key(folder / ".game_key")
    return Game(AuditLog(folder / "audit_log.txt", key), key, folder / "savegame.json")


def play(game, steps, state=None):
    """Play with a list of steps: menu text to pick, "=text" to type, or a function."""
    screen, steps = io.StringIO(), iter(steps)

    def answer(prompt):
        step = next(steps)
        step = step(screen.getvalue()) if callable(step) else step
        if step.startswith("="):
            return step[1:]
        menu = screen.getvalue()
        matches = re.findall(rf"^  (\d+)\. .*{re.escape(step)}", menu, re.M)
        assert matches, f"'{step}' is not on screen:\n{menu[-600:]}"
        return matches[-1]

    with patch("builtins.input", answer), contextlib.redirect_stdout(screen):
        game.play(state or GameState())
    return " ".join(screen.getvalue().split())


# ---- puzzle solvers: they only look at the screen, like a player

def find_intruder(screen):
    logins = re.findall(r"admin  (\S+)  (\w+)", screen)
    return next(a for a, _ in logins
                if logins.count((a, "FAILED")) > 1 and (a, "SUCCESS") in logins)


def solve_cipher(screen):
    secret = re.findall(r"^  ([A-Z .]+)$", screen, re.M)[-1]
    words = [caesar(secret, -n).split()[-1] for n in range(26)]
    return "=" + next(w for w in words if w in CODE_WORDS)


def crack_hash(screen):
    return "=" + next(b for b in BIRDS if short_hash(b) in screen)


def last_move(screen):
    return max(PIKE_MOVES, key=screen.rfind)


def win(screen):
    return PIKE_MOVES[last_move(screen)]


def lose(screen):
    return "Brace" if win(screen) == "Strike" else "Strike"


def turn_valve(screen):
    target, left = re.findall(r"TARGET (\d+)   TURNS LEFT (\d)", screen)[-1]
    return VALVE_TURNS[int(target)][6 - int(left)]


CORRIDOR = "Go to the main corridor"
GET_EVIDENCE = [CORRIDOR, "Go to the archive", "Work on the safe", solve_cipher, CORRIDOR]
ENTER_CORE = ["Go to the server room", "Read the login history", find_intruder,
              "Log in to the core", crack_hash, "Enter WARDEN", "Speak to WARDEN"]
WITNESS = (["Get to a terminal", "Talk to Theo", "I need your help", CORRIDOR,
            "Go to the control room", "Search the inbox", "Sensor update", CORRIDOR,
            "Go to the security office", "Talk to Sgt. Cole", "Tell her"]
           + GET_EVIDENCE + ENTER_CORE)
MEET_PIKE = ["A voice", "Go to the control room", "Take the flashlight", CORRIDOR,
             "Go to the turbine hall", "Talk to Rosa", "Take the valve wheel", "Climb down",
             "Face the man", "Fight him"]
ROUTES = {
    "witness": WITNESS + ["Prove that"],
    "clean_shutdown": ["A voice", "Force the lab door", "Talk to Dr. Okafor", CORRIDOR]
                      + ENTER_CORE + ["Insert the shutdown token"],
    "by_hand": MEET_PIKE + [win] * 3 + ["Continue to the spillway", "Turn the valves"]
               + [turn_valve] * 3,
    "evacuation": ["Find the guard", "Talk to Sgt. Cole"] + GET_EVIDENCE
                  + ["Go to the turbine hall", "loading bay", "Drive to Marrow"],
    "walk_away": ["Find the guard", "Talk to Sgt. Cole", CORRIDOR, "Go to the turbine hall",
                  "loading bay", "Drive away"],
    "too_late": ["Find the guard"] + [CORRIDOR, "Go to the security office"] * 24,
    "flatline": MEET_PIKE + [lose] * 5,
}


class StoryTests(unittest.TestCase):
    def test_every_ending_can_be_reached(self):
        self.assertEqual(set(ROUTES), set(ENDINGS))
        for ending, steps in ROUTES.items():
            for seed in range(10):
                with self.subTest(ending=ending, seed=seed):
                    game, state = new_game(), GameState()
                    state.seed = seed
                    play(game, steps, state)
                    self.assertTrue(game.audit.happened("GAME_END", f"Ending={ending}"))

    def test_warden_refuses_an_edited_log(self):
        game = new_game()

        def edit_log(screen):
            text = game.audit.path.read_text(encoding="utf-8")
            game.audit.path.write_text(text.replace("Theo", "Nobody", 1), encoding="utf-8")
            return "Prove that"

        screen = play(game, WITNESS + [edit_log, "=q"])
        self.assertIn("audit_log.txt has been changed", screen)
        self.assertFalse(game.audit.happened("GAME_END", "Ending=witness"))

    def test_menu_comes_back_after_a_shortcut(self):
        screen = play(new_game(), ["=m", "=q"])
        self.assertEqual(screen.count("1. Find the guard"), 2)

    def test_random_input_never_crashes(self):
        junk = ["", "0", "-1", "99", "hello", "9" * 5000, "\x1b[31m", "²", "hash x", "leave",
                "i", "m", "j", "s", "h"]
        for seed in range(200):
            rng = random.Random(seed)

            def press(screen):
                return "=" + (rng.choice(junk) if rng.random() < 0.2 else str(rng.randint(1, 8)))

            with self.subTest(seed=seed):
                game = new_game()
                play(game, iter(lambda: press, None))
                self.assertIsNone(game.audit.find_edit())

    def test_story_only_uses_things_that_exist(self):
        for scene in SCENES.values():
            for choice in scene["choices"]:
                self.assertIn(choice.get("goto", "core"), SCENES)
                self.assertIn(choice.get("npc", "cole"), NPCS)
                self.assertIn(choice.get("challenge", "cipher"), CHALLENGES)
                self.assertIn(choice.get("give", "coffee"), ITEMS)
                self.assertIn(choice.get("ending", "witness"), ENDINGS)


class PuzzleTests(unittest.TestCase):
    def test_only_one_address_fits_the_break_in(self):
        for seed in range(100):
            logins, intruder = make_logins(random.Random(seed))
            guilty = {a for a, _ in logins
                      if logins.count((a, "FAILED")) > 1 and (a, "SUCCESS") in logins}
            self.assertEqual(guilty, {intruder})

    def test_every_valve_target_is_solvable(self):
        change = {"Red": 35, "Blue": -20, "Yellow": 15}
        for target in TARGETS:
            self.assertEqual(40 + sum(change[v] for v in VALVE_TURNS[target]), target)


class CyberPackTests(unittest.TestCase):
    def test_input_validation(self):
        self.assertEqual(parse_choice("3", 6), 3)
        for bad in ["", "0", "7", "-1", "hello", "1.5", "²", "9" * 5000]:
            self.assertIsNone(parse_choice(bad, 6))

    def test_input_cannot_fake_a_log_line(self):
        audit = new_game().audit
        audit.write("INPUT_INVALID", clean("x\n2026-01-01 00:00:00 - GAME_END - Ending=witness"))
        self.assertEqual(len(audit.read()), 1)
        self.assertFalse(audit.happened("GAME_END", "Ending=witness"))

    def test_log_detects_edits_and_deletions(self):
        for old, new in [("Number=1", "Number=9"), ("EVENT - Number=1", "")]:
            audit = new_game().audit
            for number in range(3):
                audit.write("EVENT", f"Number={number}")
            self.assertIsNone(audit.find_edit())
            audit.path.write_text(audit.path.read_text().replace(old, new))
            self.assertEqual(audit.find_edit(), 2)

    def test_save_load_and_tampering(self):
        game, state = new_game(), GameState()
        state.health = 40
        self.assertEqual(load_game(game.save_path, game.key), (None, "NO_SAVE"))
        save_game(state, game.save_path, game.key)
        loaded, result = load_game(game.save_path, game.key)
        self.assertEqual((vars(loaded), result), (vars(state), "OK"))

        text = game.save_path.read_text()
        edited = text.replace('health\\": 40', 'health\\": 100')
        self.assertNotEqual(text, edited)
        game.save_path.write_text(edited)
        self.assertEqual(load_game(game.save_path, game.key), (None, "SAVE_TAMPERED"))
        for broken in [b"", b"hello", b"[]", b"null", b"\xff\xfe", b'{"signature": 1, "data": 2}']:
            game.save_path.write_bytes(broken)
            self.assertEqual(load_game(game.save_path, game.key), (None, "SAVE_DAMAGED"))


if __name__ == "__main__":
    unittest.main()
