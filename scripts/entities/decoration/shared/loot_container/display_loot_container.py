from scripts.entities.decoration.shared.loot_container.loot_container import Loot_Container
from scripts.engine.keys.keys import keys
from scripts.engine.utility.cooldown_handler import Cooldown_Handler
from scripts.engine.utility.frame_rate import Frames
import math

# Spawns the items when player gets near and displays it
class Display_Loot_Container(Loot_Container):
    def __init__(self, game, type, pos, size = (32, 32), destructable = False, health = 100, destruction_sound = None, destruction_clatter = 500, max_animation = 0) -> None:
        super().__init__(game, type, pos, size, destructable, health, destruction_sound, destruction_clatter, max_animation)
        self.distance_cooldown_handler = Cooldown_Handler()
        self.radius = 15

        
    def Update(self, delta_time):
        if not self.empty and self.Calculate_Distance(delta_time):
            self.Drop_Loot()
            self.empty = True
        return super().Update(delta_time)

    def Drop_Loot(self):
        pass


    def Calculate_Distance(self, delta_time):
        if self.loot_component.empty:
            return
        
        if not self.distance_cooldown_handler.Update_Cooldown(Frames(delta_time)):
            return False
        # Calculate distance and set the cooldown to the distance to avoid computation
        distance = math.sqrt((self.game.player.pos[0] - self.pos[0]) ** 2 + (self.game.player.pos[1] - self.pos[1]) ** 2)        
        self.distance_cooldown_handler.Set_Cooldown(distance // 10)
        if distance < self.radius * 16:
            return True
        
        return False