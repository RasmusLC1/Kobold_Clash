# tests/conftest.py
import functools

import pytest
import pygame
from unittest.mock import MagicMock

# Force Pygame to run headless (no window, no sound drivers needed)
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

# Load each sound once and keep it for the whole session. Every Game loads its own sounds, and
# SDL_mixer can crash if an old Game is garbage collected while one of its sounds is playing:
# it reads the sound once more after pygame has freed it on the audio thread.
pygame.mixer.Sound = functools.cache(pygame.mixer.Sound)

@pytest.fixture(scope="session", autouse=True)
def init_pygame():
    """Initializes Pygame once for the entire test session."""
    pygame.init()
    pygame.display.set_mode((1, 1)) # Smallest possible dummy surface
    yield
    pygame.quit()

@pytest.fixture
def mock_game():
    """Provides a completely fake game instance with mocked attributes.
    Perfect for unit testing isolated components.
    """
    game = MagicMock()
    game.screen_width = 1706
    game.screen_height = 960
    game.render_scale = 2
    game.display = pygame.Surface((853, 480))
    game.scroll = [0, 0]
    game.render_scroll = (0, 0)
    game.assets = {'background': pygame.Surface((10, 10))}
    return game