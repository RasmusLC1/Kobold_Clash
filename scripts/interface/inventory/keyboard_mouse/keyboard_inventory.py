# Finds the inventory slot whose shortcut key is pressed
# The shortcuts are set in slot_groups.py
class Keyboard_Inventory():
    def __init__(self, game, inventory):
        self.game = game
        # pygame uses the character code as the key code for letters and numbers
        self.shortcuts = {ord(slot.key): slot for slot in inventory if slot.key}

    # Returns the inventory slot that should be activated, None if there is none
    def Key_Board_Input(self):
        for key, inventory_slot in self.shortcuts.items():
            if self.game.keyboard_handler.is_key_pressed(key):
                return inventory_slot if inventory_slot.item else None
        return None
