# Creates everything in the registries in the real game and uses each thing for a while.
# New content is tested automatically as soon as it is registered.
import random
import re
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

import pytest

from main import Game
from scripts.engine.keys.keys import keys
from scripts.entities.items.loot.utility.faded_hourglass import Faded_Hourglass
from scripts.entities.decoration.decoration_spawning.decoration_initialiser import DUNGEON_MAP, SHARED_DECRATION_CONFIG
from scripts.entities.decoration.decoration_spawning.decoration_spawner import Decoration_Spawner
from scripts.entities.items.loot.loot_handler import Loot_Handler
from scripts.entities.items.runes.rune_handler import Rune_Handler
from scripts.entities.items.weapons.weapon_handler import Weapon_Handler
from scripts.entities.moving_entities.effects.registry import EFFECT_REGISTRY
from scripts.entities.moving_entities.enemies.ancient_tomb.ancient_tomb_spawn import Ancient_Tomb_Spawn
from scripts.entities.moving_entities.enemies.behavior.abilities.registry import ABILITY_REGISTRY
from scripts.entities.moving_entities.enemies.crystal_caverns.crystal_cavern_spawn import Crystal_Cavern_Spawn
from scripts.entities.traps.trap_spawner import Trap_Spawner

FRAME = 1 / 60
ENEMY_SPAWNERS = {keys.ancient_tomb: Ancient_Tomb_Spawn, keys.crystal_caverns: Crystal_Cavern_Spawn}
FRAMES_TO_PLAY = 20

# Content that does not work yet.
KNOWN_BROKEN = {
    "weapon crossbow": "unfinished, cannot be created",
    # Decorations
    "decoration boss_room": "needs a level, which the spawner does not give it",
    "decoration crystal_fountain": "has no sprite and no sound",
    "decoration harmonic_crystal": "has no sound",
}

# Names that are registered twice. effigy_tomb.py and blood_shrine.py both use this one.
KNOWN_DUPLICATES = set()

# Files with registered classes that the game never loads
KNOWN_NOT_LOADED = set()

# Crash on everything except the player, but nothing else ever gets them
PLAYER_ONLY_EFFECTS = {}


def find_game_modules():
    """Other tests can import classes that the game forgets to load, so a new process has to check."""
    code = "import main, sys; print('MODULES', *sys.modules)"
    output = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout
    return set(output.split("MODULES ")[1].split())


GAME_MODULES = find_game_modules()


def loaded(registry):
    return {type: cls for type, cls in registry.items() if cls.__module__ in GAME_MODULES}


class Dungeon:
    """The only thing the spawners need from the game to list what they can spawn."""
    def __init__(self, dungeon_type):
        self.dungeon_type = dungeon_type


def decoration_types(dungeon_type):
    spawner = Decoration_Spawner(Dungeon(dungeon_type))
    spawner.Get_Dungeon_Type()
    return loaded(spawner.All_Spawn_Methods())


def trap_types(dungeon_type):
    return loaded(Trap_Spawner(Dungeon(dungeon_type)).trap_classes)


def enemy_types(dungeon_type):
    return ENEMY_SPAWNERS[dungeon_type](None).spawn_methods


def loot_types():
    for category, handler in Loot_Handler(None, None).loot_types_dic.items():
        prices = getattr(handler, "base_loot_costs", handler.loot_types_cost)
        for type in {**handler.loot_map, **prices}:
            yield category, type


def case(kind, *values):
    """One test. Finds "kind name" in KNOWN_BROKEN, or "kind category" for a whole category."""
    reason = KNOWN_BROKEN.get(f"{kind} {values[-1]}") or KNOWN_BROKEN.get(f"{kind} {values[0]}")
    marks = [pytest.mark.xfail(reason=reason, strict=True)] if reason else []
    return pytest.param(*values, id="-".join(values), marks=marks)


def in_every_dungeon(kind, find_types):
    return [case(kind, dungeon, type) for dungeon in ENEMY_SPAWNERS for type in find_types(dungeon)]


def play(game, frames):
    for _ in range(frames):
        game.state_machine.Game_Loop(FRAME)
        game.Update_Display()


def create_game(save_folder):
    game = Game()
    game.delta_time = FRAME
    game.save_load_manager.save_folder = str(save_folder)
    return game


@pytest.fixture(scope="session")
def empty_levels(tmp_path_factory):
    """Saves one empty level for each dungeon. Loading it is faster than generating a new one."""
    folders = {}
    for dungeon_type in ENEMY_SPAWNERS:
        random.seed(2) # A level that generates quickly
        folders[dungeon_type] = tmp_path_factory.mktemp(dungeon_type)
        game = create_game(folders[dungeon_type])
        with pytest.MonkeyPatch.context() as patch:
            patch.setattr("scripts.game.level_loader.Level_Loader.Select_Dungeon_Type",
                          lambda loader: setattr(loader.game, "dungeon_type", dungeon_type))
            game.state_machine.New_Game()

        for decoration in list(game.decoration_handler.decorations):
            game.decoration_handler.Remove_Decoration(decoration)
        game.item_handler.Clear_Items()
        game.enemy_handler.Clear_Enemies()
        game.trap_handler.Clear_Traps()
        game.inventory.Clear_Inventory()
        game.save_load_manager.Save_Data_Structure()
    return folders


@pytest.fixture
def errors(monkeypatch):
    """Most errors in the game are caught and only printed. This collects them."""
    caught = []
    original = print

    def loud_print(*args, **kwargs):
        error = sys.exc_info()[1]
        if error:
            caught.append(f"{type(error).__name__}: {error}")
        original(*args, **kwargs)

    monkeypatch.setattr("builtins.print", loud_print)
    return caught


@pytest.fixture
def start(tmp_path, empty_levels, errors):
    """Starts an empty level, so a test can only fail because of the thing it tests."""
    def start_empty_level(dungeon_type):
        shutil.copytree(empty_levels[dungeon_type], tmp_path, dirs_exist_ok=True)
        game = create_game(tmp_path)
        game.state_machine.Game_Load()
        player = game.player
        player.max_health = 10**6
        player.health = player.max_health // 2
        player.souls = 1000
        play(game, 2)
        random.seed(2)
        errors.clear()
        return game
    return start_empty_level


@pytest.fixture
def game(start):
    return start(keys.crystal_caverns)


def spawn_target(game):
    """An enemy next to the player. These types are not immune to anything."""
    type = {keys.ancient_tomb: keys.skeleton_warrior, keys.crystal_caverns: keys.minotaur}[game.dungeon_type]
    x, y = game.player.pos
    enemy = game.enemy_handler.Enemy_Spawner([x + 20, y], type)
    enemy.max_health = enemy.health = 10**6
    return enemy


def level_contents(game):
    return Counter([
        *(("floor", item.type) for item in game.item_handler.items if not item.picked_up),
        *(("inventory", slot.item.type) for slot in game.inventory.inventory if slot.item),
        *(("enemy", enemy.type) for enemy in game.enemy_handler.enemies),
        *(("decoration", decoration.type) for decoration in game.decoration_handler.decorations),
        *(("trap", trap.trap_type) for trap in game.trap_handler.traps),
        *(("effect", effect.effect_type) for effect in game.player.effects.active_effects),
    ])


def save(game):
    game.save_load_manager.Save_Data_Structure()
    return level_contents(game)


def load(game, saved):
    """Loads the game over the current level, and checks that everything came back."""
    game.state_machine.Game_Load()
    loaded = level_contents(game)
    assert (dict(saved - loaded), dict(loaded - saved)) == ({}, {}), "(lost, gained) by saving and loading"
    play(game, 10)


def check(errors):
    assert not errors, "Errors were caught and printed:\n" + "\n".join(dict.fromkeys(errors))


# ---- Names ----

REGISTER = re.compile(r"^@(\w*[Rr]egister\w*)\((keys\.\w+)", re.MULTILINE)
REGISTRY_IMPORT = re.compile(r"^from (\S*registry\S*) import", re.MULTILINE)


def test_no_name_is_registered_twice():
    """The second class would silently replace the first."""
    registered = {}
    for path in Path("scripts").rglob("*.py"):
        source = path.read_text(encoding="utf-8")
        for decorator, name in REGISTER.findall(source):
            registry = next(iter(REGISTRY_IMPORT.findall(source)), None)
            registered.setdefault((registry, decorator, name), []).append(path.name)
    assert registered
    duplicates = {name[2]: files for name, files in registered.items() if len(files) > 1}
    assert set(duplicates) == KNOWN_DUPLICATES, duplicates


def test_the_game_loads_every_registered_class():
    """A class is only registered when its file is imported, usually in load_all."""
    files = [path for path in Path("scripts").rglob("*.py") if REGISTER.search(path.read_text(encoding="utf-8"))]
    modules = {".".join(path.with_suffix("").parts) for path in files}
    assert modules - GAME_MODULES == KNOWN_NOT_LOADED


def wanted_types(dungeon):
    """Everything the level generator can choose for this dungeon."""
    return {**SHARED_DECRATION_CONFIG, **DUNGEON_MAP[dungeon], **ENEMY_SPAWNERS[dungeon](None).enemy_types}


@pytest.mark.parametrize("dungeon, type", in_every_dungeon("spawn", wanted_types))
def test_everything_a_dungeon_wants_to_spawn_exists(dungeon, type):
    assert type in {**decoration_types(dungeon), **enemy_types(dungeon)}


# ---- Items ----

@pytest.mark.parametrize("category, type", [case("loot", *loot) for loot in loot_types()])
def test_loot(game, errors, category, type):
    spawn_target(game)
    item = game.item_handler.Spawn_Item_By_Type(category, tuple(game.player.pos), type=type, rarity_value=10)
    assert item, "The item did not spawn"
    play(game, 3)
    item.Pick_Up()
    play(game, 3)
    assert item not in game.item_handler.items, "The item was not picked up"
    saved = save(game)

    item.Activate()
    play(game, FRAMES_TO_PLAY)
    slot = game.inventory.Find_Item_Slot(item)
    if slot: # Not used up, so drop it
        slot.Clear()
        item.Move(game.player.pos)
        if item.Place_Down():
            game.item_handler.Add_Item(item)
        play(game, 10)
    load(game, saved)
    check(errors)


@pytest.mark.parametrize("type", [case("rune", type) for type in Rune_Handler(None, None).loot_map])
def test_rune(game, errors, type):
    spawn_target(game)
    rune = game.item_handler.Spawn_Rune(tuple(game.player.pos), type, 10)
    assert rune, "The rune did not spawn"
    game.item_handler.rune_handler.Add_Rune_To_Rune_Inventory(rune)
    play(game, FRAMES_TO_PLAY)
    saved = save(game)

    rune.Activate()
    play(game, 120)
    load(game, saved)
    check(errors)


@pytest.mark.parametrize("type", [case("weapon", type) for type in Weapon_Handler(None, None).weapon_map])
@pytest.mark.parametrize("charge", [5, 200])
def test_weapon(game, errors, type, charge):
    spawn_target(game)
    game.item_handler.Spawn_Weapon(tuple(game.player.pos), keys.arrow).Pick_Up()
    weapon = game.item_handler.Spawn_Weapon(tuple(game.player.pos), type)
    assert game.inventory.equipment.active_slot.Add_Item(weapon)
    game.item_handler.Remove_Item(weapon)
    play(game, FRAMES_TO_PLAY)
    assert game.player.weapon_handler.active_weapon is weapon
    saved = save(game)

    game.mouse.hold_down_left = True
    play(game, charge)
    game.mouse.hold_down_left = False
    play(game, 120)
    load(game, saved)
    check(errors)


@pytest.mark.parametrize("type", [case("weapon", type) for type in Weapon_Handler(None, None).weapon_map])
def test_held_weapon_is_animated(game, errors, monkeypatch, type):
    weapon = game.item_handler.Spawn_Weapon(tuple(game.player.pos), type)
    slot = game.inventory.equipment.active_slot
    slot.Add_Item(weapon)
    game.item_handler.Remove_Item(weapon)

    for walking in (False, True):
        monkeypatch.setattr(game.keyboard_handler, "Check_If_Movement_Enabled", lambda: walking)
        play(game, 5)
        frames = set()
        for _ in range(60):
            play(game, 1)
            frames.add(weapon.animation)
        assert len(frames) > 1, "The weapon stands still"
        assert slot.item is weapon, "The weapon disappeared"
    check(errors)


# ---- Effects ----

@pytest.mark.parametrize("type", [case("effect", type) for type in loaded(EFFECT_REGISTRY)])
def test_effect(game, errors, type):
    """The effects that only the player can have are tested in test_full_game.py."""
    enemy = spawn_target(game)
    entities = [game.player] if type in PLAYER_ONLY_EFFECTS else [game.player, enemy]
    for entity in entities:
        entity.Set_Effect(type, random.randint(0, 10))
    play(game, 30)
    saved = save(game)
    for entity in entities:
        entity.Remove_Effect(type)
    play(game, FRAMES_TO_PLAY)
    load(game, saved)
    check(errors)


# ---- Traps, decorations and enemies ----

@pytest.mark.parametrize("dungeon, type", in_every_dungeon("trap", trap_types))
def test_trap(start, errors, dungeon, type):
    game = start(dungeon)
    enemy = spawn_target(game)
    assert game.trap_handler.trap_spawner.Spawn_Traps(tuple(game.player.pos), type)
    trap = game.trap_handler.traps[-1]
    saved = save(game)

    play(game, FRAMES_TO_PLAY)
    for entity in (game.player, enemy):
        trap.Apply_Entity_Effect(entity)
    play(game, FRAMES_TO_PLAY)
    load(game, saved)
    check(errors)


def step_into_lake(game, type, depth):
    """Covers the area around the player. A trap only notices an entity when it enters
    the tile, and the game only looks for nearby traps once a second."""
    spawner = game.trap_handler.trap_spawner
    x, y = (int(value // 32) for value in game.player.pos)
    for tile_x in range(x - 5, x + 6):
        for tile_y in range(y - 5, y + 6):
            spawner.Spawn_Traps((tile_x * 32, tile_y * 32), type)
            game.trap_handler.traps[-1].Set_Sub_Category(depth)
    game.player.Remove_Tile()
    game.player.Set_Tile()
    play(game, 70)


@pytest.mark.parametrize("type", [keys.water_env, keys.ice_env])
def test_a_lake_has_one_depth_that_is_saved(game, errors, type):
    spawner = game.trap_handler.trap_spawner
    x, y = (int(value // 32) for value in game.player.pos)
    for tile_x in (x, x + 1):
        for tile_y in (y, y + 1):
            assert spawner.Spawn_Traps((tile_x * 32, tile_y * 32), type)
    depths = [trap.sub_category for trap in game.trap_handler.traps]
    assert len(depths) == 4 and len(set(depths)) == 1

    load(game, save(game))
    assert [trap.sub_category for trap in game.trap_handler.traps] == depths
    for trap in game.trap_handler.traps:
        assert trap.animation_handler.sprite is game.assets[trap.sub_category]
    check(errors)


@pytest.mark.parametrize("depth, slow", [(keys.shallow_water_env, 2), (keys.medium_water_env, 4), (keys.deep_water_env, 8)])
def test_deeper_water_slows_more(game, errors, depth, slow):
    step_into_lake(game, keys.water_env, depth)
    play(game, 120)
    assert slow - 2 <= game.player.Get_Effect_Strength(keys.slow) <= slow
    assert game.player.Get_Effect_Strength(keys.wet)
    check(errors)


def test_ice_is_slippery_until_you_leave_it(game, errors):
    movement = game.player.movement
    friction, acceleration = movement.Get_Grip(FRAME)
    step_into_lake(game, keys.ice_env, keys.medium_ice_env)
    assert movement.Get_Grip(FRAME) == (friction / 4, acceleration / 4)

    game.trap_handler.Clear_Traps()
    play(game, 30)
    assert movement.Get_Grip(FRAME) == (friction, acceleration)
    check(errors)


def test_arrow_trap_keeps_its_arrows_when_loaded_while_shooting(start, errors):
    game = start(keys.ancient_tomb)
    assert game.trap_handler.trap_spawner.Spawn_Traps(tuple(game.player.pos), keys.arrow_trap)
    trap = game.trap_handler.traps[-1]
    trap.Shoot_Arrow()
    assert trap.arrows[0].shoot_speed
    load(game, save(game))

    trap = game.trap_handler.traps[-1]
    assert len(trap.arrows) == 3
    for arrow in trap.arrows:
        assert arrow in game.item_handler.items
        assert not arrow.pickup_allowed, "The player can pick up the arrows of the trap"
    check(errors)


def test_tomb_pressure_plate_keeps_its_tombs_when_loaded_from_the_menu(start, errors, tmp_path):
    game = start(keys.ancient_tomb)
    assert game.trap_handler.trap_spawner.Spawn_Traps(tuple(game.player.pos), keys.tomb_pressure_plate)
    saved = save(game)
    tombs = saved["decoration", keys.effigy_tomb]
    assert tombs

    game = create_game(tmp_path)
    game.state_machine.Game_Load()
    assert level_contents(game) == saved

    enemies = len(game.enemy_handler.enemies)
    game.trap_handler.traps[-1].Apply_Entity_Effect(game.player)
    assert len(game.enemy_handler.enemies) == enemies + tombs, "An enemy should rise from every tomb"
    check(errors)


@pytest.mark.parametrize("dungeon, type", in_every_dungeon("decoration", decoration_types))
def test_decoration(start, errors, dungeon, type):
    game = start(dungeon)
    handler = game.decoration_handler
    handler.spawn_methods = handler.decoration_spawner.All_Spawn_Methods()
    decoration = handler.Decoration_Spawner(type, tuple(game.player.pos))
    assert decoration
    if decoration.link_to_other:
        partner = handler.Decoration_Spawner(type, tuple(game.player.pos))
        decoration.Set_Linked_Decoration(partner)
        partner.Set_Linked_Decoration(decoration)
    play(game, FRAMES_TO_PLAY)
    saved = save(game)

    if decoration.category == keys.decoration: # Torches are picked up instead
        decoration.Open()
    play(game, 60)
    load(game, saved)
    check(errors)


@pytest.mark.parametrize("dungeon, type", in_every_dungeon("enemy", enemy_types))
def test_enemy(start, errors, dungeon, type):
    game = start(dungeon)
    x, y = game.player.pos
    enemy = game.enemy_handler.Enemy_Spawner([x + 40, y], type)
    assert enemy
    play(game, 200)
    saved = save(game)

    enemy.Damage_Taken(1, (keys.slash, 0), (1, 0), game.player)
    play(game, 30)
    enemy.Damage_Taken(10**6, (keys.slash, 0), (1, 0), game.player)
    play(game, FRAMES_TO_PLAY)
    load(game, saved)
    check(errors)


@pytest.mark.parametrize("type", [case("ability", type) for type in loaded(ABILITY_REGISTRY)])
def test_ability(game, errors, type):
    enemy = spawn_target(game)
    ability = enemy.intent_manager.behavior_manager.ability_handler.Get_Ability(type)
    assert ability
    saved = save(game)

    ability.Activate()
    play(game, FRAMES_TO_PLAY)
    load(game, saved)
    check(errors)


@pytest.mark.parametrize("type", [keys.dash, keys.jump, keys.rage, keys.invulnerable])
def test_ability_ends_and_goes_on_cooldown(game, type):
    enemy = spawn_target(game)
    handler = enemy.intent_manager.behavior_manager.ability_handler
    ability = handler.Get_Ability(type)
    handler.Trigger_Ability(ability)
    assert handler.is_running_ability

    for _ in range(60 * 10):
        enemy.health = enemy.max_health
        game.enemy_handler.Update(1 / 60)
        if not handler.is_running_ability:
            break

    assert not handler.is_running_ability
    assert ability.Get_Cooldown() > 0


def test_faded_hourglass_slows_enemies_for_a_while(game):
    enemy = spawn_target(game)
    hourglass = Faded_Hourglass(game, keys.faded_hourglass, game.player.pos, 3, 1)
    hourglass.Find_Nearby_Entities_Mouse = lambda: setattr(hourglass, "nearby_entities", [enemy])
    hourglass.Slow_Enemies()

    hourglass.Update(2)
    assert enemy.Get_Effect(keys.slow).effect_strength

    hourglass.Update(2)
    hourglass.Update(1 / 60)
    assert not enemy.Get_Effect(keys.slow).effect_strength
