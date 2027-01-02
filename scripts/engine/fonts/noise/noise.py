from scripts.engine.keys.keys import keys
from scripts.engine.utility.frame_rate import Frames
import random

class Noise():
    def __init__(self, game):
        self.timer = 0
        self.pos = None
        self.sprite = game.assets[keys.noise]

    def Set_Active(self, pos):
        self.pos = list(pos)
        self.timer = random.randint(90, 100)
        # Set a random variant
        variant = random.randint(0, 2)
        self.image = self.sprite[variant]

    def Update(self, delta_time):
        self.timer = max(0, self.timer - Frames(delta_time))
        self.pos[1] -= 0.2 * Frames(delta_time)

        if not self.timer:
            return False
        
        return True

    def Render(self, surf, offset):
        if self.timer < 60: 
            self.image.set_alpha(int(self.timer * 2))
        surf.blit(self.image, (self.pos[0] - offset[0], self.pos[1] - offset[1]))
