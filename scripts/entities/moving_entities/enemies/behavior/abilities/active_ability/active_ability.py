from scripts.entities.moving_entities.enemies.behavior.abilities.ability import Ability
from scripts.engine.keys.keys import keys
import time

# Increases speed when enemy spots the player
class Active_Ability(Ability):
    def __init__(self, game, entity, name, can_attack_while_triggered=False):
        super().__init__(game, entity, name, can_attack_while_triggered, is_passive=False)

    def _Reset_Attack(self):
        self._Set_Cooldown()

    # Ends the ability, which can trigger again after COOLDOWN_TIME seconds
    def _Set_Cooldown(self):
        self.ability_cooldown_handler.Set_Cooldown(self.COOLDOWN_TIME)
        self.last_cooldown_update = time.time()

    def Update_Cooldown(self):
        current_time = time.time()
        elapsed = current_time - self.last_cooldown_update
        self.last_cooldown_update = current_time
        return self.ability_cooldown_handler.Tick(elapsed)

    # Prevents constant trigger checks
    def Check_Trigger_Cooldown(self, delta_time):
        return self.trigger_cooldown_handler.Update_Cooldown(delta_time)