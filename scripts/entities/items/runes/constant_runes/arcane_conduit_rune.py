from scripts.entities.items.runes.rune import Rune
from scripts.engine.keys.keys import keys

class Arcane_Conduit_Rune(Rune):
    def __init__(self, game, type, pos, amount, rarity_value):
        super().__init__(game, keys.arcane_conduit_rune, pos, amount, rarity_value)

    def Update(self, delta_time):
        arcane_conduit = self.game.player.Get_Effect(keys.arcane_conduit)
        if not arcane_conduit or not arcane_conduit.effect_strength:
            self.game.player.Set_Effect(self.effect, self.power)
        return super().Update(delta_time)        

    def Remove_Rune_From_Inventory(self):
        self.game.player.effects.Remove_Effect(self.effect)

    def Activate(self):
        pass
    
    def Render_Animation(self, surf, offset):
        pass