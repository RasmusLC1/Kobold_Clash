from scripts.entities.items.weapons.projectiles.projectile import Projectile
from scripts.engine.keys.keys import keys
from scripts.engine.utility.cooldown_handler import Cooldown_Handler

class Spider_Web_Projectile(Projectile):
    def __init__(self, game, pos, type, damage, speed, shoot_distance, weapon_class, special_attack, direction, entity):
        super().__init__(game, pos, type, damage, speed, 2, 40, weapon_class, keys.blunt, shoot_distance, keys.cut, (5, 5), False)
        self.special_attack = special_attack
        self.entity = entity
        self.attack_direction = direction  # Store the direction vector
        self.target_hit_cooldown_handler = Cooldown_Handler(2)
        self.delete_countdown = 2
        self.pickup_allowed = False
        self.attack_animation_max = 3
        self.attack_animation_time = shoot_distance // self.attack_animation_max

    def Update_Text_Box(self, hitbox_1, hitbox_2):
        pass

    def Shoot(self, delta_time):
        if not self.shoot_speed:
            self.Initialise_Shooting(self.speed)
        if self.target_hit_cooldown_handler.value > 0:
            if self.target_hit_cooldown_handler.Tick(delta_time):
                self.Set_Special_Attack(0)
            return

        entity = super().Shoot(delta_time)
        self.Entity_Collision_Detection(entity)

    def Entity_Collision_Detection(self, entity):
        # entity = self.Attack_Collision_Check_Projectile()
        if entity:
            entity.Set_Effect(keys.snare, 3)
            self.animation = self.attack_animation_max
            self.pos = list(entity.pos)
            return True
        
        return False


    def Reset_Shot(self):
        self.target_hit_cooldown_handler.Reset_Cooldown()
        self.delete_countdown = 2
        
