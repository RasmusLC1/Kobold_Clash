from scripts.entities.items.loot.valueable.valueable import Valuable
import random
from scripts.engine.keys.keys import keys

class Hunter_Treasure(Valuable):
    def __init__(self, game, type, pos, amount, rarity_value):
        super().__init__(game, type, pos, value=1, amount=amount)

    def Set_Description(self):
        self.description = "Return to\nhunter shrine"
