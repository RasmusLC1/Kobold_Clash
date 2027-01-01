from dataclasses import dataclass
from scripts.interface.inventory.inventory_slot import Inventory_Slot
from scripts.engine.keys.keys import keys

SLOT_SIZE = (34, 34)
BOTTOM_MARGIN = 40 # Distance from the bottom of the screen

@dataclass(frozen=True)
class Slot_Group():
    type: str
    amount: int
    accepts: tuple  # Item sub categories that fit in the slots
    anchor: float   # Where the group starts, 0 is the left side of the screen and 1 is the right
    offset: int     # Pixels from the anchor
    shortcuts: str = ''
    background: str = None

# The order decides the slot indexes, which are used in save files
SLOT_GROUPS = (
    Slot_Group(keys.item, 9, (keys.weapon, keys.potion, keys.loot), 0.5, -120, shortcuts='123456789'),
    Slot_Group(keys.rune, 3, (keys.rune,), 1, -160, shortcuts='zxc', background='rune_background'),
    Slot_Group(keys.weapon, 2, (keys.weapon,), 0.5, -220),
)

def Create_Slots(game):
    width = game.screen_width / game.render_scale
    height = game.screen_height / game.render_scale
    slots = []
    for group in SLOT_GROUPS:
        background = game.assets[group.background][0] if group.background else None
        for i in range(group.amount):
            pos = (width * group.anchor + group.offset + i * SLOT_SIZE[0], height - BOTTOM_MARGIN)
            shortcut = group.shortcuts[i] if group.shortcuts else None
            slots.append(Inventory_Slot(game, pos, group.type, SLOT_SIZE, len(slots), group.accepts, shortcut, background))
    return slots
