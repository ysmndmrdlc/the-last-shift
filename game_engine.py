"""Runs the game: input, menus, scenes, and connecting all the modules."""

from challenges import start_challenge
from inventory import ITEMS, add_item, use_item
from npcs import talk_to
from save_load import load_game, save_game
from security import clean, parse_choice
from state import TOTAL_MINUTES, GameState
from story import ENDINGS, EPILOGUE, GOOD_ENDINGS, HELP, LOCK_REASONS, MAP, SCENES
from ui import say, title

SAVE_FILE = "savegame.json"


class EndGame(Exception):
    """Raised to stop the current game. Its message is the ending's name, or "quit"."""
    pass


class Game:
    def __init__(self, audit):
        self.audit = audit
        self.state = None  # None while the main menu is showing.

    # ---- input

    def ask(self, prompt, options=[]):
        """Read cleaned input. The one-letter shortcuts work at every prompt."""
        while True:
            text = clean(input(prompt))
            letter = text.lower()
            if self.state is None:
                return text
            if letter == "i":
                self.show_inventory()
            elif letter == "m":
                self.show_map()
            elif letter == "j":
                self.show_journal()
            elif letter == "s":
                self.save()
            elif letter == "h":
                self.show_help()
            elif letter == "q":
                self.quit()
            else:
                return text
            # After a shortcut, show the menu again so it stays in view.
            self.show_options(options)

    def show_options(self, options):
        for number, option in enumerate(options):
            print(f"  {number + 1}. {option}")

    def choose(self, question, options):
        """Show a numbered menu until the answer is valid. Returns the list index."""
        while True:
            print(question)
            self.show_options(options)
            answer = self.ask(f"Enter a number (1-{len(options)}): ", options)
            print()
            number = parse_choice(answer, len(options))
            if number is not None:
                return number - 1
            self.audit.write("INPUT_INVALID", f'User entered "{answer}" - Menu={question}')
            print(f"Invalid choice. Please enter a number from 1 to {len(options)}.")

    # ---- changes to the game

    def flag(self, name):
        if name not in self.state.flags:
            self.state.flags.append(name)
            self.audit.write("STORY_EVENT", name)

    def note(self, text):
        if text not in self.state.journal:
            self.state.journal.append(text)

    def give(self, item):
        add_item(self.state, item)
        name = ITEMS[item][0]
        about = ITEMS[item][1]
        self.audit.write("ITEM_GAINED", f"Item={name}")
        print(f"+ {name}: {about}")
        print()

    def run_challenge(self, name):
        """Run a challenge, log the result and charge for failing."""
        solved = start_challenge(name, self)
        if solved is None:  # The player walked away.
            return False
        if solved:
            self.audit.write("CHALLENGE_ATTEMPT", f"Puzzle={name} - SUCCESS")
            self.state.spend(5)
            self.flag(name)
        else:
            self.audit.write("CHALLENGE_ATTEMPT", f"Puzzle={name} - FAIL")
            self.state.spend(10)
            self.state.mistakes = self.state.mistakes + 1
        return solved

    def end(self, ending):
        raise EndGame(ending)

    def check_limits(self):
        if self.state.health <= 0:
            self.end("flatline")
        if self.state.minutes >= TOTAL_MINUTES:
            self.end("too_late")

    # ---- shortcuts

    def show_inventory(self):
        title("INVENTORY")
        items = self.state.inventory
        if len(items) == 0:
            print("Your pockets are empty.")
            return
        for number, item in enumerate(items):
            print(f"  {number + 1}. {ITEMS[item][0]}: {ITEMS[item][1]}")
        number = parse_choice(input("Number to use, or Enter to close: "), len(items))
        if number is not None:
            item = items[number - 1]
            result = use_item(self.state, item)
            worked = result[0]
            message = result[1]
            if worked:
                self.audit.write("ITEM_USED", f"Item={ITEMS[item][0]} - SUCCESS")
            else:
                self.audit.write("ITEM_USED", f"Item={ITEMS[item][0]} - FAIL")
            print(message)

    def show_map(self):
        title("MAP")
        print(MAP)
        print("You are here: " + SCENES[self.state.location]["name"])

    def show_journal(self):
        title("JOURNAL")
        if len(self.state.journal) == 0:
            say("Nothing written down yet.")
        for entry in self.state.journal:
            say(entry)

    def show_help(self):
        title("HOW TO PLAY")
        say(HELP)

    def save(self):
        try:
            save_game(self.state, SAVE_FILE)
        except OSError:
            self.audit.write("SAVE_ATTEMPT", "FAIL")
            print("The game could not be saved.")
            return
        self.audit.write("SAVE_ATTEMPT", f"SUCCESS - File={SAVE_FILE}")
        print("Game saved.")

    def quit(self):
        self.save()
        self.end("quit")

    # ---- scenes

    def has(self, name):
        return name in self.state.inventory or name in self.state.flags

    def play_scene(self):
        """Show the current scene, then carry out one choice."""
        state = self.state
        scene = SCENES[state.location]
        title(scene["name"])
        left = TOTAL_MINUTES - state.minutes
        print(f"{state.clock()}   gates open in {left // 60}h {left % 60}m   health {state.health}")
        print()
        if state.location not in state.visited:
            state.visited.append(state.location)
            say(scene["text"])

        # Hide the choices that can only be done once and are already done.
        choices = []
        for choice in scene["choices"]:
            if "once" in choice and self.has(choice["once"]):
                continue
            choices.append(choice)

        # Show locked choices with what they need.
        labels = []
        for choice in choices:
            label = choice["text"]
            if "needs" in choice and not self.has(choice["needs"]):
                needs = choice["needs"]
                if needs in ITEMS:
                    label = label + f" (Requires {ITEMS[needs][0]})"
                else:
                    label = label + f" (Requires {LOCK_REASONS[needs]})"
            labels.append(label)

        choice = choices[self.choose("What would you like to do?", labels)]
        if "needs" in choice and not self.has(choice["needs"]):
            print("You can't do that yet.")
            return
        self.audit.write("CHOICE_MADE", f"Scene={scene['name']} - Choice={choice['text']}")
        self.do(choice)

    def do(self, choice):
        """Carry out everything a story choice describes."""
        state = self.state
        if "path" in choice:
            state.path = choice["path"]
        if "minutes" in choice:
            state.spend(choice["minutes"])
        if "health" in choice:
            state.change_health(choice["health"])
        if "say" in choice:
            say(choice["say"])
        if "flag" in choice:
            self.flag(choice["flag"])
        if "give" in choice:
            self.give(choice["give"])
        if "npc" in choice:
            talk_to(choice["npc"], self)
        if "challenge" in choice:
            if not self.run_challenge(choice["challenge"]):
                return
        if "ending" in choice:
            self.end(choice["ending"])
        if "goto" in choice:
            state.location = choice["goto"]

    def play(self, state):
        """Play until an ending is reached or the player quits."""
        self.state = state
        try:
            while True:
                self.check_limits()
                self.play_scene()
        except EndGame as result:
            self.show_ending(str(result))
        self.state = None

    def show_ending(self, ending):
        self.audit.write("GAME_END", f"Ending={ending}")
        if ending == "quit":
            return
        title(ENDINGS[ending][0])
        say(ENDINGS[ending][1])
        if ending in GOOD_ENDINGS:
            for flag in EPILOGUE:
                if flag in self.state.flags:
                    say(EPILOGUE[flag])
        found = 0
        for name in ENDINGS:
            if self.audit.happened("GAME_END", f"Ending={name}"):
                found = found + 1
        print(f"Time {self.state.clock()}   Mistakes {self.state.mistakes}   "
              f"Endings found {found}/{len(ENDINGS)}")

    # ---- main menu

    def load(self):
        result = load_game(SAVE_FILE)
        state = result[0]
        reason = result[1]
        if state is None:
            self.audit.write("LOAD_ATTEMPT", f"FAIL - Reason={reason}")
            print(f"Could not load: {reason}. Please start a new game.")
        else:
            self.audit.write("LOAD_ATTEMPT", "SUCCESS")
            self.play(state)

    def check_log(self):
        edited = self.audit.find_edit()
        if edited:
            print(f"audit_log.txt was edited. First changed line: {edited}.")
        else:
            print("audit_log.txt is intact. Every hash matches.")

    def main_menu(self):
        while True:
            title("THE LAST SHIFT")
            pick = self.choose("Main menu", ["New game", "Continue", "How to play",
                                             "Check the audit log", "Quit"])
            if pick == 0:
                self.audit.write("GAME_START", "Player started a new game")
                self.play(GameState())
            elif pick == 1:
                self.load()
            elif pick == 2:
                self.show_help()
            elif pick == 3:
                self.check_log()
            else:
                return
