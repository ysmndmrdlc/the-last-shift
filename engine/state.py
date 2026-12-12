"""Everything that changes during a game. This is what gets saved."""

import random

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
        self.seed = random.randrange(1_000_000)

    def spend(self, minutes):
        self.minutes = min(TOTAL_MINUTES, self.minutes + minutes)

    def change_health(self, amount):
        self.health = max(0, min(100, self.health + amount))

    def clock(self):
        return f"{2 + self.minutes // 60:02d}:{self.minutes % 60:02d}"

    def random_for(self, puzzle):
        """Same game, same puzzle: reloading a save can't change the answer."""
        return random.Random(f"{self.seed}-{puzzle}")
