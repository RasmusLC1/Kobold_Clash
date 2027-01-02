from scripts.entities.items.runes.rune import Rune
from scripts.engine.keys.keys import keys

class Arcane_Hunger_Rune(Rune):
    def __init__(self, game, type, pos, amount, rarity_value):
        super().__init__(game, keys.arcane_hunger_rune, pos, amount, rarity_value)

    def Update(self, delta_time):
        arcane_hunger = self.game.player.Get_Effect(keys.arcane_hunger)
        if not arcane_hunger or not arcane_hunger.effect_strength:
            self.game.player.Set_Effect(self.effect, self.power)
        return super().Update(delta_time)        

    def Remove_Rune_From_Inventory(self):
        self.game.player.effects.Remove_Effect(self.effect)

    def Activate(self):
        pass
    
    def Render_Animation(self, surf, offset):
        pass