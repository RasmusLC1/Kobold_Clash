from scripts.engine.utility.cooldown_handler import Cooldown_Handler

class UI():
    def __init__(self, game, pos_x, pos_y, max_animation, animation_cooldown_max):
        self.game = game
        self.animation = 0
        self.max_animation = max_animation
        self.base_x = pos_x
        self.pos_x = pos_x
        self.pos_y = pos_y
        self.animation_cooldown_handler = Cooldown_Handler(animation_cooldown_max)

    def Update(self, delta_time):
        self.Update_Animation(delta_time)

    def Update_Animation(self, delta_time, movement=(0, 0)):
        if not self.animation_cooldown_handler.Tick(delta_time):
            return

        self.animation_cooldown_handler.Reset_Cooldown()
        if self.animation >= self.max_animation:
            self.animation = 0
        else:
            self.animation += 1
