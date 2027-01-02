from scripts.entities.items.weapons.projectiles.projectile import Projectile
from scripts.engine.keys.keys import keys
from scripts.engine.utility.frame_rate import Frames


class Arrow(Projectile):
    def __init__(self, game, pos, amount = 1, direction = (0,0), damage_type = 'slash', add_arrow_to_tile = True):
        super().__init__(game, pos, keys.arrow, damage=3, speed=6, range=8, max_charge_time=10, weapon_class=keys.arrow,  effect=damage_type, shoot_distance=50, max_animation=0, amount=amount, add_to_tile=add_arrow_to_tile)
        self.direction = direction  # Store the direction vector

    def Load_Data(self, data):
        super().Load_Data(data)
        # The shooter is not saved, so an arrow that was in the air lands here
        if self.shoot_speed:
            self.Reset_Shot()

    # Arrows from enemies can't be picked up, so remove them when they land
    def Reset_Shot(self):
        shot_by_enemy = self.entity and self.entity.category == keys.enemy
        super().Reset_Shot()
        if shot_by_enemy:
            self.game.item_handler.Remove_Item(self, True)
        return True

    def Set_Speed(self, speed):
        self.speed = speed

    def Update_Flip(self):
        pass

    def Shooting_Setup(self, entity, direction):
        self.attack_animation_max = 0
        self.distance_from_player = 0
        self.entity = entity
        self.equipped = True
        self.picked_up = False
        self.attacking = 10
        self.special_attack = 100
        self.direction = direction
        self.shoot_distance = self.special_attack
    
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
        

    def Send_To_Inventory(self, inventory_slot, sending_inventory, receiving_inventory):
        if not self.Arrow_Inventory_Check(inventory_slot):
            return False
        return super().Send_To_Inventory(inventory_slot, sending_inventory, receiving_inventory)

    def Equip(self):
        self.game.player.Set_Active_Weapon(self, self.inventory_type)
        
        
    def Arrow_Inventory_Check(self, inventory_slot):
        if not 'arrow' in self.weapon_class:
            return True
        
        if not inventory_slot.inventory_type:
            return True
        if 'arrow' in inventory_slot.inventory_type:
            return True
        else:
            return False