"""Everything that changes during a game. This is what gets saved."""

TOTAL_MINUTES = 240  # The game runs from 02:00 to 06:00.


class GameState:
    def __init__(self):
        self.location = "opening"
        self.path = ""          # Which opening the player chose.
        self.minutes = 0
        self.health = 100
        self.mistakes = 0
        self.inventory = []
        self.flags = []         # Things that have happened, e.g. "pike_beaten".
        self.visited = []
        self.journal = []
        self.puzzles = {}       # Random puzzle answers, picked once and saved.

    def spend(self, minutes):
        self.minutes = self.minutes + minutes
        if self.minutes > TOTAL_MINUTES:
            self.minutes = TOTAL_MINUTES

    def change_health(self, amount):
        self.health = self.health + amount
        if self.health > 100:
            self.health = 100
        if self.health < 0:
            self.health = 0

    def clock(self):
        """Return the time as text, for example 03:05."""
        hour = 2 + self.minutes // 60
        minute = self.minutes % 60
        if minute < 10:
            return f"0{hour}:0{minute}"
        return f"0{hour}:{minute}"

    def to_dict(self):
        """Put every value in a dictionary, so it can be saved as JSON."""
        return {
            "location": self.location,
            "path": self.path,
            "minutes": self.minutes,
            "health": self.health,
            "mistakes": self.mistakes,
            "inventory": self.inventory,
            "flags": self.flags,
            "visited": self.visited,
            "journal": self.journal,
            "puzzles": self.puzzles,
        }


def state_from_dict(data):
    """Build a GameState from a dictionary that was loaded from a save file."""
    state = GameState()
    state.location = data["location"]
    state.path = data["path"]
    state.minutes = data["minutes"]
    state.health = data["health"]
    state.mistakes = data["mistakes"]
    state.inventory = data["inventory"]
    state.flags = data["flags"]
    state.visited = data["visited"]
    state.journal = data["journal"]
    state.puzzles = data["puzzles"]
    return state
