import pygame
import pytest
from types import SimpleNamespace

from scripts.game.input_update import Input_Update
from scripts.game.window import Window
from scripts.input.mouse import Mouse_Handler

DISPLAY_SIZE = (853, 480)
SCREEN_SIZE = (1706, 960)
SIZES = [SCREEN_SIZE, (2560, 1440), (1920, 1080), (1100, 900), (900, 1300)]


@pytest.fixture
def game():
    pygame.init()
    game = SimpleNamespace(display=pygame.Surface(DISPLAY_SIZE), render_scroll=(0, 0), render_scale=2,
                           screen_width=SCREEN_SIZE[0], screen_height=SCREEN_SIZE[1])
    game.window = Window(game)
    game.mouse = Mouse_Handler(game)
    game.keyboard_handler = SimpleNamespace(keyboard_Input=lambda event, offset: None)
    game.input_update = Input_Update(game)
    yield game
    pygame.event.clear()
    pygame.display.set_mode((1, 1))


def Send(game, event):
    pygame.event.clear()
    pygame.event.post(event)
    game.input_update.Input_Handler()


def Resize(game, size):
    pygame.display.set_mode(size, pygame.RESIZABLE)
    Send(game, pygame.event.Event(pygame.VIDEORESIZE, w=size[0], h=size[1], size=size))


@pytest.mark.parametrize("size", SIZES)
def test_resize_keeps_display_size_and_shape(game, size):
    display = game.display
    Resize(game, size)

    assert game.display is display
    assert game.render_scale == 2
    view_w, view_h = game.window.view.get_size()
    assert view_w == size[0] or view_h == size[1] # Fills the window in one direction
    assert view_w <= size[0] and view_h <= size[1]
    assert view_w / view_h == pytest.approx(16 / 9, abs=0.01)


@pytest.mark.parametrize("size", SIZES)
def test_click_lands_on_the_same_display_position(game, size):
    Resize(game, size)
    window = game.window
    pos = (window.offset[0] + 300 * window.scale, window.offset[1] + 200 * window.scale)
    Send(game, pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))

    assert game.mouse.click_pos == pytest.approx((300, 200))


@pytest.mark.parametrize("size", [(1920, 1080), (2560, 1440), (3840, 2160)])
def test_fills_modern_displays(game, size):
    Resize(game, size)

    view_w, view_h = game.window.view.get_size()
    assert size[0] - view_w <= 2 # 853 is a third of a pixel short of exact 16:9
    assert view_h == size[1]


def test_bars_stay_black(game):
    Resize(game, (2560, 1200))
    game.display.fill((255, 0, 0))
    game.window.Render()

    assert game.screen.get_at((game.window.offset[0] - 1, 600))[:3] == (0, 0, 0)
    assert game.screen.get_at((game.window.offset[0], 600))[:3] == (255, 0, 0)


def test_f11_toggles_fullscreen(game):
    f11 = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F11)
    Send(game, f11)
    assert game.window.fullscreen
    assert game.screen.get_size() == pygame.display.get_desktop_sizes()[0]

    Send(game, f11)
    assert not game.window.fullscreen
    assert game.screen.get_size() == SCREEN_SIZE


def test_drawing_before_the_resize_is_handled(game):
    # Used to crash Python, the window still drew into the old screen's memory
    for size in SIZES * 20:
        pygame.display.set_mode(size, pygame.RESIZABLE)
        game.window.Render()
        game.window.Update_Size()
        game.window.Render()
