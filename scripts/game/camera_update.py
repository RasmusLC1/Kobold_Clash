import random

class Camera_Update():
    def __init__(self, game) -> None:
        self.game = game
        self.camera_speed = 10 # Adjusts the scroll speed
        self.shake_duration = 0
        self.shake_magnitude = 0

    def Camera_Scroll(self):
        self.game.scroll[0] += (self.game.player.rect().centerx - self.game.display.get_width() / 2 - self.game.scroll[0]) / self.camera_speed
        self.game.scroll[1] += (self.game.player.rect().centery - self.game.display.get_height() / 2 - self.game.scroll[1]) / self.camera_speed
        shake_x, shake_y = self.Update_Screen_Shake()
        self.game.render_scroll = (int(self.game.scroll[0]) + shake_x, int(self.game.scroll[1]) + shake_y)

    def Set_Camera_Position(self, pos):
        self.game.render_scroll = pos

    def Set_Screen_Shake(self, duration, magnitude):
        self.shake_duration = duration
        self.shake_magnitude = magnitude

    def Update_Screen_Shake(self):
        shake_x = shake_y = 0
        if self.shake_duration > 0:
            shake_x = random.randint(-self.shake_magnitude, self.shake_magnitude)
            shake_y = random.randint(-self.shake_magnitude, self.shake_magnitude)
            self.shake_duration = max(0, self.shake_duration - 1)
        
        if not self.shake_duration:
            self.shake_magnitude = 0

        return shake_x, shake_y