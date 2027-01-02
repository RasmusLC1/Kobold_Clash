# Finds the inventory slot whose shortcut key is pressed
# The shortcuts are set in slot_groups.py
class Keyboard_Inventory():
    def __init__(self, game, inventory):
        self.game = game
        # pygame uses the character code as the key code for letters and numbers
        self.shortcuts = {ord(slot.key): slot for slot in inventory if slot.key}
        self.held_keys = set()

    # Returns the inventory slot that should be activated, None if there is none
    # A key has to be released before it counts again
    def Key_Board_Input(self):
        pressed_slot = None
        for key, inventory_slot in self.shortcuts.items():
            if not self.game.keyboard_handler.is_key_pressed(key):
                self.held_keys.discard(key)
                continue
            if key in self.held_keys or pressed_slot:
                continue

            self.held_keys.add(key)
            pressed_slot = inventory_slot

        return pressed_slot if pressed_slot and pressed_slot.item else None
