import pygame

WINDOW_SIZE = (1500, 1000)

class Window():
    def __init__(self, game) -> None:
        self.game = game
        self.fullscreen = False
        self.Set_Mode()

    def Set_Mode(self):
        if self.fullscreen:
            pygame.display.set_mode(pygame.display.get_desktop_sizes()[0], pygame.FULLSCREEN)
        else:
            pygame.display.set_mode(WINDOW_SIZE, pygame.RESIZABLE)
        self.Update_Size()

    def Toggle_Fullscreen(self):
        self.fullscreen = not self.fullscreen
        self.Set_Mode()

    # Largest size that fits the window, centred with black bars
    def Update_Size(self):
        self.game.screen = pygame.display.get_surface()
        window_w, window_h = self.game.screen.get_size()
        display_w, display_h = self.game.display.get_size()

        self.scale = min(window_w / display_w, window_h / display_h)
        size = (max(1, round(display_w * self.scale)), max(1, round(display_h * self.scale)))
        self.offset = ((window_w - size[0]) // 2, (window_h - size[1]) // 2)

        self.game.screen.fill((0, 0, 0))
        self.view = self.game.screen.subsurface((self.offset, size))

    def Render(self):
        pygame.transform.scale(self.game.display, self.view.get_size(), self.view)
        pygame.display.update()

    # Window position -> position on the game's display
    def To_Display(self, pos):
        return ((pos[0] - self.offset[0]) / self.scale, (pos[1] - self.offset[1]) / self.scale)
