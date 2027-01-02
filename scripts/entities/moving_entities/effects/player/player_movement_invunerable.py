from scripts.entities.moving_entities.effects.effect import Effect
from scripts.engine.keys.keys import keys
from .player_registry import register_effect

@register_effect("player_movement_invunerable")
# Immune to damage while rolling, dashing or stepping back
class Player_Movement_Invunerable(Effect):
    def __init__(self, entity):
        super().__init__(entity, "player_movement_invunerable", 0, 0, (0.5, 0.8), '')
        self.entity_health_holder = entity.health

    
    # Lasts until the next update, player movement sets it again every frame
    def Set_Effect(self, effect_time, permanent = False):
        if self.effect_strength:
            return False
        self.entity_health_holder = self.entity.health
        self.effect_strength = effect_time
        return True

    # Undo the damage at once, otherwise a deadly hit would still kill the player
    def Damage_Taken(self, damage, attacker):
        self.entity.Set_Health(self.entity_health_holder)
    
    def Update_Effect(self, delta_time):
        if not super().Update_Effect(delta_time):
            return False

        
        if self.entity.health < self.entity_health_holder:
            self.entity.health = self.entity_health_holder
    
        self.entity_health_holder = self.entity.health
        return False