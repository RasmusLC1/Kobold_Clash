import pygame
from scripts.engine.keys.keys import keys
from scripts.engine.utility.rect_handler import Rect_Handler

LIGHT_GREY = (211, 211, 211)
BLACK = (0, 0, 0)
GOLD = (255, 215, 0)
GREEN = (80, 220, 100)

class Inventory_Slot():
    def __init__(self, game, pos, type, size, index, accepts, key = None, background = None):
        self.game = game
        self.pos = pos
        self.type = type
        self.size = size
        self.index = index
        self.accepts = accepts # Item sub categories that fit in the slot
        self.key = key # Keyboard shortcut
        self.item = None
        self.dragged = False # The item is drawn at the mouse instead
        self.border_color = BLACK
        self.rect_handler = Rect_Handler(self.size[0], self.size[1])
        self.background = pygame.transform.scale(background, size) if background else None
        self.Setup_Inventory_Texture()

    def Setup_Inventory_Texture(self):
        self.box_surface = pygame.Surface(self.size)
        self.box_surface.fill(LIGHT_GREY)
        self.box_surface.set_alpha(179)

    def Set_Dragged(self, state):
        self.dragged = state

    # Highlight the slot, used for the active weapon
    def Set_Highlight(self, state):
        self.border_color = GOLD if state else BLACK

    def Accept(self, item):
        return item.sub_category in self.accepts

    def Add_Item(self, item):
        if not item or not self.Accept(item):
            return False

        self.item = item
        self.item.active = True
        self.item.picked_up = True
        self.item.Set_Inventory_Index(self.index)
        self.Move_Item()
        return True

    def Move_Item(self):
        self.item.Move((self.pos[0] + 5, self.pos[1] + 5))

    def Clear(self):
        self.item = None
        self.dragged = False

    def Activate_Item(self):
        if not self.item:
            return

        self.item.Activate()
        self.Check_Item_Durability()

    def Check_Item_Durability(self):
        if not self.item or self.item.durability > 0:
            return

        self.game.item_handler.Remove_Item(self.item, True)
        self.Clear()

    def Update(self, delta_time):
        if self.item and self.item.sub_category == keys.loot:
            self.item.Update_In_Inventory()

        # Weapons are updated by the player, and loot can be used up above
        if self.item and self.item.sub_category != keys.weapon:
            self.item.Update(delta_time)

        if self.item:
            self.item.Update_Animation(delta_time)

    def rect(self):
        return self.rect_handler.rect(self.pos)

    def Render(self, surf):
        surf.blit(self.box_surface, self.pos)
        pygame.draw.rect(surf, self.border_color, self.rect(), 1)

        if not self.item:
            if self.background:
                surf.blit(self.background, self.pos)
            return

        # Renders the item cooldown
        if self.item.clicked:
            self.item.Render_Active(surf, self.game.render_scroll)

        if self.dragged:
            return

        self.item.Render_Inventory(surf, self.pos, self.size)
        self.Render_Key(surf)
        if self.item.amount > 1:
            self.Render_Item_Amount(surf)

    # Shows that the dragged item can be dropped here
    def Render_Drop_Highlight(self, surf):
        pygame.draw.rect(surf, GREEN, self.rect(), 2)

    # Render the amount of an item
    def Render_Item_Amount(self, surf):
        self.game.default_font.Render_Word(surf,
            str(self.item.amount) + '/' + str(self.item.max_amount),
            (self.pos[0], self.pos[1] + 25),
            keys.font_small
        )

    # Render the keyboard shortcut
    def Render_Key(self, surf):
        if not self.key:
            return
        self.game.default_font.Render_Word(surf, self.key, self.pos)
