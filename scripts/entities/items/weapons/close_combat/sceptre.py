from scripts.entities.items.weapons.weapon import Weapon
from scripts.engine.keys.keys import keys

class Sceptre(Weapon):
    def __init__(self, game, pos, damage_type = 'blunt'):
        super().__init__(game, pos, keys.sceptre, 3, 2, 3, 100, 'one_handed_melee', damage_type)
        self.heal_cooldown = 0

    def Update(self, delta_time, offset=(0, 0)):
        self.Update_Heal_Cooldown(delta_time)
        return super().Update(delta_time, offset)

    # Handle special attack charge
    def Ability(self):
        if not self.entity:
            return
        
        if self.special_attack <= 0 or not self.equipped or self.heal_cooldown:
            # self.Reset_Special_Attack()
            return
        self.Heal_Entity()
        

    def Update_Heal_Cooldown(self, delta_time):
        if not self.heal_cooldown:
            return
        self.heal_cooldown = max(0, self.heal_cooldown - delta_time)
    
    # Initialise the charge logic
    def Heal_Entity(self):
        self.entity.Set_Effect(keys.healing, 5) # Heal for 5 HP
        self.heal_cooldown = 0.15 # Seconds
        self.special_attack = 0
