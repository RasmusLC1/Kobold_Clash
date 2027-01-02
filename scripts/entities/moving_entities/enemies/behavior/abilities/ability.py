from scripts.engine.keys.keys import keys
from scripts.engine.utility.cooldown_handler import Cooldown_Handler
import time

class Ability():
    COOLDOWN_TIME = 10
    
    def __init__(self, game, entity, name, can_attack_while_triggered, is_passive):
        self.game = game
        self.entity = entity
        self.name = name
        self.ability_cooldown_handler = Cooldown_Handler(self.COOLDOWN_TIME)
        self.last_cooldown_update = time.time()
        self.trigger_cooldown_handler = Cooldown_Handler(1)
        self.can_attack_while_triggered = can_attack_while_triggered
        self.is_passive = is_passive
    

    def Save_Data(self):
        self.entity.saved_data['cooldown'] = self.ability_cooldown_handler.value
        self.entity.saved_data['trigger_cooldown'] = self.trigger_cooldown_handler.value


    def Load_Data(self, data):
        self.ability_cooldown_handler.Set_Cooldown(data['cooldown'])
        self.trigger_cooldown_handler.Set_Cooldown(data['trigger_cooldown'])

    # Returns the cooldown time before another special attack 
    def Activate(self):
        pass


    def _Reset_Attack(self):
        pass
    
    def _Set_Cooldown(self):
        pass

    def Get_Cooldown(self):
        return self.ability_cooldown_handler.value
    
    def Update_Cooldown(self):
        return True
    
    def On_Clatter_Heard(self, clatter_pos):
        pass
    
    # Preents constant trigger checks
    def Check_Trigger_Cooldown(self, delta_time):
        return True
    
    def Update(self, delta_time) -> bool:
        pass

    # Check if the ability is triggered
    def Check_If_Trigger(self) -> bool:
        pass

    # Returns True if attacking while triggered allowed, if not if cooldown is greater than 0
    def Check_If_Attack_Allowed(self):
        return self.can_attack_while_triggered
    

    # Intercept, modify, and return damage calculations
    def Damage_Taken(self, damage, effect, direction, attacker):
        return damage
    
    def Render_Symbol(self, surf, offset):
        pass

    # Draw passive visual UI overlays
    def Render(self, surf, offset):
        pass