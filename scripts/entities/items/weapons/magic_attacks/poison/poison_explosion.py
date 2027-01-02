from scripts.entities.items.weapons.magic_attacks.base_attacks.elemental_explosion import Elemental_Explosion
from scripts.engine.keys.keys import keys
from scripts.engine.utility.cooldown_handler import Cooldown_Handler

class Poison_Explosion(Elemental_Explosion):
    def __init__(self, game, pos, power, entity = None):
        super().__init__(game, keys.poison_explosion, keys.poison, pos, power, 6, 5, 0.1, entity)
        self.poison_cooldown_handler = Cooldown_Handler(0.07)

    def Poison_Entities(self, delta_time):
        if not self.poison_cooldown_handler.Update_Cooldown(delta_time):
            return
        for entity in self.nearby_entities:
            entity.effects.Set_Effect(self.effect, 1)

    def Update_Animation(self, delta_time = 0, movement = (0,0)):
        self.Poison_Entities(delta_time)

        return super().Update_Animation(delta_time, movement)