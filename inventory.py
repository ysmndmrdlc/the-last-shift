"""The eight items and how they are used."""

# name, description, health restored when used
ITEMS = {
    "flashlight": ("Flashlight", "Lights the tunnel. Can blind someone once.", 0),
    "coffee": ("Cold Coffee", "Four hours old. Restores 15 health.", 15),
    "medkit": ("Medkit", "Restores 50 health, or treats someone else.", 50),
    "keycard": ("Keycard", "Opens the archive and the loading bay.", 0),
    "crowbar": ("Crowbar", "Opens jammed doors. Your strikes count double.", 0),
    "valve_wheel": ("Valve Wheel", "Fits the manual valves in the spillway.", 0),
    "evidence_drive": ("Evidence Drive", "Proof that WARDEN's sensor readings are fake.", 0),
    "shutdown_token": ("Shutdown Token", "Dr. Okafor's key. Shuts WARDEN down.", 0),
}


def add_item(state, item):
    if item not in state.inventory:
        state.inventory.append(item)


def remove_item(state, item):
    if item in state.inventory:
        state.inventory.remove(item)


def use_item(state, item):
    """Use a healing item. Returns (worked, message)."""
    name = ITEMS[item][0]
    healing = ITEMS[item][2]
    if healing == 0:
        return False, f"The {name} will matter in the right place."
    if state.health == 100:
        return False, "You aren't hurt. Better to keep it."
    state.change_health(healing)
    remove_item(state, item)
    return True, f"You use the {name}. Health is now {state.health}."
