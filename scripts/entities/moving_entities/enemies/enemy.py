from scripts.entities.moving_entities.moving_entity import Moving_Entity
from scripts.entities.textbox.enemy_textbox import Enemy_Textbox
from scripts.entities.decoration.shared.bones.bones import Bones 
from scripts.entities.moving_entities.enemies.behavior.intent_manager import Intent_Manager
from scripts.engine.keys.keys import keys
from scripts.engine.utility.cooldown_handler import Cooldown_Handler
from scripts.entities.moving_entities.enemies.attribute_distributor.attribute_distributor import Attribute_Distributor
from .behavior.pausing import Pause_Handler

import math
import pygame
import random


class Enemy(Moving_Entity):
    intent_manager_class = Intent_Manager 

    def __init__(self, game, pos, type, is_elite=False):

        # 1. Fetch the Profile (Contains scaled stats AND animation info)
        stats = Attribute_Distributor.Get_Enemy_Profile(type, game.depth, is_elite)

        self.max_weapon_charge = max(0.1, 1 - ((stats.agility + stats.stamina) / 20))
        self.soul_value = stats.souls
        
        # 2. Call super().__init__ using the clean attributes
        super().__init__(
            game, str(type), keys.enemy, pos, stats.size,
            stats.health,
            stats.strength,
            stats.speed,
            stats.agility,
            stats.intelligence,
            stats.stamina,
            stats.sub_category
        )
        
        self.Set_Description()
        
        # --- Animation Setup ---
        self.animation_handler.Set_Animation_Num_Max(keys.run, stats.run_animation)
        self.animation_handler.Set_Animation_Num_Max(keys.idle, stats.idle_animation)
        self.animation_handler.Set_Animation_Num_Max(keys.attack, stats.attack_animation)
        self.animation_handler.Set_Animation('running')


        # --- Combat & AI State ---
        self.alert_cooldown_handler = Cooldown_Handler()
        self.active_weapon = None
        self.charge = 0
        self.damaged = False 

        self.distance_to_target = 9999
        self.distance_to_player = 9999 # Not the same as the target, on patrol that is the destination
        self.target = self.game.player.pos
        self.target_spotted = False
        self.attack_distance = self.size[0] * 2 
        self.distance_calculation_cooldown_handler = Cooldown_Handler()
        self.on_patrol = False
        self.pause_handler = Pause_Handler(self)

        self.locked_on_target = 0 
        self.attack_symbol_offset = 20
        self.health_bar = self.game.assets[keys.health_bar]

        # 4. Initialize Intent Manager using the clean behavior and ability strings
        self.intent_manager = self.intent_manager_class(
            game, self, stats.path_finding_strategy, 
            stats.behavior, self.max_weapon_charge
        )
        self.Set_Ability(stats.ability)
        self.Set_Description()

    
    def Save_Data(self):
        super().Save_Data()
        self.intent_manager.Save_Data()
        self.saved_data['alert_cooldown'] = self.alert_cooldown_handler.value
        self.saved_data['distance_to_player'] = self.distance_to_target
        self.saved_data['charge'] = self.charge
        self.saved_data['locked_on_target'] = self.locked_on_target
        self.saved_data['target'] = self.target


    def Load_Data(self, data):
        super().Load_Data(data)
        self.intent_manager.Load_Data(data)
        self.alert_cooldown_handler.Set_Cooldown(data['alert_cooldown'])
        self.distance_to_target = data['distance_to_player']
        self.charge = data['charge']
        self.locked_on_target = data['locked_on_target']
        self.target = data['target']


    def Update(self, tilemap, delta_time, movement=(0, 0)):
        # 1. Calculate player distance states
        self.Calculate_Distance_To_Player(delta_time)
        
        # 2. Run AI logic FIRST (This updates self.movement.direction via Calculate_Path_Segment)
        self.intent_manager.Update_Intent(delta_time)
        
        # Pausing overrides whatever direction the AI picked
        self.pause_handler.Update_Pause(delta_time)

        # 3. Grab the freshly calculated AI direction vector
        movement = self.movement.direction
        
        # 4. Pass it down to the engine physics/movement handlers
        super().Update(tilemap, delta_time, movement)

        # 5. Handle post-movement updates
        self.movement.Set_Direction_Holder()
        self.Update_Alert_Cooldown(delta_time)
        self.Update_Locked_On_Target(delta_time)
        self.Set_Damaged(False)
        self.Reset_Max_Speed()

    
    def On_Clatter_Heard(self, clatter_pos):
        self.intent_manager.On_Clatter_Heard(clatter_pos)


    

    def Calculate_Distance_To_Player(self, delta_time):
        if not self.distance_calculation_cooldown_handler.Update_Cooldown(delta_time):
            return
         
        # randomise time to prevent simultaneous updates
        self.distance_calculation_cooldown_handler.Set_Cooldown(random.uniform(0.2, 0.3))
        player_pos = self.game.player.pos
        self.distance_to_player = math.hypot(player_pos[0] - self.pos[0], player_pos[1] - self.pos[1])
        if not self.target:
            return
        
        self.distance_to_target = math.sqrt((self.target[0] - self.pos[0]) ** 2 + (self.target[1] - self.pos[1]) ** 2)


    # Go after the player instead of the current target, for example the patrol destination
    def Target_Player(self):
        self.Set_Target(self.game.player.pos)
        self.distance_to_target = self.distance_to_player

    def Set_Charge_To_Max(self):
        self.charge = self.max_weapon_charge
    
    def Has_Seen_Player(self):
        return self.intent_manager.Has_Seen_Player()

    def Needs_Sight(self):
        return self.intent_manager.Needs_Sight()

    def Movement_Strategy(self, delta_time):
        return self.intent_manager.Movement_Strategy(delta_time)
    
    def Set_Active_Weapon(self, weapon):
        self.active_weapon = weapon

    def Update_Alert_Cooldown(self, delta_time):
        self.alert_cooldown_handler.Tick(delta_time)



    def Set_Alert_Cooldown(self, amount):
        self.alert_cooldown_handler.Set_Cooldown(amount)

    def Find_New_Path(self):
        self.pause_handler.Stop_Pause()
        self.intent_manager.Find_New_Path()

    def Set_Direction(self, direction):
        self.movement.Set_Direction(direction)
        

    def Update_Locked_On_Target(self, delta_time):
        if not self.locked_on_target:
            return
        self.locked_on_target = max(0, self.locked_on_target - delta_time)
    
    def Set_Locked_On_Target(self, value):
        self.locked_on_target = value
        
    def Damage_Taken(self, damage, effect = (keys.slash, 0), direction = (0, 0), attacker = None):
        # Adjusts damage taken based on abilities
        final_damage = self.intent_manager.Damage_Taken(damage, effect, direction, attacker)
        
        if final_damage > 0:
            self.Spawn_Damaged_Particles()
            self.Set_Damaged(True)
            self.pause_handler.Stop_Pause()
        
        # Pass final modified damage downward to subtract from entity HP
        if not super().Damage_Taken(final_damage, effect, direction, attacker):
            return False # Entity survived
        
        self.Delete() # Entity died
        return True
    
    # Used to check if enemy is damaged this tick
    def Set_Damaged(self, state):
        self.damaged = state

    
    def Delete(self, generate_soul = True):
        if self.health > 0:
            return False
        
        self.Spawn_Bones()
        self.Drop_Loot()
        self.game.enemy_handler.Delete_Enemy(self)
        self.game.entities_render.Remove_Entity(self)
        if self.distance_to_target < 300 and generate_soul:
            self.game.player.Increase_Souls(self.soul_value)
        super().Delete()
        return True


    def Set_Action(self, movement = None):
        if self.distance_to_target > 300 :
            return
        
        if self.charge > 0:
            self.animation_handler.Set_Animation(keys.attack)
        elif self.movement.frame_movement:  # Updated to look inside movement component
            self.animation_handler.Set_Animation('running')
        else:
            self.animation_handler.Set_Animation('idle')


    def Spawn_Damaged_Particles(self):
        self.game.particle_handler.Activate_Particles(10, keys.blood_particle, self.rect().center, random.uniform(0.2, 0.5))


    def Spawn_Bones(self):
        bones = Bones(self.game, self.pos, self.type)
        self.game.decoration_handler.Add_Decoration(bones)
        return

    def Drop_Loot(self):
        loot_weights = {keys.passive : 0.05,
                        keys.key : 0.2,
                        keys.bomb : 0.4,
                        keys.potion : 0.5,
                        keys.revive : 0.05,
                        keys.utility : 0.1,
                        keys.curse : 0.1,
                        keys.valuable : 2.0,
                        keys.nothing : 3.0}
        
        loot_types = list(loot_weights.keys())
        weight_values = [loot_weights[loot_type] for loot_type in loot_types]
        loot_type = random.choices(loot_types, weight_values, k=1)[0]

        if loot_type == keys.nothing:
            return
        
        self.game.item_handler.Spawn_Item_By_Type(loot_type, self.pos)
    

    def Set_Description(self):
        self.description = (
                            f"health {self.health}\n"
                            f"increase_strength {self.strength}\n"
                            f"speed {self.agility}\n"
                        )

    
    def Set_Attack_Direction(self):
        if not self.charge > 0:
            self.attack_direction = (0, 0)
            return
        super().Set_Attack_Direction()

    def Improve_Weapon(self, effect, amount):
        if not self.active_weapon:
            print("FAILED TO IMPROVE WEAPON, ", effect, self.type)
            return

        self.active_weapon.Set_Damage(effect, amount)

        
    def Set_Text_Box(self):
        self.text_box = Enemy_Textbox(self)


    def Future_Rect(self, direction):
         return pygame.Rect(self.pos[0] + direction[0]*32, self.pos[1] + direction[1]*32, self.size[0], self.size[1])

    
    # RENDER FUNCTIONS
    def Render(self, surf, offset = (0,0)):
        if not super().Render(surf, offset):
            return False
        
        if self.active <= 100: # Invisibility has lower limit of 100 active for level 1
            return False
        
        self.Render_Health_Bar(surf, offset)
        self.Render_Attacking_Symbol(surf, offset)
        self.intent_manager.Render_Abilities(surf, offset) # Function to render all passive abilities
        return True

    
    def Get_Health_Index(self):
        if self.health == self.max_health:
            return 0
        health_fraction = self.health / self.max_health
        health_index = max(-1, min(int((1 - health_fraction) * 9), 9))
        return health_index


    def Render_Health_Bar(self, surf, offset = (0,0)):
        health_index = self.Get_Health_Index()
        health_bar = self.health_bar[health_index]
        surf.blit(health_bar, (self.rect().left - offset[0], self.rect().bottom - offset[1] - self.size[1] // 2 + 4))


    def Equip_Weapon(self, weapon):
        if not weapon:
            return False

        weapon.Pickup_Reset_Weapon(self)
        weapon.Set_Equip(True, self)
        self.Set_Active_Weapon(weapon)

        self.active_weapon.render = False
        del(weapon)
        return True
    

    def Trigger_Attack(self):
        self.Trigger_Basic_Attack()
        self.intent_manager.Reset_Attack()


    def Trigger_Basic_Attack(self):
        if not self.active_weapon:
            return
        
        self.active_weapon.Set_Attack()
    

    def Set_Charge(self, charge):
        self.charge = charge


    def Pause(self, seconds):
        return self.pause_handler.Pause(seconds)

    def Is_Paused(self):
        return self.pause_handler.Is_Paused()


    def Set_Ability(self, ability_name):
        self.intent_manager.Set_Ability(ability_name)

    def Set_Retreat(self):
        return self.intent_manager.Set_Retreat()
    
    def Trigger_Instant_Attack(self):
        return self.intent_manager.Trigger_Instant_Attack()
    
    def Reset_Attack_Speed(self):
        return self.intent_manager.Reset_Attack_Speed()
    
    def Set_Behavior_Pattern(self, pattern):
        return self.intent_manager.Set_Behavior_Pattern(pattern)
    
    def Set_Max_Weapon_Charge(self, amount):
        self.max_weapon_charge = amount

    def Set_target_spotted(self, state):
        if state and not self.target_spotted:
            self.pause_handler.Stop_Pause()
        self.target_spotted = state

    def Reset_Behavior(self):
        self.intent_manager.Reset_Behavior()

    def Set_On_Patrol(self, state):
        self.on_patrol = state


    def Render_Attacking_Symbol(self, surf, offset = (0,0)):
        if self.charge < 0:
            return
        exclamation_mark = self.game.assets['exclamation_mark'][0]
        
        normalized_charge = min(self.charge / self.max_weapon_charge, 1)
        alpha_value = int(50 + (normalized_charge * (255 - 50)))

        exclamation_mark.set_alpha(alpha_value)
        surf.blit(exclamation_mark, (self.rect().left - offset[0], self.rect().top - offset[1] - self.attack_symbol_offset))