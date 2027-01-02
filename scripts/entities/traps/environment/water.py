from scripts.engine.keys.keys import keys
from ..traps.shared.shared_registry import register_trap
from .lake import Lake

@register_trap(keys.water_env) # no probablity as this needs to be spawned as lakes
class Water(Lake):
    # How much it slows
    DEPTHS = {
        keys.shallow_water_env: 2,
        keys.medium_water_env: 4,
        keys.deep_water_env: 8,
    }

    def __init__(self, game, pos, type):
        super().__init__(game, pos, type, max_animation=2, animation_cooldown_max=0.4)

    def Apply_Entity_Effect(self, entity):
        # Effects are added together, so only add what is missing.
        # Otherwise every tile the entity touches would slow it further
        missing_slow = self.strength - entity.Get_Effect_Strength(keys.slow)
        if missing_slow > 0:
            entity.Set_Effect(keys.slow, missing_slow)
        entity.Set_Effect(keys.wet, 2)
