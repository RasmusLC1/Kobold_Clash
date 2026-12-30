from scripts.entities.traps.trap import Trap
from scripts.engine.keys.keys import keys
from scripts.entities.items.weapons.magic_attacks.fire.fire_explosion import Fire_Explosion
from .crystal_cavern_registry import register_trap
from scripts.engine.utility.rect_handler import Rect_Handler
import random

CLATTER_RANGE = 500
DEFAULT_TRIGGER_RADIUS = 10  # Pixels padded around each side of the crystal

# Mimics a normal light crystal but explodes if you get to close
@register_trap(keys.unstable_crystal, 10.1)
class Unstable_Crystal(Trap):
    def __init__(self, game, pos):
        self.damage = 5
        self.center = pos
        version = random.randint(1, 5)
        rendered_image = str(keys.glowing_crystal) + '_' + str(version)

        # 1. Base initialization first to get self.size
        super().__init__(game, pos, rendered_image, max_animation=5,
                         animation_cooldown_max=1.2)


        self.Configure_Rect_Handlers()

        # 3. Handle lighting/effects after attributes are bound
        self.light_strength = 9
        self.Add_Light()

    def Configure_Rect_Handlers(self):
        explosion_size = int(self.size[0] + DEFAULT_TRIGGER_RADIUS * 2)
        warning_size = self.size[0] + (DEFAULT_TRIGGER_RADIUS * 10) * 2
        self.explosion_rect_handler = Rect_Handler(explosion_size, explosion_size)
        self.warning_rect_handler = Rect_Handler(warning_size, warning_size)

    def Update(self, delta_time):
        self.Check_Entity_Distance()
        return super().Update(delta_time)

    # Visual indicator that the crystal is unstable
    def Check_Entity_Distance(self):
        nearby_entities = self._Get_Nearby_Entities(self)
        if not self._Twitch(nearby_entities):
            return
        
        self._Check_If_Explode(nearby_entities)

    def _Get_Nearby_Entities(self, nearby_entities):
        nearby_enemies = self.game.enemy_handler.Find_Nearby_Enemies(self, 4)
        nearby_enemies.append(self.game.player)
        return nearby_enemies

    def _Twitch(self, nearby_entities):
        for entity in nearby_entities:
            if entity.Get_Effect(keys.silence): # Silent player does not disrupt crystal
                continue
            if not entity.rect().colliderect(self.warning_rect()):
                continue
            new_x_pos = self.center[0] + random.randint(-1, 1)
            new_y_pos = self.center[1] + random.randint(-1, 1)
            self.Set_Position((new_x_pos, new_y_pos))
            return True
        return False

    # Expanded rect using the trigger radius
    def explosion_rect(self):
        return self._Centered_Rect(self.explosion_rect_handler)

    def warning_rect(self):
        return self._Centered_Rect(self.warning_rect_handler)

    # Rect_Handler places its rect at the top left corner, so move it to the crystal's center
    def _Centered_Rect(self, rect_handler):
        rect = rect_handler.rect(self.pos)
        rect.center = self.rect().center
        return rect

  
    def Add_Entity(self, entity):
        pass
    
    def _Check_If_Explode(self, nearby_entities):
        
        for entity in nearby_entities:
            print(entity)
            if not self.explosion_rect().colliderect(entity.rect()):
                continue
            self.Explode()
            return True
        return False

    def Explode(self):
        self.Generate_Sound(keys.fire_explosion, 0.3, CLATTER_RANGE)
        
        # Spawn explosion at crystal location
        fire_explosion = Fire_Explosion(self.game, self.pos, self.damage)
        self.game.item_handler.Add_Item(fire_explosion)
        self.game.light_handler.Remove_Light(self.light_source)

        # Safe removal via trap handler
        self.game.trap_handler.Remove_Trap(self)


    def Add_Light(self):
        self.light_source = self.game.light_handler.Add_Light(self.pos, self.light_strength, self.tile)
        self.light_level = self.game.light_handler.Initialise_Light_Level(self.tile)