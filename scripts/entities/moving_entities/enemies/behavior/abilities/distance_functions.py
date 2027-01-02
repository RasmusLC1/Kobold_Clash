from scripts.engine.keys.keys import keys
from scripts.engine.utility.cooldown_handler import Cooldown_Handler
import pygame

ECHO_CLATTER_RANGE = 320 # Pixels, 10 tiles

class DistanceStrategy:
    needs_sight = True # False for enemies that find the player without seeing them

    def __init__(self, handler):
        self.handler = handler

    def check(self, max_distance, delta_time=0) -> bool:
        raise NotImplementedError


class StandardDistanceCheck(DistanceStrategy):
    def check(self, max_distance, delta_time=0) -> bool:
        entity = self.handler.entity
        return entity.distance_to_player < max_distance and entity.Has_Seen_Player()


class EchoLocationDistanceCheck(DistanceStrategy):
    needs_sight = False

    def __init__(self, handler):
        super().__init__(handler)
        # The timer now lives completely inside this specific ability strategy instance!
        self.echo_linger_cooldown_handler = Cooldown_Handler()

    def check(self, max_distance, delta_time=0) -> bool:
        # 1. Physical proximity check first
        entity = self.handler.entity
        if entity.distance_to_player >= max_distance:
            self.echo_linger_cooldown_handler.Set_Cooldown(0)
            return False

        player_moving = self._Check_Keyboard_Input()

        # 2. State evaluation machine
        if player_moving:
            self.echo_linger_cooldown_handler.Set_Cooldown(5)
            entity.game.clatter.Generate_Clatter(entity.game.player.pos, ECHO_CLATTER_RANGE)
            return True
        else:
            if self.echo_linger_cooldown_handler.value > 0:
                self.echo_linger_cooldown_handler.Tick(delta_time)
                return True 
            
            return False

    def _Check_Keyboard_Input(self):
        kh = self.handler.game.keyboard_handler
        return (
            kh.is_key_pressed(pygame.K_w) or 
            kh.is_key_pressed(pygame.K_a) or
            kh.is_key_pressed(pygame.K_s) or 
            kh.is_key_pressed(pygame.K_d)
        )

# Map keys directly to the strategy Classes instead of static methods
DISTANCE_REGISTRY = {
    keys.standard: StandardDistanceCheck,
    keys.echo_location: EchoLocationDistanceCheck,
}