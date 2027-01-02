from scripts.engine.keys.keys import keys
from scripts.engine.utility.cooldown_handler import Cooldown_Handler
from scripts.engine.utility.frame_rate import FRAME_RATE
import pygame

class Logic_Update():
    def __init__(self, game) -> None:
        self.game = game
        self.game.total_time = 0

        self.freeze_frame_cooldown_handler = Cooldown_Handler() # Seconds left, used to freeze the game temporarily during attacks


    def Update(self, delta_time):
            
          if not self.Update_Freeze_Frame(delta_time):
               return
          
          self.Check_Keyboard_Input()
          
          self.game.particle_handler.Particle_Update(delta_time)
          self.game.enemy_handler.Update(delta_time)
          self.game.item_handler.Update(delta_time)
          self.game.inventory.Update(delta_time, self.game.render_scroll)
          self.game.decoration_handler.Update(delta_time)
          self.game.entities_render.Update()
          self.game.trap_handler.Update(delta_time)

          keyboard = self.game.keyboard_handler
          movement = (
          keyboard.is_key_pressed(pygame.K_d) - keyboard.is_key_pressed(pygame.K_a),
          keyboard.is_key_pressed(pygame.K_s) - keyboard.is_key_pressed(pygame.K_w)
          )
          self.game.player.Update(self.game.tilemap, delta_time, movement, self.game.render_scroll)
          
          self.game.ray_caster.Update(delta_time)
          self.game.clatter.Update(delta_time)

          self.game.mouse.Mouse_Update(delta_time)
          self.game.text_box_handler.Update(delta_time)
          self.game.noise_handler.Update(delta_time)

          self.game.ui_handler.Update(delta_time)

          self.game.total_time += delta_time # Track total time


    def Update_Freeze_Frame(self, delta_time):
         if self.freeze_frame_cooldown_handler.value <= 0:
              return True
         self.freeze_frame_cooldown_handler.Tick(delta_time)
         return False


    def Set_Freeze_Frame(self, frames):
         self.freeze_frame_cooldown_handler.Set_Cooldown(frames / FRAME_RATE)

            
    def Check_Keyboard_Input(self):
         if self.game.keyboard_handler.is_key_pressed(pygame.K_ESCAPE):
            self.game.keyboard_handler.Set_Escape_Key(False)
            self.game.state_machine.Set_State('pause_menu')