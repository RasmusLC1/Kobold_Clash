from scripts.entities.items.weapons.projectiles.projectile import Projectile
from scripts.engine.keys.keys import keys
from scripts.engine.utility.frame_rate import Frames

class Soul_Reap(Projectile):
    def __init__(self, game, pos, damage, speed, shoot_distance, special_attack, direction, entity):
        super().__init__(game, pos, keys.soul_reap, damage, speed, 1, 100, keys.particle, keys.vampiric, shoot_distance=shoot_distance, attack_types=keys.cut, size=(32, 32), add_to_tile=False, max_animation=0)
        self.special_attack = special_attack
        self.entity = entity
        self.direction = direction  # Store the direction vector
        self.delete_countdown = 50
        self.attack_animation_time = 1000
   
    def Save_Data(self):
        pass

    # Can't be picked up, so remove it when it hits something or has flown far enough
    def Reset_Shot(self):
        super().Reset_Shot()
        self.game.item_handler.Remove_Item(self, True)
        return True

    def Shoot(self, delta_time):
        if not self.shoot_speed:
            self.Initialise_Shooting(self.speed)

        # Use the stored direction to move the particle
        distance = self.shoot_speed * Frames(delta_time)
        self.pos = list((
            self.pos[0] + self.direction[0] * distance,
            self.pos[1] + self.direction[1] * distance
        ))

        entity = super().Shoot(delta_time)
        if entity:
            self.Set_Special_Attack(0)
            self.delete_countdown = 1


    def Update_Text_Box(self, hitbox_1, hitbox_2):
        pass

    
    # Own render function since we don't need to compute light
    def Render(self, surf, offset=(0, 0)):

        weapon_image = self.game.assets[self.sub_type][self.animation].convert_alpha()

        surf.blit(weapon_image, (self.pos[0] - offset[0], self.pos[1] - offset[1]))

