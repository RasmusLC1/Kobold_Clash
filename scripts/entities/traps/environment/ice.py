from scripts.engine.keys.keys import keys
from ..traps.shared.shared_registry import register_trap
from .lake import Lake


@register_trap(keys.ice_env) # No value as this needs to be spawned as lakes
class Ice(Lake):
    # How slippery it is
    DEPTHS = {
        keys.shallow_ice_env: 2,
        keys.medium_ice_env: 4,
        keys.deep_ice_env: 8,
    }
    effect_cooldown = 0.1 # Applied continuously while the entity stands on the ice

    def Apply_Entity_Effect(self, entity):
        entity.On_Ice(self.strength)
