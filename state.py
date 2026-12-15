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

        # Random puzzle answers. They are picked the first time a puzzle is
        # played and saved with the game, so loading gives the same puzzle.
        self.email_order = []   # The order of the four emails, e.g. [2, 0, 3, 1].
        self.logins = []        # The login history, e.g. ["10.0.4.12/FAILED", ...].
        self.intruder = ""
        self.cipher_word = ""
        self.cipher_shift = 0
        self.password = ""
        self.valve_target = 0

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
            return "0" + str(hour) + ":0" + str(minute)
        return "0" + str(hour) + ":" + str(minute)
