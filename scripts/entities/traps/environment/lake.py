from scripts.entities.traps.trap import Trap
from scripts.engine.keys.keys import keys

import random


# Shared by water and ice. The type is used to spawn the trap,
# and the sub category is the depth, which decides the sprite and the strength
class Lake(Trap):
    DEPTHS = {} # Sub category : strength of the effect

    def __init__(self, game, pos, type, max_animation=0, animation_cooldown_max=0):
        super().__init__(game, pos, type, max_animation=max_animation, animation_cooldown_max=animation_cooldown_max)
        self.Set_Sub_Category(random.choice(list(self.DEPTHS)))

    # Tiles next to each other belong to the same lake and get the same depth
    def On_Placed(self):
        if not self.tile:
            return
        for tile in self.tile.neighbor_tiles:
            if tile.trap and tile.trap.trap_type == self.trap_type:
                self.Set_Sub_Category(tile.trap.sub_category)
                return

    def Set_Sub_Category(self, sub_category):
        self.sub_category = sub_category
        self.strength = self.DEPTHS[sub_category]
        self.Set_Sprite()

    def Set_Sprite(self, key=None):
        if key is None and self.sub_category in self.DEPTHS:
            key = self.sub_category
        return super().Set_Sprite(key)

    def Save_Data(self):
        super().Save_Data()
        self.saved_data[keys.sub_category] = self.sub_category

    def Load_Data(self, data):
        super().Load_Data(data)
        self.Set_Sub_Category(data[keys.sub_category])
