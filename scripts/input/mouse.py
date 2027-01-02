import pygame
from scripts.engine.keys.keys import keys
from scripts.engine.utility.frame_rate import Frames

class Mouse_Handler:
    def __init__(self, game):
        self.left_click = False  # Left mouse button has been clicked
        self.right_click = False  # Right mouse button has been clicked
        self.game = game  # Game
        self.click_pos = (0, 0)  # Get the position of the last click
        self.mpos = (0, 0)  # Mouse position with offset
        self.player_mouse = (0, 0)  # Mouse position without offset
        self.menu_mouse = (0, 0) # Mouse without renderscale
        self.hold_down_left = 0  # Left mouse button hold down time in frames
        self.hold_down_right = 0  # Right mouse button hold down time in frames

    # Mouse inputs that need to be updated for each frame
    def Mouse_Update(self, delta_time):
        self.Hold_Down_Left(delta_time)
        self.Hold_Down_Right(delta_time)
        self.Player_Mouse_Update()


    # Mouse inputs that only need to be updated when there is an input
    def Mouse_Input(self, key_press, offset=(0, 0)):
        self.Mpos_Update(offset)
        if key_press.type == pygame.MOUSEBUTTONDOWN:

            if key_press.button == 1:  # Check for left click (button 1)
                self.left_click = True
                self.Set_Click_Pos(self.game.window.To_Display(key_press.pos))

            if key_press.button == 3:  # Check for right click (button 3)
                self.right_click = True
                self.hold_down_right += 1

        if key_press.type == pygame.MOUSEBUTTONUP:
            self.Set_Click_Pos((-999, -999))
            if key_press.button == 1:  # Check for left click (button 1)
                self.left_click = False

            if key_press.button == 3:  # Check for right click (button 3)
                self.right_click = False

            if key_press.button in {4, 5}:  # Scroll wheel click
                if not self.game.inventory:
                    return
                self.game.inventory.Increment_Weapon_Inventory()


    # Hold down left click timers
    def Hold_Down_Left(self, delta_time):
        if self.left_click:
            self.hold_down_left += Frames(delta_time)
        elif not self.left_click and self.hold_down_left:
            self.hold_down_left = 0

    # Hold down right click timers
    def Hold_Down_Right(self, delta_time):
        if self.right_click:
            self.hold_down_right += Frames(delta_time)
        elif not self.right_click and self.hold_down_right:
            self.hold_down_right = 0

    # Update the mouse position when left clicking
    def Mpos_Update(self, offset = (0,0)):
        mouse_pos = self.game.window.To_Display(pygame.mouse.get_pos())
        mpos_x = mouse_pos[0] + offset[0]
        mpos_y = mouse_pos[1] + offset[1]
        self.mpos = (mpos_x, mpos_y)
        self.mpos_not_offset = mouse_pos

    def Player_Mouse_Update(self):
        mouse_pos = self.game.window.To_Display(pygame.mouse.get_pos())
        self.player_mouse = (mouse_pos[0] + self.game.render_scroll[0], mouse_pos[1] + self.game.render_scroll[1])


    def Menu_Mouse_Update(self):
        mouse_pos = self.game.window.To_Display(pygame.mouse.get_pos())
        self.menu_mouse = (mouse_pos[0], mouse_pos[1])


    def Set_Click_Pos(self, pos):
        self.click_pos = pos

    # Click collision
    def rect_click(self):
        return pygame.Rect(self.click_pos[0], self.click_pos[1], 1, 1)    
    
    # Mouse movement collision, add offset to adjust
    def rect_pos(self, offset = (0, 0)):
        return pygame.Rect(self.mpos[0] - offset[0], self.mpos[1]  - offset[1], 1, 1)  
    
    # Mouse movement collision, add offset to adjust
    def rect_pos_menu(self, offset = (0, 0)):
        return pygame.Rect(self.menu_mouse[0], self.menu_mouse[1], 1, 1)  
    
