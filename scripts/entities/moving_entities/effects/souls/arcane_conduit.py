from scripts.entities.moving_entities.effects.effect import Effect
from scripts.engine.keys.keys import keys
from ..player.player_registry import register_effect

@register_effect(keys.arcane_conduit)
# Reduce the cost runes
class Arcane_Conduit(Effect):
    def __init__(self, entity):
        description = 'Reduces Rune cost'
        super().__init__(entity, keys.arcane_conduit, 0, 0, (3, 4), description)

    
    #set Fire effect
    def Set_Effect(self, effect_time, permanent = False):
        self.effect_strength = effect_time
        self.entity.Set_Arcane_Conduit(self.effect_strength)
        return True
    
    def Remove_Effect(self, reduce_permanent=0):
        value =  super().Remove_Effect(reduce_permanent)
        self.entity.Set_Arcane_Conduit(self.effect_strength)
        return value
    
    