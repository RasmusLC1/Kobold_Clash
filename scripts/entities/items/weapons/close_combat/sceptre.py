from scripts.entities.items.weapons.weapon import Weapon
from scripts.engine.keys.keys import keys
from scripts.engine.utility.cooldown_handler import Cooldown_Handler

class Sceptre(Weapon):
    def __init__(self, game, pos, damage_type = 'blunt'):
        super().__init__(game, pos, keys.sceptre, 3, 2, 3, 100, 'one_handed_melee', damage_type)
        self.heal_cooldown_handler = Cooldown_Handler(0.15) # Seconds

    def Update(self, delta_time, offset=(0, 0)):
        self.Update_Heal_Cooldown(delta_time)
        return super().Update(delta_time, offset)

    # Handle special attack charge
    def Ability(self):
        if not self.entity:
            return
        
        if self.special_attack <= 0 or not self.equipped or self.heal_cooldown_handler.value > 0:
            # self.Reset_Special_Attack()
            return
        self.Heal_Entity()
        

    def Update_Heal_Cooldown(self, delta_time):
        self.heal_cooldown_handler.Tick(delta_time)
    
    # Initialise the charge logic
    def Heal_Entity(self):
        self.entity.Set_Effect(keys.healing, 5) # Heal for 5 HP
        self.heal_cooldown_handler.Reset_Cooldown()
        self.special_attack = 0
