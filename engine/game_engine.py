"""Runs the game: input, menus, scenes, and connecting all the modules."""

from content.npcs import NPCS
from content.story import ENDINGS, EPILOGUE, GOOD_ENDINGS, HELP, LOCK_REASONS, MAP, SCENES
from engine.state import TOTAL_MINUTES, GameState
from engine.ui import line, say, title
from security.save_load import load_game, save_game
from security.security import clean, parse_choice
from systems.challenges import CHALLENGES
from systems.inventory import ITEMS, add_item, use_item


class EndGame(Exception):
    """Stops the current game. Its message is the ending's name, or "quit"."""


class Game:
    def __init__(self, audit, key, save_path):
        self.audit = audit
        self.key = key
        self.save_path = save_path
        self.state = None  # None while the main menu is showing.

    # ---- input

    def ask(self, prompt, options=()):
        """Read cleaned input. The one-letter shortcuts work at every prompt.

        Any options are printed again after a shortcut, so the menu stays in view.
        """
        shortcuts = {"i": self.show_inventory, "m": self.show_map, "j": self.show_journal,
                     "s": self.save, "h": self.show_help, "q": self.quit}
        while True:
            text = clean(input(prompt))
            if self.state is None or text.lower() not in shortcuts:
                return text
            shortcuts[text.lower()]()
            self.show_options(options)

    def show_options(self, options):
        for number, option in enumerate(options, start=1):
            line(f"  {number}. {option}")

    def choose(self, question, options):
        """Show a numbered menu until the answer is valid. Returns the list index."""
        while True:
            line(question, "bold")
            self.show_options(options)
            answer = self.ask(f"Enter a number (1-{len(options)}): ", options)
            print()
            number = parse_choice(answer, len(options))
            if number:
                return number - 1
            self.audit.write("INPUT_INVALID", f'User entered "{answer}"', f"Menu={question}")
            line(f"Invalid choice. Please enter a number from 1 to {len(options)}.", "yellow")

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
        name, about, _ = ITEMS[item]
        self.audit.write("ITEM_GAINED", f"Item={name}")
        line(f"+ {name}: {about}\n", "green")

    def run_challenge(self, name):
        """Run a challenge, log the result and charge for failing."""
        solved = CHALLENGES[name](self)
        if solved is None:
            return False
        self.audit.write("CHALLENGE_ATTEMPT", f"Puzzle={name}", "SUCCESS" if solved else "FAIL")
        self.state.spend(5 if solved else 10)
        if solved:
            self.flag(name)
        else:
            self.state.mistakes += 1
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
        for number, item in enumerate(items, start=1):
            line(f"  {number}. {ITEMS[item][0]}: {ITEMS[item][1]}")
        number = parse_choice(input("Number to use, or Enter to close: "), len(items))
        if number:
            item = items[number - 1]
            worked, message = use_item(self.state, item)
            self.audit.write("ITEM_USED", f"Item={ITEMS[item][0]}", "SUCCESS" if worked else "FAIL")
            line(message)

    def show_map(self):
        title("MAP")
        here = SCENES[self.state.location]["name"]
        line(MAP.replace(f"[{here}]", f"<{here}>"), "cyan")
        line(f"You are here: <{here}>")

    def show_journal(self):
        title("JOURNAL")
        say("\n\n".join(self.state.journal) or "Nothing written down yet.")

    def show_help(self):
        title("HOW TO PLAY")
        say(HELP)

    def save(self):
        save_game(self.state, self.save_path, self.key)
        self.audit.write("SAVE_ATTEMPT", "SUCCESS", f"File={self.save_path.name}")
        line("Game saved.", "green")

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
        hours, minutes = divmod(TOTAL_MINUTES - state.minutes, 60)
        line(f"{state.clock()}   gates open in {hours}h{minutes:02d}m   health {state.health}\n",
             "dim")
        if state.location not in state.visited:
            state.visited.append(state.location)
            say(scene["text"])

        choices = [c for c in scene["choices"] if not self.has(c.get("once"))]
        labels = []
        for choice in choices:
            needs = choice.get("needs")
            locked = needs and not self.has(needs)
            reason = ITEMS[needs][0] if needs in ITEMS else LOCK_REASONS.get(needs)
            labels.append(choice["text"] + (f" (Requires {reason})" if locked else ""))
        choice = choices[self.choose("What would you like to do?", labels)]
        if "needs" in choice and not self.has(choice["needs"]):
            line("You can't do that yet.", "yellow")
            return
        self.audit.write("CHOICE_MADE", f"Scene={scene['name']}", f"Choice={choice['text']}")
        self.do(choice)

    def do(self, choice):
        """Carry out everything a story choice describes."""
        state = self.state
        state.path = choice.get("path", state.path)
        state.spend(choice.get("minutes", 0))
        state.change_health(choice.get("health", 0))
        if "say" in choice:
            say(choice["say"])
        if "flag" in choice:
            self.flag(choice["flag"])
        if "give" in choice:
            self.give(choice["give"])
        if "npc" in choice:
            NPCS[choice["npc"]](self)
        if "challenge" in choice and not self.run_challenge(choice["challenge"]):
            return
        if "ending" in choice:
            self.end(choice["ending"])
        state.location = choice.get("goto", state.location)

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
        name, text = ENDINGS[ending]
        title(name)
        say(text)
        if ending in GOOD_ENDINGS:
            for flag, extra in EPILOGUE.items():
                if flag in self.state.flags:
                    say(extra)
        found = [e for e in ENDINGS if self.audit.happened("GAME_END", f"Ending={e}")]
        line(f"Time {self.state.clock()}   Mistakes {self.state.mistakes}   "
             f"Endings found {len(found)}/{len(ENDINGS)}", "dim")

    # ---- main menu

    def load(self):
        state, result = load_game(self.save_path, self.key)
        if state:
            self.audit.write("LOAD_ATTEMPT", "SUCCESS")
            self.play(state)
        else:
            self.audit.write("LOAD_ATTEMPT", "FAIL", result)
            line(f"Could not load: {result}. Please start a new game.", "red")

    def check_log(self):
        edited = self.audit.find_edit()
        if edited:
            line(f"audit_log.txt was edited. First changed line: {edited}.", "red")
        else:
            line("audit_log.txt is intact. Every signature matches.", "green")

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
