from scripts.entities.items.weapons.magic_attacks.base_attacks.elemental_explosion import Elemental_Explosion
from scripts.engine.keys.keys import keys
from scripts.engine.utility.cooldown_handler import Cooldown_Handler

class Poison_Cloud(Elemental_Explosion):
    def __init__(self, game, pos, power, entity = None):
        super().__init__(game, keys.poison_cloud, keys.poison, pos, power, 4, 3, 0.4, entity)
        self.poison_cooldown_handler = Cooldown_Handler(0.07)
        self.delete_countdown = self.max_animation * self.animation_cooldown_max * max(self.power // 2, 1)


    def Poison_Entities(self, delta_time):
        if not self.poison_cooldown_handler.Update_Cooldown(delta_time):
            return
        for entity in self.nearby_entities:
            entity.effects.Set_Effect(self.effect, 1)



    def Update_Delete_Countdown(self, delta_time):
        self.delete_countdown = max(0, self.delete_countdown - delta_time)

    def Update(self, delta_time, update_pos = True):
        if update_pos:
            self.pos = list(self.entity.rect().center)
        self.Poison_Entities(delta_time)
        return super().Update(delta_time)
