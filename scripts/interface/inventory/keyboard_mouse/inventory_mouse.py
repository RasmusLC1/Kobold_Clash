from scripts.interface.inventory.move_items.combine_items import Combine_Items
from scripts.interface.inventory.move_items.move_items import Move_Items
from scripts.interface.inventory.move_items.move_items_rules import Moving_Items_Rules
from scripts.engine.keys.keys import keys
from scripts.engine.utility.cooldown_handler import Cooldown_Handler

DOUBLE_CLICK_TIME = 0.4 # Seconds

# Handles clicking and dragging items. A press turns into a drag when the mouse
# leaves the slot. The item stays in its slot until it is dropped.
class Inventory_Mouse():
    def __init__(self, game, inventory):
        self.game = game
        self.inventory = inventory
        self.was_pressed = False
        self.double_click_cooldown_handler = Cooldown_Handler(DOUBLE_CLICK_TIME)
        self.Reset()

    # Forget the current click and drag
    def Reset(self):
        self.slot = None # The slot that was pressed
        self.item = None
        self.dragging = False
        self.clicked_item = None # Waiting for a double click
        self.double_click_cooldown_handler.Set_Cooldown(0)

    def Update(self, delta_time, offset):
        self.double_click_cooldown_handler.Tick(delta_time)
        self.game.mouse.Menu_Mouse_Update()

        pressed = self.game.mouse.left_click
        if pressed and not self.was_pressed:
            self.Press()
        self.was_pressed = pressed

        if not self.slot:
            return

        if self.slot.item is not self.item: # Used up or removed while being pressed
            self.Release_Slot()
            return

        if pressed:
            self.Check_Drag()
            return

        slot, dragging = self.slot, self.dragging
        self.Release_Slot()
        if dragging:
            self.Drop(slot, offset)
        else:
            self.Click(slot)

    def Press(self):
        slot = self.Find_Slot(self.game.mouse.rect_click())
        if slot and slot.item:
            self.slot = slot
            self.item = slot.item

    def Check_Drag(self):
        if self.dragging or self.slot.rect().colliderect(self.game.mouse.rect_pos_menu()):
            return
        self.dragging = True
        self.slot.Set_Dragged(True)

    def Release_Slot(self):
        self.slot.Set_Dragged(False)
        self.slot = None
        self.item = None
        self.dragging = False

    def Find_Slot(self, rect):
        for slot in self.inventory.inventory:
            if slot.rect().colliderect(rect):
                return slot
        return None

    def World_Pos(self, offset):
        mouse_pos = self.game.mouse.menu_mouse
        return (mouse_pos[0] + offset[0], mouse_pos[1] + offset[1])

# CLICK
    def Click(self, slot):
        if slot.item.sub_category != keys.weapon:
            slot.Activate_Item()
            return

        if self.clicked_item is slot.item and self.double_click_cooldown_handler.value > 0:
            self.clicked_item = None
            self.Move_Weapon(slot)
            return

        self.clicked_item = slot.item
        self.double_click_cooldown_handler.Reset_Cooldown()

    # Moves a weapon between the weapon slots and the item slots
    def Move_Weapon(self, slot):
        target_type = keys.item if slot.type == keys.weapon else keys.weapon
        target = self.inventory.Find_Empty_Slot(target_type)
        if target:
            Move_Items.Move(slot, target)

# DRAG
    def Drop(self, slot, offset):
        target = self.Find_Slot(self.game.mouse.rect_pos_menu())
        if target:
            if not Combine_Items.Combine(slot, target):
                Move_Items.Move(slot, target)
            return

        self.Place_On_Floor(slot, self.World_Pos(offset))

    # Check if the dragged item can be moved to or used on the slot
    def Can_Drop(self, slot):
        return Moving_Items_Rules.Validate_Source_And_Target(self.slot, slot) or Combine_Items.Can_Use_On(self.slot, slot)

    def Place_On_Floor(self, slot, pos):
        item = slot.item
        item.Move(pos)
        if not self.Can_Place(item, pos):
            slot.Move_Item()
            return

        slot.Clear()
        if item.Place_Down(): # False if the item was used up, for example by a shrine
            self.game.item_handler.Add_Item(item)
            item.picked_up = False
            item.Set_Tile()

    def Can_Place(self, item, pos):
        return item.Move_Legal(pos, self.game.player.pos, self.game.tilemap)

    def Render(self, surf, offset):
        if not self.dragging or not self.item:
            return

        for slot in self.inventory.inventory:
            if self.Can_Drop(slot):
                slot.Render_Drop_Highlight(surf)

        pos = self.World_Pos(offset)
        self.item.Move(pos)
        if self.Can_Place(self.item, pos):
            self.item.Render_In_Bounds(self.game.player.pos, pos, surf, offset)
        else:
            self.item.Render_Out_Of_Bounds(self.game.player.pos, pos, surf, offset)
