# tests/test_performance.py
# Runs the real game and checks that it does not do more work than it should.
# Most tests count work instead of time, so they give the same result on every computer.
# Show the measured times with: python -m pytest tests/test_performance.py -s
import math
import random
from statistics import median
from time import perf_counter

import pytest

from main import Game
from scripts.engine.keys.keys import keys

FRAME = 1 / 60
TILE_SIZE = 32
FRAME_BUDGET = 1000 / 60 # Milliseconds, the game has to hold 60 FPS
CRYSTAL_CAVERN_ENEMIES = [keys.poison_elemental, keys.minotaur, keys.ice_spirit, keys.medusa]


def play(game, frames):
    """Plays the game and returns how many milliseconds each frame took."""
    times = []
    for _ in range(frames):
        game.player.health = 10**9
        start = perf_counter()
        game.state_machine.Game_Loop(FRAME)
        game.Update_Display()
        times.append((perf_counter() - start) * 1000)
    return times


def floor_positions(game):
    return [(x * TILE_SIZE, y * TILE_SIZE) for x, y in game.tilemap.tiles_not_touching_wall]


def move_player(game, position):
    game.player.pos[0], game.player.pos[1] = position


def add_enemies(game, total):
    floor = floor_positions(game)
    for _ in range(total * 20): # Not every spawn succeeds
        if len(game.enemy_handler.enemies) >= total:
            return
        game.enemy_handler.Enemy_Spawner(list(random.choice(floor)), random.choice(CRYSTAL_CAVERN_ENEMIES))
    pytest.fail(f"Could not spawn {total} enemies")


def let_tiles_fade(game):
    for _ in range(2000):
        if not any(tile.active for tile in game.ray_caster.tiles):
            return
        game.ray_caster.Update(0.1)
    pytest.fail("The tiles never faded")


def count_calls(monkeypatch, owner, name):
    calls = []
    original = getattr(owner, name)

    def counted(*args, **kwargs):
        calls.append(name)
        return original(*args, **kwargs)

    monkeypatch.setattr(owner, name, counted)
    return calls


@pytest.fixture
def game(tmp_path):
    random.seed(2) # A level that generates quickly
    game = Game()
    game.delta_time = FRAME
    game.save_load_manager.save_folder = str(tmp_path)
    game.state_machine.New_Game()
    play(game, 5)
    return game


# ---------------------------------------------------------------------------- #
#  Work: the same on every computer                                            #
# ---------------------------------------------------------------------------- #
def test_walking_back_and_forth_does_not_list_tiles_twice(game):
    here = tuple(game.player.pos)
    there = min(floor_positions(game), key=lambda pos: abs(math.dist(pos, here) - 400))

    for position in (there, here, there, here):
        let_tiles_fade(game)
        move_player(game, position)
        play(game, 5)

    tiles = game.ray_caster.tiles
    assert len(tiles) == len({tile.pos for tile in tiles})


def test_tiles_that_look_the_same_share_an_image(game):
    play(game, 30)

    tiles = [tile for tile in game.ray_caster.tiles if tile.renderer.rendered_surface]
    images = {id(tile.renderer.rendered_surface) for tile in tiles}

    assert len(images) < len(tiles) / 4


def test_minimap_is_not_redrawn_every_frame(game, monkeypatch):
    redraws = count_calls(monkeypatch, game.tilemap.minimap, "Render_Tiles")

    play(game, 60) # One second

    assert 1 <= len(redraws) <= 12


def test_path_searches_are_spread_out(game, monkeypatch):
    add_enemies(game, 50)
    searches = count_calls(monkeypatch, game.pathfinding, "Find_Entity_Path")
    seconds = 5

    play(game, seconds * 60)

    # The queues allow one search every 0.5 seconds, and one patrol every 1.5 seconds
    assert 1 <= len(searches) <= seconds * 3


# ---------------------------------------------------------------------------- #
#  Time: with room to spare, so a busy computer does not fail them             #
# ---------------------------------------------------------------------------- #
def test_big_fight_holds_60_fps(game):
    add_enemies(game, 50)

    times = sorted(play(game, 300))

    typical, slow = median(times), times[int(len(times) * 0.99)]
    print(f"\n50 enemies: {typical:.2f} ms per frame, slowest 1% {slow:.2f} ms, about {1000 / typical:.0f} FPS")
    assert typical < FRAME_BUDGET


def test_ten_times_the_enemies_does_not_double_the_frame_time(game):
    few = median(play(game, 200))
    add_enemies(game, 50)
    many = median(play(game, 200))

    print(f"\n5 enemies: {few:.2f} ms per frame, 50 enemies: {many:.2f} ms")
    assert many < few * 2
