from scripts.entities.traps.trap import Trap
from scripts.engine.keys.keys import keys
from scripts.engine.utility.cooldown_handler import Cooldown_Handler
from ..traps.shared.shared_registry import register_trap
import random

@register_trap(keys.lava_env) # Low value as this needs to be spawned as lakes
class Lava(Trap):
    def __init__(self, game, pos):
        super().__init__(game, pos, keys.lava_env, max_animation=2, animation_cooldown_max=0.5)
        self.light_level = 10
        self.light_source = self.game.light_handler.Add_Light(self.pos, self.light_level, self.tile)
        self.fire_particle_cooldown_handler = Cooldown_Handler()
        self.slow_amount = 4
        
        

    def Apply_Entity_Effect(self, entity):
        wet_effect = entity.Get_Effect(keys.wet)
        if wet_effect.effect_strength:
            wet_effect.Decrease_Effect()
            return
        entity.Damage_Taken(5, (keys.fire, 3))


    def Spawn_Fire_Particle(self, delta_time):
        if not self.fire_particle_cooldown_handler.Update_Cooldown(delta_time):
            return
        self.fire_particle_cooldown_handler.Set_Cooldown(random.uniform(1, 2))
        self.game.particle_handler.Activate_Particles(random.randint(1, 2), keys.fire_particle, self.rect().center)
