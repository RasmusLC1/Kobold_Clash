# Runs the real game without mocks: generate a level, play it, save it, load it.
import math
import random
from collections import Counter

import pygame
import pytest

from main import Game
from scripts.engine.keys.keys import keys
from scripts.engine.utility.frame_rate import FRAME_RATE
from scripts.entities.decoration.decoration_spawning.select_floor_tiles import Select_Floor_Tiles
from scripts.entities.decoration.crystal_caverns.crystal_fountain import Crystal_Fountain
from scripts.entities.decoration.shared.bones.bones import Bones
from scripts.entities.decoration.shared.shrine.shrine_types import hunter_shrine
from scripts.entities.entity.entities import PhysicsEntity
from scripts.entities.items.weapons.close_combat.sceptre import Sceptre
from scripts.entities.items.weapons.close_combat.staff import Staff
from scripts.entities.items.weapons.magic_attacks.ice.ice_ball import Ice_Ball
from scripts.entities.moving_entities.effects.player.player_registry import EFFECTS_REGISTRY
from scripts.entities.moving_entities.effects.registry import EFFECT_REGISTRY
from scripts.entities.moving_entities.enemies.ancient_tomb.dwellers.ghoul import Ghoul
from scripts.entities.moving_entities.enemies.ancient_tomb.skeleton.skeleton_ranger import Skeleton_Ranger
from scripts.entities.moving_entities.enemies.ancient_tomb.skeleton.skeleton_undertaker import Skeleton_Undertaker
from scripts.entities.traps.traps.ancient_tomb.soul_trap import Soul_Trap
from scripts.entities.traps.traps.crystal_caverns.unstable_crystal import Unstable_Crystal
from scripts.level_generation.entities.spawn_enemy import Spawn_Enemy

FRAME = 1 / 60
TILE_SIZE = 32


def start_game(save_folder):
    game = Game()
    game.delta_time = FRAME
    game.save_load_manager.save_folder = str(save_folder)
    return game


def play(game, frames):
    for _ in range(frames):
        game.state_machine.Game_Loop(FRAME)


def types(entities):
    return Counter(entity.type for entity in entities)


def level_contents(game):
    return {
        "enemies": types(game.enemy_handler.enemies),
        "decorations": types(game.decoration_handler.decorations),
        "traps": Counter(trap.trap_type for trap in game.trap_handler.traps),
        "tiles": len(game.tilemap.tilemap),
        "dungeon_type": game.tilemap.dungeon_type,
        "depth": game.depth,
    }


def floor_left_of_wall(tilemap):
    """A floor tile with a solid wall column on its right side."""
    for (x, y), tile in tilemap.tilemap.items():
        right = [tilemap.Get_Tile((x + 1, y + dy)) for dy in (-1, 0, 1)]
        if tile.type == "floor" and all(t and t.physics for t in right):
            return x, y
    pytest.fail("No floor tile next to a wall in this level")


@pytest.fixture(params=[1, 2, 3])
def game(request, tmp_path):
    random.seed(request.param)
    game = start_game(tmp_path)
    game.state_machine.New_Game()
    play(game, 5)
    return game


def test_loading_in_a_new_session_restores_the_level(game, tmp_path):
    saved = level_contents(game)
    assert saved["enemies"]
    game.save_load_manager.Save_Data_Structure()

    PhysicsEntity._id_counter = 0  # a restarted program begins from zero
    PhysicsEntity._available_IDs.clear()
    loaded = start_game(tmp_path)
    loaded.state_machine.Game_Load()

    assert level_contents(loaded) == saved
    play(loaded, 60)


def test_walls_still_block_after_loading(game, tmp_path):
    game.save_load_manager.Save_Data_Structure()
    loaded = start_game(tmp_path)
    loaded.state_machine.Game_Load()

    x, y = floor_left_of_wall(loaded.tilemap)
    player = loaded.player
    player.pos[0], player.pos[1] = x * TILE_SIZE, y * TILE_SIZE
    for _ in range(60):
        player.movement.Update_Movement((1, 0), FRAME)
        player.movement.Tile_Map_Collision_Detection(loaded.tilemap)

    assert player.rect().right <= (x + 1) * TILE_SIZE


def test_loading_over_an_old_level_does_not_duplicate_it(game):
    saved = level_contents(game)
    game.save_load_manager.Save_Data_Structure()

    game.state_machine.Game_Load()  # same as game over -> main menu -> load game

    assert level_contents(game) == saved


def test_dead_enemies_stay_dead_and_leave_bones(game):
    manager = game.save_load_manager
    manager.Save_Data_Structure()
    enemy = game.enemy_handler.enemies[0]
    enemy.Set_Health(0)
    enemy.Delete()
    survivors = types(game.enemy_handler.enemies)
    decorations = types(game.decoration_handler.decorations)
    manager.Save_Data_Structure()

    game.state_machine.Game_Load()

    assert types(game.enemy_handler.enemies) == survivors
    assert types(game.decoration_handler.decorations) == decorations


def test_loaded_entities_are_on_their_tile_under_one_id(game):
    game.save_load_manager.Save_Data_Structure()
    game.state_machine.Game_Load()

    for tile in game.tilemap.tilemap.values():
        for entity_id, entity in tile.entities.items():
            assert entity.ID == entity_id


def test_items_keep_their_name_amount_and_value(tmp_path):
    random.seed(1)
    game = start_game(tmp_path)
    game.state_machine.New_Game()
    handler = game.item_handler
    handler.Clear_Items()
    for loot_type, loot_handler in handler.loot_handler.loot_types_dic.items():
        for name in loot_handler.loot_map:
            handler.Spawn_Item_By_Type(loot_type, game.player.pos, type=name, rarity_value=20)

    def contents():
        return Counter((i.type, i.sub_type, i.amount, i.value) for i in handler.items if not i.picked_up)

    saved = contents()
    assert {keys.gem, keys.ingot} <= {item.type for item in handler.items}
    game.save_load_manager.Save_Data_Structure()
    game.state_machine.Game_Load()

    assert contents() == saved


def test_failed_save_keeps_the_previous_save(game, tmp_path):
    manager = game.save_load_manager
    manager.Save_Data_Structure()
    save_file = tmp_path / "save_Data.data"
    before = save_file.read_bytes()

    manager.saved_data = {"cannot be pickled": lambda: None}

    assert manager.Save_Game_Data("save_Data") is False
    assert save_file.read_bytes() == before
    assert list(tmp_path.iterdir()) == [save_file]


def test_enemies_walk_their_path_to_the_end(game):
    walked = 0
    tilemap = game.tilemap
    enemies = game.enemy_handler.enemies
    for enemy in enemies:
        target = next(e for e in enemies if e is not enemy)
        path_finding = enemy.intent_manager.path_finding
        enemy.Set_Target(target.pos.copy())
        if not path_finding.Find_Shortest_Path():
            continue  # some places are out of reach, for example for large enemies

        for _ in range(60 * 90):
            if len(path_finding.path) < 2:
                break
            path_finding.Navigate_Path()
            enemy.movement.Update_Movement(enemy.movement.direction, FRAME)
            enemy.movement.Tile_Map_Collision_Detection(tilemap)
        assert len(path_finding.path) < 2, f"{enemy.type} got stuck at {enemy.pos}"
        walked += 1

    assert walked > 0


def test_paused_enemy_stands_still_until_it_is_hurt(game):
    enemy = game.enemy_handler.enemies[0]
    enemy.Pause(1)
    enemy.target_spotted = True # Already seen, so spotting can't end the pause
    enemy.pause_handler.Update_Pause(FRAME)

    assert enemy.Is_Paused()
    assert enemy.movement.direction.length() == 0
    assert enemy.movement.velocity == [0.0, 0.0]

    enemy.health = 1000
    enemy.Damage_Taken(200) # Enough to get through armour
    assert not enemy.Is_Paused()


@pytest.mark.parametrize("weapon_class", [Sceptre, Staff])
def test_enemy_can_attack_with_melee_magic_weapons(game, weapon_class):
    enemy = game.enemy_handler.enemies[0]
    enemy.Equip_Weapon(weapon_class(game, enemy.pos))
    enemy.Trigger_Attack()
    assert enemy.active_weapon.entity_attack_type.attacking > 0


@pytest.mark.parametrize("enemy_type", [
    keys.fire_spirit, keys.ice_spirit, keys.earth_elemental, keys.electric_elemental,
    keys.poison_elemental, keys.minotaur, keys.medusa, keys.spider, keys.rift_stalker,
])
def test_crystal_cavern_enemies_have_an_idle_sheet(tmp_path, enemy_type):
    assert enemy_type + "_idle" in start_game(tmp_path).assets


def test_noise_only_alerts_enemies_within_its_pixel_range(game):
    near, far = game.enemy_handler.enemies[:2]
    x, y = game.player.pos
    for enemy, distance in ((near, 400), (far, 700)):
        enemy.pos = [x + distance, y]
        enemy.locked_on_target = 0
    game.enemy_handler.enemies[:] = [near, far]
    game.enemy_handler.pathfinding_handler.pathfinding_queue.clear()
    game.clatter.clatter_cooldown_handler.Set_Cooldown(0)

    game.clatter.Generate_Clatter(game.player.pos, 500)

    assert list(game.enemy_handler.pathfinding_handler.pathfinding_queue) == [near]


@pytest.mark.parametrize("wall_between", [False, True])
def test_patrolling_enemy_notices_the_player_only_in_sight(game, wall_between):
    enemy, other = game.enemy_handler.enemies[:2]
    game.enemy_handler.enemies[:] = [enemy, other]
    x, y = game.player.pos
    enemy.pos = [x + 64, y]
    other.pos = [x + 3000, y]
    enemy.Set_Target(other.pos)
    enemy.Set_On_Patrol(True)
    enemy.distance_calculation_cooldown_handler.value = 0
    strategies = enemy.intent_manager.movement_strategies
    strategies.player_found = strategies.line_of_sight_cooldown_handler.value = 0
    strategies.Line_Of_Sight = lambda pos: not wall_between

    enemy.Update(game.tilemap, 1 / 60)

    assert enemy.target_spotted is not wall_between
    assert (enemy.target is game.player.pos) is not wall_between


def test_failed_levels_are_regenerated(tmp_path, monkeypatch):
    game = start_game(tmp_path)
    loader = game.level_loader
    initialise = loader.Initialise_Level
    results = []

    def fail_twice():
        results.append(len(results) >= 2 and initialise())
        return results[-1]

    monkeypatch.setattr(loader, "Initialise_Level", fail_twice)
    random.seed(2)
    game.state_machine.New_Game()

    assert results[:2] == [False, False]
    assert results[-1]


def test_failed_levels_stop_with_a_clear_error(tmp_path, monkeypatch):
    monkeypatch.setattr("scripts.game.level_loader.MAX_LEVEL_ATTEMPTS", 2)
    game = start_game(tmp_path)
    monkeypatch.setattr(game.level_loader, "Initialise_Level", lambda: False)

    with pytest.raises(RuntimeError, match="after 2 attempts"):
        game.state_machine.New_Game()


def test_failed_floor_tiles_do_not_stop_a_single_decoration(game):
    picker = Select_Floor_Tiles(game)
    tries = []

    def only_the_tenth_tile_fits(tile, *args):
        tries.append(tile)
        return len(tries) == 10

    picker.floor_tile_validator.Verify_Tile = only_the_tenth_tile_fits

    assert picker.Select_Floor_Tiles(1) == [tries[9]]


def click(game, monkeypatch, button):
    window = game.window
    center = button.rect().center
    pos = [center[i] * window.scale + window.offset[i] for i in (0, 1)]
    monkeypatch.setattr(pygame.mouse, "get_pos", lambda: pos)
    pygame.event.clear()
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos))
    game.input_update.Input_Handler()
    game.state_machine.Game_State(FRAME)
    pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=pos))
    game.input_update.Input_Handler()


def test_portal_shrine_can_be_unlocked_and_entered(game, monkeypatch):
    menu = game.menu_handler.portal_shrine_menu
    shrine = next(d for d in game.decoration_handler.decorations if d.type == keys.portal_shrine)
    souls = game.player.Get_Total_Available_Souls()

    shrine.Open()
    game.state_machine.Game_State(FRAME)
    cost = menu.unlock_portal_button.unlock_cost
    click(game, monkeypatch, menu.unlock_portal_button)
    assert shrine.is_open
    assert game.player.Get_Total_Available_Souls() == souls - cost

    shrine.Open()
    game.state_machine.Game_State(FRAME)
    click(game, monkeypatch, menu.enter_portal_button)
    game.state_machine.Game_State(FRAME)
    assert game.level == 2
    play(game, 5)


def find_shrine(game, type):
    return next(d for d in game.decoration_handler.decorations if d.type == type)


def save_and_load(game, save_folder):
    game.save_load_manager.Save_Data_Structure()
    assert list(save_folder.iterdir()), "The game was not saved"
    loaded = start_game(save_folder)
    loaded.state_machine.Game_Load()
    return loaded


@pytest.mark.parametrize("type", [keys.portal_shrine, keys.hunter_shrine])
def test_used_shrine_is_saved_for_the_recall_scroll(game, tmp_path, type):
    shrine = find_shrine(game, type)
    shrine.Open()

    loaded = save_and_load(game, tmp_path)
    scroll = loaded.item_handler.Spawn_Item_By_Type(keys.utility, loaded.player.pos, type=keys.recall_scroll)
    assert scroll.Teleport_To_Shrine()
    assert loaded.player.pos == shrine.pos


def test_unlocked_portal_can_be_entered_after_loading(game, tmp_path):
    shrine = find_shrine(game, keys.portal_shrine)
    shrine.Open()
    shrine.Activate()

    loaded = save_and_load(game, tmp_path)
    menu = loaded.menu_handler.portal_shrine_menu
    shrine = next(d for d in loaded.decoration_handler.decorations if d.type == keys.portal_shrine and d.is_open)
    shrine.Open()
    assert menu.enter_portal_button and not menu.unlock_portal_button


def test_portal_menu_shows_the_portal_that_was_opened(game):
    menu = game.menu_handler.portal_shrine_menu
    unlocked, locked = [d for d in game.decoration_handler.decorations if d.type == keys.portal_shrine][:2]
    unlocked.Open()
    unlocked.Activate()

    locked.Open()
    assert menu.unlock_portal_button and not menu.enter_portal_button
    unlocked.Open()
    assert menu.enter_portal_button and not menu.unlock_portal_button


@pytest.mark.parametrize("load_first", [False, True])
def test_hunter_treasure_can_be_returned_for_a_reward(game, tmp_path, monkeypatch, load_first):
    monkeypatch.setattr(hunter_shrine, "GOOD_REWARDS", {keys.thorns: 3})
    find_shrine(game, keys.hunter_shrine).Open()
    if load_first:
        game = save_and_load(game, tmp_path)
    treasures = [item for item in game.item_handler.items if item.type == keys.hunter_treasure]
    assert len(treasures) == 3
    assert treasures[0].description == "Return to\nhunter shrine"

    shrine = next(d for d in game.decoration_handler.decorations if d.type == keys.hunter_shrine and d.animation == 1)
    treasure = treasures[0]
    assert treasure.Pick_Up()
    play(game, 1)
    game.player.pos[:] = shrine.pos
    game.player.Set_Tile()
    treasure.Move(shrine.pos)

    assert not treasure.Place_Down() # Used up by the shrine
    assert shrine.animation == 2
    assert game.player.Get_Effect_Strength(keys.thorns) == 3


@pytest.mark.parametrize("enemy_type", [keys.ghoul, keys.skeleton_undertaker])
def test_bone_seekers_use_bones_they_touch(game, enemy_type):
    enemy_class = {keys.ghoul: Ghoul, keys.skeleton_undertaker: Skeleton_Undertaker}[enemy_type]
    fallen = game.enemy_handler.enemies[0] # Can be revived in this dungeon type
    enemy = enemy_class(game, list(game.player.pos))
    game.enemy_handler.enemies[:] = [enemy]
    bones = Bones(game, list(enemy.pos), fallen.type)
    game.decoration_handler.Add_Decoration(bones)
    enemy.health = 1
    # The player has to be seen before abilities are used
    enemy.intent_manager.movement_strategies.Line_Of_Sight = lambda pos: True
    enemy.Trigger_Attack = lambda: None

    play(game, 60)

    assert bones not in game.decoration_handler.decorations
    if enemy_type == keys.ghoul:
        assert enemy.Get_Effect_Strength(keys.healing) or enemy.health > 1
    else:
        assert len(game.enemy_handler.enemies) == 2
        assert type(game.enemy_handler.enemies[1]) is type(fallen)


# EFFECTS
def remove_enemies_and_traps(game):
    game.enemy_handler.enemies.clear()
    game.trap_handler.Clear_Traps()


def hit_player(game, damage=10):
    """Returns how much health the hit cost."""
    player = game.player
    health = player.health
    player.damage_cooldown_handler.value = 0
    player.Damage_Taken(damage)
    return health - player.health


@pytest.mark.parametrize("registry", [EFFECT_REGISTRY, EFFECTS_REGISTRY])
def test_every_effect_is_found_under_its_own_name(game, registry):
    for name, effect_class in registry.items():
        effect = game.player.Get_Effect(name)
        assert type(effect) is effect_class
        assert effect.effect_type == name


@pytest.mark.parametrize("name", list(EFFECTS_REGISTRY) + [keys.resistance, keys.invisibility, keys.increase_strength])
def test_player_effects_run_and_can_be_removed(tmp_path, capsys, name):
    random.seed(1)
    game = start_game(tmp_path)
    game.state_machine.New_Game()
    play(game, 5)
    remove_enemies_and_traps(game)
    player = game.player
    capsys.readouterr()

    for strength in (1, 10):
        assert player.Set_Effect(name, strength, True)
        play(game, 10)
        hit_player(game)
        player.effects.Damage_Dealt(10)
        play(game, 10)
        player.Remove_Effect(name, strength)
        play(game, 2)

        assert not player.Get_Effect_Strength(name)
        assert player.healing_enabled and player.active_ability is None
        assert player.strength == player.strength_holder
    assert "effect" not in capsys.readouterr().out.lower() # Errors in effects are only printed


def test_damage_effects_change_the_damage_taken(game):
    remove_enemies_and_traps(game)
    player = game.player
    for name, strength, expected in ((keys.resistance, 4, 6), (keys.black_coin, 10, 15), (keys.halo, 9, 0)):
        player.health = player.max_health
        player.Set_Effect(name, strength, True)
        play(game, 1)
        assert hit_player(game) == expected, name
        player.Remove_Effect(name, strength)


def test_player_takes_no_damage_while_rolling(game):
    remove_enemies_and_traps(game)
    movement = game.player.movement_handler
    movement.stamina = 0
    movement.Roll_Forward()
    play(game, 2)

    assert hit_player(game, 1000) == 0
    assert not game.player.effects.active_effect_symbols

    play(game, 40)
    assert hit_player(game) == 10


def test_soul_trap_drains_the_soul_until_the_shard_is_found(game):
    remove_enemies_and_traps(game)
    player = game.player
    player.health = 50
    Soul_Trap(game, tuple(player.tile.scaled_pos)).Apply_Entity_Effect(player)
    play(game, 10)
    shard = next(item for item in game.item_handler.items if item.type == keys.soul_shard)
    assert not player.healing_enabled and not player.Set_Effect(keys.healing, 5)

    shard.Pick_Up()
    assert shard not in game.item_handler.items
    assert player.Set_Effect(keys.healing, 5)
    assert player.health == 55


def test_magnet_only_takes_loose_items(game):
    remove_enemies_and_traps(game)
    player = game.player
    enemy = Skeleton_Ranger(game, list(player.pos))
    game.enemy_handler.enemies.append(enemy)
    enemy.Trigger_Attack()
    gold = game.item_handler.Spawn_Item_By_Type(keys.valuable, tuple(player.pos), type=keys.gold)
    player.Set_Effect(keys.magnet, 4, True)

    play(game, 10)

    assert gold not in game.item_handler.items
    assert not game.inventory.Find_Item_Slot(enemy.active_weapon)


def test_curses_still_work_after_poison_and_loading(game, tmp_path):
    remove_enemies_and_traps(game)
    for name in (keys.demonic_bargain, keys.forsaken_grimoire, keys.silence):
        game.player.Set_Effect(name, 2, True)
    game.player.Set_Effect(keys.poison, 1)
    play(game, 120)
    assert not game.player.Get_Effect_Strength(keys.poison)
    assert not game.player.healing_enabled

    player = save_and_load(game, tmp_path).player
    play(player.game, 2)
    assert not player.healing_enabled
    assert player.active_ability == keys.silence
    assert player.Get_Effect_Strength(keys.forsaken_grimoire) == 2
    assert not player.Get_Effect_Strength(keys.blood_tomb)


def test_silent_players_do_not_disturb_unstable_crystals(game):
    remove_enemies_and_traps(game)
    player = game.player
    crystal = Unstable_Crystal(game, tuple(player.pos))
    assert crystal._Twitch([player])
    player.Set_Effect(keys.silence, 3)
    assert not crystal._Twitch([player])


def test_fountain_gives_resistance_once(game):
    fountain = Crystal_Fountain(game, tuple(game.player.pos))
    assert fountain.Open()
    assert game.player.Get_Effect_Strength(keys.resistance) == 4
    assert not fountain.Open()


def inventory_contents(game):
    return {slot.index: (slot.item.type, slot.item.amount) for slot in game.inventory.inventory if slot.item}


def test_items_return_to_their_slots_after_loading(game, tmp_path):
    slots = game.inventory.inventory
    pos = game.player.pos
    bell = game.item_handler.Spawn_Item_By_Type(keys.utility, pos, type=keys.echo_bell)
    scroll = game.item_handler.Spawn_Item_By_Type(keys.utility, pos, type=keys.recall_scroll)
    sword = game.item_handler.Spawn_Weapon(pos, keys.sword)
    assert slots[0].Add_Item(bell) and slots[7].Add_Item(scroll) and slots[13].Add_Item(sword)
    saved = inventory_contents(game)
    assert {0, 7, 13} <= saved.keys()

    assert inventory_contents(save_and_load(game, tmp_path)) == saved


def test_active_weapon_is_kept_after_loading_and_on_the_next_level(game, tmp_path):
    def active(game):
        weapon = game.player.weapon_handler.active_weapon
        return game.inventory.equipment.active_slot.index, weapon and weapon.type, weapon and weapon.entity is game.player

    game.inventory.inventory[13].Add_Item(game.item_handler.Spawn_Weapon(game.player.pos, keys.sword))
    game.inventory.Increment_Weapon_Inventory()
    play(game, 2)
    assert active(game) == (13, keys.sword, True)

    loaded = save_and_load(game, tmp_path)
    play(loaded, 2)
    assert active(loaded) == (13, keys.sword, True)

    loaded.state_machine.New_Level()
    play(loaded, 2)
    assert active(loaded) == (13, keys.sword, True)


def test_failed_load_returns_to_the_main_menu(game, tmp_path):
    game.save_load_manager.save_folder = str(tmp_path)
    player = game.player
    game.state_machine.Set_State('load_game')
    game.state_machine.Game_Load()
    assert game.state_machine.game_state == 'main_menu'
    assert game.player is player  # The current game is left alone


def test_failed_map_leaves_nothing_behind_on_the_next_one(game, monkeypatch):
    enemy_spawner = Spawn_Enemy.Enemy_Spawner
    failed_map = []

    def fail_once(map, tile_size, size_x, size_y, pathfinding, offgrid_tiles):
        if not failed_map:
            failed_map.extend(offgrid_tiles)
            return False
        return enemy_spawner(map, tile_size, size_x, size_y, pathfinding, offgrid_tiles)

    monkeypatch.setattr(Spawn_Enemy, "Enemy_Spawner", fail_once)
    generator = game.dungeon_generator
    generator.Generate_Map(1)
    assert failed_map
    kept = {id(tile) for tile in generator.offgrid_tiles}
    assert not any(id(tile) in kept for tile in failed_map)


# ---- The game runs equally fast at any frame rate ----

def run_seconds(game, fps, seconds, until=lambda: False):
    """Runs the game at a frame rate, and returns how many seconds passed."""
    game.delta_time = 1 / fps
    for frame in range(round(seconds * fps)):
        if until():
            return frame / fps
        game.state_machine.Game_Loop(1 / fps)
    return seconds


def measure_projectile(game, fps):
    ball = Ice_Ball(game, tuple(game.player.pos), game.player, 1, 2, 100, pygame.Vector2(1, 0))
    ball.Check_Tile = lambda pos: True # No walls
    game.item_handler.Add_Item(ball)
    run_seconds(game, fps, 0.5)
    return ball.pos[0] - game.player.pos[0]


def measure_movement(start):
    def measure(game, fps):
        game.tilemap.physics_rects_around = lambda pos: [] # No walls
        x, y = game.player.pos
        getattr(game.player.movement_handler, start)()
        run_seconds(game, fps, 0.5)
        return math.hypot(game.player.pos[0] - x, game.player.pos[1] - y)
    return measure


def measure_souls(game, fps):
    game.player.souls = 500
    game.player.Decrease_Souls(100)
    seconds = run_seconds(game, fps, 5, until=lambda: not game.player.souls_to_remove)
    assert game.player.souls == 400
    return seconds


def measure_mouse_hold(game, fps):
    game.mouse.left_click = True
    return run_seconds(game, fps, 5, until=lambda: game.mouse.hold_down_left >= 100)


def measure_camera(game, fps):
    game.scroll[0] -= 200
    before = game.scroll[0]
    run_seconds(game, fps, 0.1)
    return game.scroll[0] - before


@pytest.mark.parametrize("game", [1], indirect=True) # One level is enough
@pytest.mark.parametrize("measure", [
    pytest.param(measure_projectile, id="projectile"),
    pytest.param(measure_movement("Roll_Forward"), id="roll"),
    pytest.param(measure_movement("Dash"), id="dash"),
    pytest.param(measure_souls, id="souls"),
    pytest.param(measure_mouse_hold, id="mouse hold"),
    pytest.param(measure_camera, id="camera"),
])
def test_speed_does_not_depend_on_the_frame_rate(game, measure):
    remove_enemies_and_traps(game)
    game.item_handler.Clear_Items()
    pos = tuple(game.player.pos)
    target = (pos[0] + 300, pos[1] + 200)
    game.mouse.Player_Mouse_Update = lambda: setattr(game.mouse, "player_mouse", target)

    results = {}
    for fps in (FRAME_RATE, 30, 60, 240):
        run_seconds(game, FRAME_RATE, 1) # Everything from the last run has to end first
        game.player.Set_Position(pos)
        game.player.Reset_Velocity()
        game.mouse.left_click = False
        run_seconds(game, FRAME_RATE, 0.5)
        results[fps] = measure(game, fps)

    expected = results[FRAME_RATE]
    assert expected > 0
    assert results == pytest.approx(dict.fromkeys(results, expected), rel=0.1)
