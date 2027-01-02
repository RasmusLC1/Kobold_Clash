from scripts.entities.items.runes.projectile_rune import Projectile_Rune
from scripts.entities.items.weapons.magic_attacks.vampiric.soul_reap_shooter import Soul_Reap_Shooter
from scripts.engine.keys.keys import keys

class Soul_Reap_Rune(Projectile_Rune):
    def __init__(self, game, type, pos, amount, rarity_value):
        super().__init__(game, keys.soul_reap_rune, pos, amount, rarity_value)
        self.activate_cooldown_handler.max_value = 2
        self.soul_reap_shooter = Soul_Reap_Shooter(game, self.game.player)


    def Generate_Projectile(self):
        self.soul_reap_shooter.Spawn_Soul_Reap(self.game.player, self.power * 10)
        self.Set_Activate_Cooldown()
        self.Reset_Charge()
        return
