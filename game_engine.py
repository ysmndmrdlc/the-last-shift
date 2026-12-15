"""Runs the game: input, menus, scenes, and connecting all the modules."""

from challenges import start_challenge
from inventory import ITEMS, add_item, use_item
from npcs import talk_to
from save_load import load_game, save_game
from security import clean, parse_choice
from state import TOTAL_MINUTES, GameState
from story import ENDINGS, EPILOGUE, GOOD_ENDINGS, HELP, LOCK_REASONS, MAP, SCENES
from ui import say, title

SAVE_FILE = "savegame.txt"


class Game:
    def __init__(self, audit):
        self.audit = audit
        self.state = GameState()
        self.playing = False    # False while the main menu is showing.
        self.ending = ""        # Set to the ending's name when the game is over.
        self.at_room_menu = False

    # ---- input

    def ask(self, prompt, options):
        """Read cleaned input. The one-letter shortcuts work at every prompt."""
        while True:
            text = clean(input(prompt))
            letter = text.lower()
            if not self.playing:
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
                if self.at_room_menu:
                    self.save()
                    self.end("quit")
                    return ""
                print("Finish what you are doing first. You can quit from the room menu.")
            else:
                return text
            # After a shortcut, show the menu again so it stays in view.
            self.show_options(options)

    def show_options(self, options):
        for number, option in enumerate(options):
            print("  " + str(number + 1) + ". " + option)

    def choose(self, question, options):
        """Show a numbered menu until the answer is valid. Returns the list index."""
        while True:
            print(question)
            self.show_options(options)
            answer = self.ask("Enter a number (1-" + str(len(options)) + "): ", options)
            print("")
            if self.playing and self.ending != "":   # The player quit with "q".
                return 0
            number = parse_choice(answer, len(options))
            if number > 0:
                return number - 1
            self.audit.write("INPUT_INVALID", 'User entered "' + answer + '" - Menu=' + question)
            print("Invalid choice. Please enter a number from 1 to " + str(len(options)) + ".")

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
        self.audit.write("ITEM_GAINED", "Item=" + name)
        print("+ " + name + ": " + about)
        print("")

    def run_challenge(self, name):
        """Run a challenge, log the result and charge for failing. Returns True if solved."""
        result = start_challenge(name, self)
        if self.ending != "":       # Time or health ran out during the challenge.
            return False
        if result == "left":
            return False
        if result == "solved":
            self.audit.write("CHALLENGE_ATTEMPT", "Puzzle=" + name + " - SUCCESS")
            self.state.spend(5)
            self.flag(name)
            return True
        self.audit.write("CHALLENGE_ATTEMPT", "Puzzle=" + name + " - FAIL")
        self.state.spend(10)
        self.state.mistakes = self.state.mistakes + 1
        return False

    def end(self, ending):
        """Mark the game as over. The first ending reached is the one that counts."""
        if self.ending == "":
            self.ending = ending

    def check_limits(self):
        """End the game if health or time has run out. Returns True if the game is over."""
        if self.state.health <= 0:
            self.end("flatline")
        elif self.state.minutes >= TOTAL_MINUTES:
            self.end("too_late")
        return self.ending != ""

    # ---- shortcuts

    def show_inventory(self):
        title("INVENTORY")
        items = self.state.inventory
        if len(items) == 0:
            print("Your pockets are empty.")
            return
        for number, item in enumerate(items):
            print("  " + str(number + 1) + ". " + ITEMS[item][0] + ": " + ITEMS[item][1])
        number = parse_choice(input("Number to use, or Enter to close: "), len(items))
        if number > 0:
            item = items[number - 1]
            result = use_item(self.state, item)
            worked = result[0]
            message = result[1]
            if worked:
                self.audit.write("ITEM_USED", "Item=" + ITEMS[item][0] + " - SUCCESS")
            else:
                self.audit.write("ITEM_USED", "Item=" + ITEMS[item][0] + " - FAIL")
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
        save_game(self.state, SAVE_FILE)
        self.audit.write("SAVE_ATTEMPT", "SUCCESS - File=" + SAVE_FILE)
        print("Game saved.")

    # ---- scenes

    def has(self, name):
        return name in self.state.inventory or name in self.state.flags

    def play_scene(self):
        """Show the current scene, then carry out one choice."""
        state = self.state
        scene = SCENES[state.location]
        title(scene["name"])
        left = TOTAL_MINUTES - state.minutes
        print(state.clock() + "   gates open in " + str(left // 60) + "h " + str(left % 60) +
              "m   health " + str(state.health))
        print("")
        if state.location not in state.visited:
            state.visited.append(state.location)
            say(scene["text"])

        # Hide the choices that can only be done once and are already done.
        choices = []
        for choice in scene["choices"]:
            once = choice.get("once", "")
            if once == "" or not self.has(once):
                choices.append(choice)

        # Show locked choices with what they need.
        labels = []
        for choice in choices:
            label = choice["text"]
            needs = choice.get("needs", "")
            if needs != "" and not self.has(needs):
                # A flag has its own text in LOCK_REASONS. An item uses its name.
                reason = LOCK_REASONS.get(needs, "")
                if reason == "":
                    reason = ITEMS[needs][0]
                label = label + " (Requires " + reason + ")"
            labels.append(label)

        self.at_room_menu = True
        pick = self.choose("What would you like to do?", labels)
        self.at_room_menu = False
        if self.ending != "":       # The player quit with "q".
            return

        choice = choices[pick]
        needs = choice.get("needs", "")
        if needs != "" and not self.has(needs):
            print("You can't do that yet.")
            return
        self.audit.write("CHOICE_MADE", "Scene=" + scene["name"] + " - Choice=" + choice["text"])
        self.do(choice)

    def do(self, choice):
        """Carry out everything a story choice describes."""
        # A choice only has some of these keys. .get() gives "" or 0 for the
        # ones it doesn't have.
        state = self.state
        if choice.get("path", "") != "":
            state.path = choice["path"]
        state.spend(choice.get("minutes", 0))
        state.change_health(choice.get("health", 0))
        if choice.get("say", "") != "":
            say(choice["say"])
        if choice.get("flag", "") != "":
            self.flag(choice["flag"])
        if choice.get("give", "") != "":
            self.give(choice["give"])
        if choice.get("npc", "") != "":
            talk_to(choice["npc"], self)
            if self.ending != "":
                return
        if choice.get("challenge", "") != "":
            if not self.run_challenge(choice["challenge"]):
                return
            if self.check_limits():     # Solved, but only after 06:00.
                return
        if choice.get("ending", "") != "":
            self.end(choice["ending"])
            return
        if choice.get("goto", "") != "":
            state.location = choice["goto"]

    def play(self, state):
        """Play until an ending is reached or the player quits."""
        self.state = state
        self.playing = True
        self.ending = ""
        while self.ending == "":
            if not self.check_limits():
                self.play_scene()
        self.show_ending(self.ending)
        self.playing = False
        self.ending = ""

    def show_ending(self, ending):
        self.audit.write("GAME_END", "Ending=" + ending)
        if ending == "quit":
            return
        title(ENDINGS[ending][0])
        say(ENDINGS[ending][1])
        if ending in GOOD_ENDINGS:
            for flag, extra in EPILOGUE.items():
                if flag in self.state.flags:
                    say(extra)
        found = 0
        total = 0
        for name, ending_text in ENDINGS.items():
            total = total + 1
            if self.audit.happened("GAME_END", "Ending=" + name):
                found = found + 1
        print("Time " + self.state.clock() + "   Mistakes " + str(self.state.mistakes) +
              "   Endings found " + str(found) + "/" + str(total))

    # ---- main menu

    def load(self):
        result = load_game(SAVE_FILE)
        state = result[0]
        reason = result[1]
        if reason == "OK":
            self.audit.write("LOAD_ATTEMPT", "SUCCESS")
            # Show the room's description again when the game continues.
            if state.location in state.visited:
                state.visited.remove(state.location)
            self.play(state)
        else:
            self.audit.write("LOAD_ATTEMPT", "FAIL - Reason=" + reason)
            print("Could not load: " + reason + ". Please start a new game.")

    def check_log(self):
        edited = self.audit.find_edit()
        if edited > 0:
            print("audit_log.txt was edited. First changed line: " + str(edited) + ".")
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
