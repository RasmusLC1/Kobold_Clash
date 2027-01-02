from scripts.entities.items.weapons.weapon import Weapon
from scripts.entities.items.weapons.magic_attacks.electric.electric_shooter import Electric_Shooter
from scripts.entities.items.weapons.magic_attacks.fire.flame_thrower import Flame_Thrower
from scripts.entities.items.weapons.magic_attacks.ice.ice_shooter import Ice_Shooter
from scripts.entities.items.weapons.magic_attacks.vampiric.soul_reap_shooter import Soul_Reap_Shooter 
from scripts.engine.keys.keys import keys
import random

# Staff type : what it shoots and the damage of each projectile
STAFF_TYPES = {
    keys.electric_staff: (Electric_Shooter, 10),
    keys.fire_staff: (Flame_Thrower, 5),
    keys.frozen_staff: (Ice_Shooter, 10),
    keys.vampiric_staff: (Soul_Reap_Shooter, 20),
}

class Staff(Weapon):
    def __init__(self, game, pos):
        type = random.choice(list(STAFF_TYPES))
        super().__init__(game, pos, type, 2, 4, 7, 50, 'two_handed_melee', keys.blunt)
        self.Set_Shooter()

        self.cooldown = 0
        self.max_cooldown = 10
        self.charge_attack = 0

    def Load_Data(self, data):
        super().Load_Data(data)
        self.Set_Shooter()

    def Set_Shooter(self):
        shooter_class, self.particle_damage = STAFF_TYPES[self.sub_type]
        self.shooter = shooter_class(self.game, self.entity)

    # Enemies cast the spell with their normal attack
    def Set_Attack(self):
        result = super().Set_Attack()
        if self.entity and self.entity.category == keys.enemy:
            self.shooter.Shoot_Once(self.entity, self.particle_damage)
        return result


    # Handle special attack charge
    def Ability(self):
        if not self.entity:
            return
        
        if self.special_attack <= 0 or not self.equipped:
            return
        
        self.entity.Attack_Direction_Handler()
        self.Shoot_Projectiles()
        

    # Initialise the charge logic
    def Shoot_Projectiles(self):
        if not self.shooter or not self.entity:
            return

        if self.type == keys.vampiric_staff:
            self.shooter.Spawn_Soul_Reap(self.entity, self.particle_damage)
            self.special_attack = 0
        else:
            if not self.charge_attack:
                self.charge_attack = 80
            self.charge_attack = self.shooter.Particle_Creation(self.entity, self.charge_attack, self.particle_damage)
        # self.Set_Cooldown()
        # Pays a soul cost for using the staff
        if self.entity.type == keys.player and self.charge_attack <= 0:
            self.charge_attack = 0
            self.special_attack = 0
            self.game.player.Decrease_Souls(3)


    
    def Set_Cooldown(self):
        self.cooldown = self.max_cooldown
