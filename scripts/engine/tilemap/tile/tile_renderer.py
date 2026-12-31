import pygame
import math
from scripts.engine.keys.keys import keys

darkened_tiles = {} # (sub_type, variant, darkness) -> finished image

class Tile_Renderer:
    __slots__ = ['tile', 'sprite', 'rendered_surface', 'render_x', 'render_y']

    def __init__(self, tile):
        self.tile = tile
        self.sprite = None
        self.rendered_surface = None
        self.render_x = tile.pos[0] * tile.size
        self.render_y = tile.pos[1] * tile.size
        self.Set_Sprite()

    def Set_Sprite(self):
        try:
            self.sprite = self.tile.game.assets[self.tile.sub_type][self.tile.variant].copy()
        except Exception as e:
            # print("FAILED TO SET SPRITE", e, self.tile.sub_type, self.tile.variant)
            return

    def Update_Surface(self):
        if not self.sprite:
            return

        # Work out the darkness exactly as before
        tile_activeness = max(0, min(255, 700 - self.tile.active))
        tile_darken_factor = min(255, (255 * (1 - math.exp(-tile_activeness / 255)) + 150))
        light_level = self.tile.light_level
        if light_level > 0:
            light_level = min(255, light_level * 25)
        else:
            light_level = 1
        tile_darken_factor = max(0, min(220, tile_darken_factor - light_level))

        # Only build the image the first time this combination is needed
        darkness = int(tile_darken_factor)
        key = (self.tile.sub_type, self.tile.variant, darkness)
        if key not in darkened_tiles:
            self._Set_Darkened_Tile(darkness, key)

        self.rendered_surface = darkened_tiles[key] # Shared between tiles, so never draw on it
        self.tile.needs_redraw = False

    def _Set_Darkened_Tile(self, darkness, key):
        surface = self.sprite.copy()
        darkening_surface = pygame.Surface(surface.get_size(), flags=pygame.SRCALPHA)
        darkening_surface.fill((0, 0, 0, darkness))
        surface.blit(darkening_surface, (0, 0))
        darkened_tiles[key] = surface
        
    def Render(self, surf, offset):
        if not self.sprite:
            return
            
        if self.tile.needs_redraw:
            self.Update_Surface()

        render_pos = (self.render_x - offset[0], self.render_y - offset[1])
        surf.blit(self.rendered_surface, render_pos)