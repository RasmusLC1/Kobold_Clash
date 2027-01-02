from scripts.interface.inventory.equipment import Equipment
from scripts.interface.inventory.keyboard_mouse.inventory_mouse import Inventory_Mouse
from scripts.interface.inventory.keyboard_mouse.keyboard_inventory import Keyboard_Inventory
from scripts.interface.inventory.slot_groups import Create_Slots
from .utility.item_search import Item_Search
from .utility.save_load import Save_Load
from .utility.stacking import Stacking
from scripts.engine.keys.keys import keys
from scripts.engine.utility.cooldown_handler import Cooldown_Handler

FULL_MESSAGE_COOLDOWN = 1 # Seconds

# Holds the inventory slots and is the only part of the inventory that the rest
# of the game uses
class Inventory_Handler():
    def __init__(self, game):
        self.game = game
        self.inventory = Create_Slots(game)
        self.item_slots = self.Find_Slots(keys.item)
        self.rune_slots = self.Find_Slots(keys.rune)
        self.weapon_slots = self.Find_Slots(keys.weapon)

        self.equipment = Equipment(game, self.weapon_slots)
        self.mouse = Inventory_Mouse(game, self)
        self.keyboard_handler = Keyboard_Inventory(game, self.inventory)
        self.saved_data = {}
        self.full_message_cooldown_handler = Cooldown_Handler(FULL_MESSAGE_COOLDOWN)

    def Save_Inventory_Data(self):
        self.saved_data = Save_Load.Save_Inventory_Data(self.inventory, self.equipment.active_slot.index)

    def Load_Data(self, data):
        self.saved_data = data  # Store loaded data
        Save_Load.Load_Data(self.inventory, self.game.item_handler, data)
        self.equipment.Set_Active_Index(data.get('active_inventory'))

    # General Update function
    def Update(self, delta_time, offset=(0, 0)):
        self.full_message_cooldown_handler.Tick(delta_time)
        for inventory_slot in self.inventory:
            inventory_slot.Update(delta_time)

        self.mouse.Update(delta_time, offset)

        inventory_slot = self.keyboard_handler.Key_Board_Input()
        if inventory_slot:
            inventory_slot.Activate_Item()

        self.equipment.Update()

    def Render(self, surf):
        for inventory_slot in self.inventory:
            inventory_slot.Render(surf)
        self.mouse.Render(surf, self.game.render_scroll)

    def Increment_Weapon_Inventory(self):
        self.equipment.Next_Slot()

# SLOTS
    def Find_Slots(self, type):
        return [slot for slot in self.inventory if slot.type == type]

    def Find_Inventory_Slot(self, index):
        return self.inventory[index]

    def Find_Empty_Slot(self, type):
        for inventory_slot in self.Find_Slots(type):
            if not inventory_slot.item:
                return inventory_slot
        return None

    def Find_Item_Slot(self, item):
        for inventory_slot in self.inventory:
            if inventory_slot.item and inventory_slot.item.ID == item.ID:
                return inventory_slot
        return None

# ADD AND REMOVE ITEMS
    # Runes go in the rune slots, weapons in an empty weapon slot, and everything
    # else in the item slots
    # Returns False if there is no room
    def Add_Item(self, item):
        slot_type = keys.rune if item.sub_category == keys.rune else keys.item
        if Stacking.Merge(self.Find_Slots(slot_type), item, self.game.delta_time):
            self.game.item_handler.Remove_Item(item)
            return True

        inventory_slot = self.equipment.Find_Pickup_Slot(item) or self.Find_Empty_Slot(slot_type)
        if not inventory_slot or not inventory_slot.Add_Item(item):
            self.Show_Full_Message()
            return False

        self.game.item_handler.Remove_Item(item)
        item.Update(self.game.delta_time)
        item.Remove_Tile()
        return True

    # Has a cooldown since picking up is tried every frame while the key is held
    def Show_Full_Message(self):
        if self.full_message_cooldown_handler.value > 0:
            return
        self.full_message_cooldown_handler.Reset_Cooldown()
        pos = self.game.player.rect().midtop
        self.game.text_box_handler.Spawn_Damage_Text((pos[0] - 8, pos[1]), None, keys.inventory_full)

    def Remove_Item(self, item):
        inventory_slot = self.Find_Item_Slot(item)
        if not inventory_slot:
            return False

        self.game.item_handler.Remove_Item(inventory_slot.item, True)
        inventory_slot.Clear()
        return True

    def Clear_Inventory(self):
        self.mouse.Reset()
        for inventory_slot in self.inventory:
            inventory_slot.Clear()

# RUNES
    def Replace_Rune(self, old_rune, new_rune):
        inventory_slot = self.Find_Item_Slot(old_rune)
        if not inventory_slot:
            return False
        return inventory_slot.Add_Item(new_rune)

    def Set_Rune_Descriptions(self):
        for inventory_slot in self.rune_slots:
            if inventory_slot.item:
                inventory_slot.item.Set_Description()

# LOOT
    def Find_Loot(self):
        return Item_Search.Find_Loot(self.item_slots)

    def Revive(self):
        return Item_Search.Revive(self.item_slots)

    def Check_Gold_In_Inventory(self):
        return Item_Search.Total_Amount(Item_Search.Find_Sub_Type(self.item_slots, keys.gold))

    def Pay_Gold(self, amount):
        return Item_Search.Pay_Gold(self.item_slots, amount)

# BOWS AND ARROWS
    def Check_If_Bow_Equipped(self):
        return any(Item_Search.Find_Type(self.weapon_slots, type) for type in (keys.bow, keys.crossbow))

    def Get_Total_Arrows(self):
        return Item_Search.Total_Amount(Item_Search.Find_Type(self.item_slots, keys.arrow))

    # Uses one arrow, returns False if there are none
    def Find_Arrow(self):
        arrows = Item_Search.Find_Type(self.item_slots, keys.arrow)
        if not arrows:
            return False

        arrows[0].Decrease_Amount(1)
        if arrows[0].amount <= 0:
            self.Remove_Item(arrows[0])
        return True
