from scripts.engine.keys.keys import keys

# These go to the item slots when picked up. Arrows are ammo, and the others
# crash or disappear when equipped
# TODO: Remove the others when the weapon system is updated
NOT_EQUIPPED_ON_PICKUP = {keys.arrow, keys.bow, keys.crossbow, keys.sceptre, keys.hatchet, keys.scythe}

# Keeps track of the active weapon slot and makes sure the player holds the weapon in it
class Equipment():
    def __init__(self, game, slots):
        self.game = game
        self.slots = slots
        self.active_slot = None
        self.Set_Active_Slot(slots[0])

    def Set_Active_Slot(self, inventory_slot):
        if self.active_slot:
            self.active_slot.Set_Highlight(False)
        self.active_slot = inventory_slot
        self.active_slot.Set_Highlight(True)

    def Set_Active_Index(self, index):
        for inventory_slot in self.slots:
            if inventory_slot.index == index:
                self.Set_Active_Slot(inventory_slot)
                return

    # Transition between weapon slots by mouse scroll
    def Next_Slot(self):
        next_slot = (self.slots.index(self.active_slot) + 1) % len(self.slots)
        self.Set_Active_Slot(self.slots[next_slot])

    # Finds an empty weapon slot for a picked up weapon, the active slot comes first
    def Find_Pickup_Slot(self, item):
        if item.sub_category != keys.weapon or item.type in NOT_EQUIPPED_ON_PICKUP:
            return None

        for inventory_slot in [self.active_slot] + self.slots:
            if not inventory_slot.item:
                return inventory_slot
        return None

    # Runs every frame, so nothing else has to equip or unequip when a slot changes
    def Update(self):
        player = self.game.player
        weapon = self.active_slot.item
        if player.weapon_handler.Get_Active_Weapon() is weapon:
            return

        player.Remove_Active_Weapon()
        if weapon:
            weapon.Reset_Weapon_Charge() # Prevents instant attack when equipped
            weapon.Equip()
