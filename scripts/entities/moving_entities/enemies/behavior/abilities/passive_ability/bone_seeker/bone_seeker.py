import random
from scripts.entities.moving_entities.enemies.behavior.abilities.passive_ability.passive_ability import Passive_Ability
from scripts.engine.keys.keys import keys
from scripts.engine.utility.cooldown_handler import Cooldown_Handler

class Bone_Seeker(Passive_Ability):
    def __init__(self, game, entity, name):
        super().__init__(game, entity, name)
        self.bones_search_cooldown_handler = Cooldown_Handler()
        self.target_bones_collision_cooldown_handler = Cooldown_Handler(0.83) # Seconds
        self.target_bones = None

    def Save_Data(self):
        super().Save_Data()
        self.entity.saved_data['bones_search_cooldown'] = self.bones_search_cooldown_handler.value
        self.entity.saved_data['target_bones_collision_cooldown'] = self.target_bones_collision_cooldown_handler.value

    def Load_Data(self, data):
        self.bones_search_cooldown_handler.Set_Cooldown(data.get('bones_search_cooldown', 0))
        self.target_bones_collision_cooldown_handler.Set_Cooldown(data.get('target_bones_collision_cooldown', 0))
        return super().Load_Data(data)

    def Update(self, delta_time):
        self.Update_Bones_Timers(delta_time)
        self.Search_For_Bones()
        self.Bones_Collision_Check()

    def Update_Bones_Timers(self, delta_time):
        self.bones_search_cooldown_handler.Tick(delta_time)
        self.target_bones_collision_cooldown_handler.Tick(delta_time)

    def Search_For_Bones(self):
        if self.bones_search_cooldown_handler.value > 0:
            return
            
        self.bones_search_cooldown_handler.Set_Cooldown(random.randint(2, 4))
        
        # Optimization: If we already have a target, don't spam the pathfinding queue with a new request
        if self.target_bones:
            return

        nearby_bones = self.game.tilemap.Search_Nearby_Tiles_For_Type(5, self.entity.pos, keys.bones, self.entity.ID)
        
        if not nearby_bones:
            return
            
        self.entity.locked_on_target = False
        self.game.enemy_handler.Add_To_Pathfinding_Queue(self.entity, nearby_bones[0].pos)
        self.target_bones = nearby_bones[0]

    def Bones_Collision_Check(self):
        if not self.target_bones:
            return
            
        # Delta-time based throttle for collision processing performance
        if self.target_bones_collision_cooldown_handler.value > 0:
            return
        
        self.target_bones_collision_cooldown_handler.Reset_Cooldown()
        
        # Edge Case Safety: Check if the bone target was cleaned up or destroyed by something else
        if hasattr(self.target_bones, 'is_destroyed') and self.target_bones.is_destroyed:
            self.target_bones = None
            return

        # Verify physical contact before triggering the effect
        if self.entity.rect().colliderect(self.target_bones.rect()):
            self.Consume_Bones()

    def Consume_Bones(self):
        """Hook method: To be overridden by child classes."""
        pass