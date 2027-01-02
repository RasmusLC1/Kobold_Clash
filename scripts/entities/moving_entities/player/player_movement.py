import pygame
import random
from scripts.engine.keys.keys import keys
from scripts.engine.utility.frame_rate import Frames


# Lengths in frames, see frame_rate.py
DASH_LENGTH = 60
DASH_MOVEMENT_END = 50 # The player moves until the dash has this many frames left

class Player_Movement():
    def __init__(self, game, player) -> None:
        self.game = game
        self.player = player
        self.dashing = 0
        self.back_step = 0
        self.back_step_direction = (0, 0)
        self.roll_direction = (0, 0)
        self.roll_forward = 0
        self.stamina = 0

    
    def Update(self, delta_time):
        self.Update_Stamina(delta_time)
        self.Dashing_Update(delta_time)
        self.Back_Step_Update(delta_time)
        self.Roll_Forward_Update(delta_time)
        self.Check_Keyboard_input()

    def Update_Stamina(self, delta_time):
        if self.stamina <= 0:
            return
        self.stamina = max(0, self.stamina - Frames(delta_time))

    def Set_Stamina(self, value):
        self.stamina = value

    def Check_Keyboard_input(self):
        keyboard = self.game.keyboard_handler
        if keyboard.is_key_pressed(pygame.K_SPACE):
            self.Roll_Forward(self.game.render_scroll)
        if keyboard.is_key_pressed(pygame.K_LALT):
            self.Back_Step(self.game.render_scroll)

    def Back_Step(self,  offset=(0, 0)):
        if self.back_step or self.stamina:
            return
        self.player.Attack_Direction_Handler()
        # Inverse attack Direction
        self.back_step_direction = pygame.math.Vector2(self.player.attack_direction[0] * -1, self.player.attack_direction[1] * -1)
        self.back_step = 20
        self.Set_Stamina(60)

    def Back_Step_Update(self, delta_time):
        if not self.back_step:
            return
        
        self.player.effects.Set_Effect("player_movement_invunerable", 1)
        self.back_step = max(0, self.back_step - Frames(delta_time))
        if self.back_step < 15:
            return
        if self.back_step_direction[0] and self.back_step_direction[1]:
            self.player.friction = 1
            self.player.max_speed =  self.player.max_speed * 2  # Adjust max speed speed for dashing distance


            # Set the velocity directly based on dash without friction interference
            self.player.velocity[0] = self.back_step_direction[0] * 2000
            self.player.velocity[1] = self.back_step_direction[1] * 2000

    def Roll_Forward(self,  offset=(0, 0)):
        if self.roll_forward or self.stamina:
            return
        self.player.Attack_Direction_Handler()
        self.roll_direction = self.player.attack_direction.copy()
        self.roll_forward = 30
        self.Set_Stamina(120)

    def Roll_Forward_Update(self, delta_time):
        if not self.roll_forward:
            return
        
        self.player.effects.Set_Effect("player_movement_invunerable", 1)
        self.roll_forward = max(0, self.roll_forward - Frames(delta_time))
        if self.roll_forward < 20:
            return
        
        if self.roll_direction.length() > 0:
            self.player.friction = 1

            self.player.max_speed =  self.player.max_speed * 3  # Adjust max speed speed for dashing distance


            # Set the velocity directly based on dash without friction interference
            self.player.velocity[0] = self.roll_direction[0] * 2000
            self.player.velocity[1] = self.roll_direction[1] * 2000

    def Dashing_Update(self, delta_time):
        if not self.dashing:
            return
        
        self.player.effects.Set_Effect("player_movement_invunerable", 1)

        previous = self.dashing
        self.dashing = max(0, self.dashing - Frames(delta_time))

        # Burst of particles where the movement starts and ends
        if previous == DASH_LENGTH or previous > DASH_MOVEMENT_END >= self.dashing:
            self.Spawn_Dash_Particles(30)

        if self.dashing > DASH_MOVEMENT_END:
            if self.player.attack_direction.length() > 0:
                # Temporarily set friction to zero to avoid deceleration during dash
                self.player.friction = 1
                self.player.max_speed =  self.player.max_speed * 4  # Adjust max speed speed for dashing distance


                # Set the velocity directly based on dash without friction interference
                self.player.velocity[0] = self.player.attack_direction[0] * self.dashing * 10000
                self.player.velocity[1] = self.player.attack_direction[1] * self.dashing * 10000

                self.Spawn_Dash_Particles(max(1, round(Frames(delta_time))))

    def Spawn_Dash_Particles(self, amount):
        for _ in range(amount):
            self.game.particle_handler.Activate_Particles(1, keys.dash_particle, self.player.rect().center, random.uniform(0.5, 1))

    def Dash(self, offset=(0, 0)):
        if not self.dashing:
            self.player.Attack_Direction_Handler()
            self.dashing = DASH_LENGTH
            return True
        
        return False