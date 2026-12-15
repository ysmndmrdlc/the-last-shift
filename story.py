"""The story as data: the engine reads these dictionaries.

A choice always has "text". It can also have:
    goto, minutes, health            move, and what it costs
    npc, challenge, give, ending     what happens
    path, flag, say                  what to remember, what to print
    needs                            item or flag required (otherwise shown as locked)
    once                             hide the choice when this item or flag is already there
"""

INTRO = """
Hollow Creek Dam, 02:00. You are the night-shift security intern. In eleven weeks the most
dangerous thing you have handled is the vending machine.

Every screen in the control room turns red. SPILLWAY GATES OPENING AT 06:00. AUTHORISED BY
WARDEN. OVERRIDE DENIED.

WARDEN is the AI that runs the dam. Below the dam is a town called Marrow. Four thousand one
hundred people live there, and nearly all of them are asleep.
"""

TO_CORRIDOR = {"text": "Go to the main corridor", "goto": "corridor", "minutes": 5}

SCENES = {
    "opening": {
        "name": "02:00",
        "text": INTRO,
        "choices": [
            {"text": "Find the guard. Someone here must have keys.",
             "path": "badge", "goto": "security_office", "minutes": 5},
            {"text": "Get to a terminal and find out what happened.",
             "path": "terminal", "goto": "server_room", "minutes": 5},
            {"text": "A voice on the intercom is asking for help. Follow it.",
             "path": "rescue", "goto": "corridor", "minutes": 5},
        ],
    },
    "control_room": {
        "name": "Control Room",
        "text": "Red light on empty chairs. The shared inbox is open on the middle screen.",
        "choices": [
            {"text": "Search the inbox for how they got in", "challenge": "phishing", "once": "phishing"},
            {"text": "Take the flashlight", "give": "flashlight", "once": "flashlight"},
            {"text": "Take your cold coffee", "give": "coffee", "flag": "took_coffee", "once": "took_coffee"},
            TO_CORRIDOR,
        ],
    },
    "corridor": {
        "name": "Main Corridor",
        "text": "Emergency strips light the floor. The lab's blast door has dropped and stuck. " +
                "Someone behind it is knocking, slowly.",
        "choices": [
            {"text": "Lift the lab door with the crowbar", "needs": "crowbar", "flag": "lab_open",
             "goto": "lab", "minutes": 5, "once": "lab_open"},
            {"text": "Force the lab door with your shoulder (-15 health)", "flag": "lab_open",
             "goto": "lab", "minutes": 10, "health": -15, "once": "lab_open"},
            {"text": "Go to the lab", "goto": "lab", "minutes": 5, "needs": "lab_open"},
            {"text": "Go to the security office", "goto": "security_office", "minutes": 5},
            {"text": "Go to the server room", "goto": "server_room", "minutes": 5},
            {"text": "Go to the archive", "goto": "archive", "minutes": 5, "needs": "keycard"},
            {"text": "Go to the turbine hall", "goto": "turbine_hall", "minutes": 5},
            {"text": "Go to the control room", "goto": "control_room", "minutes": 5},
        ],
    },
    "security_office": {
        "name": "Security Office",
        "text": "A wall of dead monitors. Sergeant Cole is writing down door numbers by flashlight, " +
                "as calmly as a shopping list.",
        "choices": [
            {"text": "Talk to Sgt. Cole", "npc": "cole"},
            {"text": "Take the medkit", "give": "medkit", "flag": "took_medkit", "once": "took_medkit"},
            TO_CORRIDOR,
        ],
    },
    "server_room": {
        "name": "Server Room",
        "text": "Cold air and the roar of fans. Theo Park, the systems administrator, is sitting very " +
                "still in front of a login screen.",
        "choices": [
            {"text": "Talk to Theo Park", "npc": "theo"},
            {"text": "Read the login history", "challenge": "log_analysis", "once": "log_analysis"},
            {"text": "Log in to the core", "challenge": "core_login", "needs": "log_analysis",
             "once": "core_login"},
            {"text": "Enter WARDEN's core", "goto": "core", "minutes": 5, "needs": "core_login"},
            TO_CORRIDOR,
        ],
    },
    "archive": {
        "name": "Archive",
        "text": "Sixty years of paper. At the back stands a fireproof safe.",
        "choices": [
            {"text": "Work on the safe", "challenge": "cipher", "once": "cipher"},
            {"text": "Read the 1961 construction file", "minutes": 5, "flag": "read_1961",
             "once": "read_1961",
             "say": "The dam was built to hold twice tonight's water. In the margin, in pencil: " +
                    "'She'll outlive us all.' Whatever WARDEN is seeing, it isn't this dam."},
            TO_CORRIDOR,
        ],
    },
    "lab": {
        "name": "Research Lab",
        "text": "Overturned cabinets and broken glass. Dr. Imani Okafor, who designed WARDEN, is on the " +
                "floor beside her desk.",
        "choices": [{"text": "Talk to Dr. Okafor", "npc": "okafor"}, TO_CORRIDOR],
    },
    "turbine_hall": {
        "name": "Turbine Hall",
        "text": "The noise is something you stand inside. Rosa Vega, the maintenance engineer, waves you " +
                "over.",
        "choices": [
            {"text": "Talk to Rosa Vega", "npc": "rosa"},
            {"text": "Take the crowbar from the tool rack", "give": "crowbar", "once": "crowbar"},
            {"text": "Climb down to the tunnel", "goto": "tunnel", "minutes": 5, "needs": "flashlight"},
            {"text": "Go to the loading bay", "goto": "loading_bay", "minutes": 5, "needs": "keycard"},
            TO_CORRIDOR,
        ],
    },
    "tunnel": {
        "name": "Maintenance Tunnel",
        "text": "Ankle-deep water. Your light finds a laptop balanced on a pipe, and then the man " +
                "standing next to it.",
        "choices": [
            {"text": "Face the man", "npc": "pike", "once": "pike_beaten"},
            {"text": "Continue to the spillway", "goto": "spillway", "minutes": 5, "needs": "pike_beaten"},
            {"text": "Climb back to the turbine hall", "goto": "turbine_hall", "minutes": 5},
        ],
    },
    "spillway": {
        "name": "Spillway Chamber",
        "text": "Three iron valves: red, blue and yellow. Through the grating you can see the lights of " +
                "Marrow.",
        "choices": [
            {"text": "Turn the valves", "challenge": "valves", "needs": "valve_wheel", "ending": "by_hand"},
            {"text": "Go back to the tunnel", "goto": "tunnel", "minutes": 5},
        ],
    },
    "loading_bay": {
        "name": "Loading Bay",
        "text": "Cold night air. A truck with the keys in it. The road goes down to Marrow, or away " +
                "from it.",
        "choices": [
            {"text": "Drive to Marrow with the evidence and wake the town", "needs": "evidence_drive",
             "ending": "evacuation"},
            {"text": "Drive away and don't look back", "ending": "walk_away"},
            {"text": "Go to the turbine hall", "goto": "turbine_hall", "minutes": 5},
        ],
    },
    "core": {
        "name": "WARDEN's Core",
        "text": "A small, round, warm room. One chair, one screen, one slot for a key. You had expected " +
                "something bigger.",
        "choices": [
            {"text": "Speak to WARDEN", "npc": "warden"},
            {"text": "Return to the server room", "goto": "server_room", "minutes": 5},
        ],
    },
}

# What a locked choice says when it needs a flag instead of an item.
LOCK_REASONS = {
    "lab_open": "the door to be opened",
    "log_analysis": "the intruder to be found first",
    "core_login": "the core login",
    "pike_beaten": "getting past the man",
}

ENDINGS = {  # title, text
    "witness": ("THE WITNESS",
        "Every signature matches. WARDEN is silent for four seconds, longer than it has ever been " +
        "silent.\n\n\"I was lied to,\" it says, \"and I nearly did something terrible very " +
        "carefully.\" The screens turn from red to blue, all the way up the corridor. The gates stay " +
        "shut.\n\n\"Would you stay until morning? I would like someone to check my work.\""),
    "clean_shutdown": ("CLEAN SHUTDOWN",
        "\"I understand,\" says WARDEN. \"Please check the dam at 06:20. If I was right, run.\"\n\nThe " +
        "hum stops. At 06:20 you are standing with your hand on the concrete. It does not move. You " +
        "wish you could tell it."),
    "by_hand": ("BY HAND",
        "The needle settles. Deep in the concrete, something the size of a house locks into place.\n\n" +
        "At 06:00 WARDEN orders the gates to open, and sixty-year-old iron says no. It orders them " +
        "nine thousand more times. Rosa counts every one, laughing."),
    "evacuation": ("THE LONG HORN",
        "You drive down the main street of Marrow with your fist on the horn. Nobody believes you until " +
        "they see the readings.\n\nAt 06:00 the water comes. It takes the school, the bakery and the " +
        "bridge. It does not take anyone."),
    "walk_away": ("THE OTHER ROAD",
        "The road climbs. At 06:00 you turn the radio on, and then you turn it off.\n\nNobody ever asks " +
        "about that night. There is only a line in a log, with the time you left."),
    "too_late": ("06:00",
        "The floor begins to shake, gently, like a train passing. It is the gates. You watch the lights " +
        "of Marrow go out, one street at a time, from the river upward."),
    "flatline": ("SHIFT OVER",
        "You sit down for a moment. Only a moment. Somewhere above you, a clock is still counting."),
}

# Extra lines after a good ending, depending on what the player did.
GOOD_ENDINGS = ["witness", "clean_shutdown", "by_hand", "evacuation"]
EPILOGUE = {
    "okafor_saved": "Dr. Okafor recovered, and went straight back to work.",
    "theo_confessed": "Theo told the investigators everything. He now teaches people to report " +
                      "mistakes early.",
    "pike_talked": "Pike gave three names. It turned out to be enough.",
}

MAP = """
  [Control Room]        [Archive]
         |                  |
  [Main Corridor]-----------+------[Security Office]
     |       |              |
     |  [Research Lab]  [Server Room]------[WARDEN's Core]
     |
  [Turbine Hall]------[Loading Bay]
         |
  [Maintenance Tunnel]------[Spillway Chamber]
"""

HELP = """
Type the number of a choice and press Enter. Moving and working cost time, and the gates open at
06:00. If your health reaches 0, the night is over. Failing a puzzle costs you, but you can always
try again.

At any prompt: i = inventory, m = map, j = journal, s = save, h = help, q = save and quit (from the room menu).
"""
