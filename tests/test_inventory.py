# tests/test_inventory.py
# Uses the inventory in a real game, with the mouse clicks and drags a player would make.
import random

import pygame
import pytest

from main import Game
from scripts.engine.keys.keys import keys

FRAME = 1 / 60
BAG = 0         # Slots 0-8 hold items and weapons
RUNE = 9        # Slots 9-11 hold runes
WEAPON = 12     # Slots 12-13 hold weapons, one of them is active
FPS = [30, 60, 144]


@pytest.fixture(scope="module")
def level():
    random.seed(1)
    game = Game()
    game.delta_time = FRAME
    game.state_machine.New_Game()
    game.enemy_handler.enemies.clear()
    play(game, 2)
    return game


@pytest.fixture
def game(level, monkeypatch):
    level.inventory.Clear_Inventory()
    move_mouse(level, monkeypatch, (400, 20))
    play(level, 40)
    return level


def play(game, frames, fps=60):
    for _ in range(frames):
        game.state_machine.Game_Loop(1 / fps)


def slot(game, index):
    return game.inventory.inventory[index]


def contents(game):
    return {slot.index: slot.item for slot in game.inventory.inventory if slot.item}


def loot(game, type=keys.recall_scroll):
    return game.item_handler.Spawn_Item_By_Type(keys.utility, game.player.pos, type=type)


def sword(game):
    return game.item_handler.Spawn_Weapon(game.player.pos, keys.sword)


def rune(game):
    return game.item_handler.Spawn_Rune(game.player.pos, keys.healing_rune, 50)


def put(game, index, item):
    assert slot(game, index).Add_Item(item)
    play(game, 1)
    return item


def move_mouse(game, monkeypatch, pos, event=pygame.MOUSEMOTION, **values):
    window = game.window
    pos = [pos[i] * window.scale + window.offset[i] for i in (0, 1)]
    monkeypatch.setattr(pygame.mouse, "get_pos", lambda: pos)
    pygame.event.clear()
    pygame.event.post(pygame.event.Event(event, pos=pos, **values))
    game.input_update.Input_Handler()


def press(game, monkeypatch, pos):
    move_mouse(game, monkeypatch, pos, pygame.MOUSEBUTTONDOWN, button=1)


def release(game, monkeypatch, pos):
    move_mouse(game, monkeypatch, pos, pygame.MOUSEBUTTONUP, button=1)


def click(game, monkeypatch, index, seconds=0.08, fps=60):
    pos = slot(game, index).rect().center
    press(game, monkeypatch, pos)
    play(game, max(1, round(seconds * fps)), fps)
    release(game, monkeypatch, pos)
    play(game, max(1, round(0.05 * fps)), fps)


def drag(game, monkeypatch, index, pos):
    press(game, monkeypatch, slot(game, index).rect().center)
    play(game, 15)
    move_mouse(game, monkeypatch, pos)
    play(game, 3)
    release(game, monkeypatch, pos)
    play(game, 2)


def drag_to_slot(game, monkeypatch, source, target):
    drag(game, monkeypatch, source, slot(game, target).rect().center)


def held(game):
    return game.player.weapon_handler.active_weapon


# ---- Moving items ----

def test_item_moves_to_an_empty_slot(game, monkeypatch):
    item = put(game, BAG, loot(game))
    drag_to_slot(game, monkeypatch, BAG, 4)
    assert contents(game) == {4: item}
    assert item.inventory_index == 4


def test_items_swap_places(game, monkeypatch):
    first, second = put(game, BAG, loot(game)), put(game, 3, sword(game))
    drag_to_slot(game, monkeypatch, BAG, 3)
    assert contents(game) == {BAG: second, 3: first}


@pytest.mark.parametrize("source, target", [(WEAPON, BAG), (BAG, WEAPON), (BAG, RUNE), (RUNE, BAG)])
def test_swaps_that_do_not_fit_keep_both_items(game, monkeypatch, source, target):
    make = {WEAPON: sword, BAG: loot, RUNE: rune}
    before = {index: put(game, index, make[index](game)) for index in (source, target)}
    drag_to_slot(game, monkeypatch, source, target)
    assert contents(game) == before


def test_item_dropped_far_away_stays_in_its_slot(game, monkeypatch):
    item = put(game, BAG, loot(game))
    drag(game, monkeypatch, BAG, (20, 20))
    assert contents(game) == {BAG: item}


def test_item_dropped_next_to_the_player_lands_on_the_floor(game, monkeypatch):
    item = put(game, BAG, loot(game))
    play(game, 120)  # Let the camera settle on the player
    center = game.player.rect().center
    drag(game, monkeypatch, BAG, [center[i] - game.render_scroll[i] for i in (0, 1)])
    assert contents(game) == {}
    assert item in game.item_handler.items
    assert not item.picked_up


def test_item_is_still_saved_while_it_is_dragged(game, monkeypatch):
    put(game, BAG, loot(game))
    press(game, monkeypatch, slot(game, BAG).rect().center)
    play(game, 15)
    move_mouse(game, monkeypatch, (20, 20))
    play(game, 3)
    game.inventory.Save_Inventory_Data()
    release(game, monkeypatch, (20, 20))
    play(game, 2)
    assert BAG in game.inventory.saved_data


# ---- Clicking ----

@pytest.mark.parametrize("fps", FPS)
@pytest.mark.parametrize("seconds", [0.03, 0.1, 0.3])
def test_clicking_an_item_uses_it_once(game, monkeypatch, fps, seconds):
    item = put(game, BAG, loot(game))
    used = []
    monkeypatch.setattr(item, "Activate", lambda: used.append(1))
    click(game, monkeypatch, BAG, seconds, fps)
    assert used == [1]
    assert contents(game) == {BAG: item}


@pytest.mark.parametrize("fps", FPS)
def test_double_click_equips_and_unequips_a_weapon(game, monkeypatch, fps):
    weapon = put(game, BAG, sword(game))
    for index, expected in ((BAG, weapon), (WEAPON, None)):
        click(game, monkeypatch, index, fps=fps)
        click(game, monkeypatch, index, fps=fps)
        play(game, fps)
        assert held(game) is expected
    assert contents(game) == {BAG: weapon}


@pytest.mark.parametrize("index, key", list(enumerate("123456789zxc")))
def test_shortcut_key_uses_the_item_in_its_slot(game, monkeypatch, index, key):
    used = []
    for i in range(12):
        item = rune(game) if i >= RUNE else loot(game)
        monkeypatch.setattr(item, "Activate", lambda i=i: used.append(i))
        slot(game, i).Add_Item(item)
    monkeypatch.setattr(game.keyboard_handler, "is_key_pressed", lambda k: k == pygame.key.key_code(key))
    game.inventory.Update(FRAME)
    assert used == [index]


# ---- Equipping ----

def test_weapon_is_held_only_while_it_is_in_the_active_slot(game, monkeypatch):
    weapon = put(game, BAG, sword(game))
    assert held(game) is None
    drag_to_slot(game, monkeypatch, BAG, WEAPON)
    assert held(game) is weapon and weapon.equipped
    drag_to_slot(game, monkeypatch, WEAPON, BAG)
    assert held(game) is None and not weapon.equipped


def test_scrolling_switches_weapon(game):
    first, second = sword(game), sword(game)
    slot(game, WEAPON).Add_Item(first)
    slot(game, WEAPON + 1).Add_Item(second)
    for expected in (second, first) * 2:
        game.inventory.Increment_Weapon_Inventory()
        play(game, 1)
        assert held(game) is expected
        assert [first.equipped, second.equipped] == [expected is first, expected is second]


# ---- Picking up ----

def test_picked_up_items_stack_before_using_a_new_slot(game):
    first, second = (game.item_handler.Spawn_Item_By_Type(keys.valuable, game.player.pos, type=keys.gold) for _ in range(2))
    for item in (first, second):
        item.max_amount = 10
    first.Set_Amount(7)
    second.Set_Amount(5)

    assert first.Pick_Up() and second.Pick_Up()
    assert [item.amount for item in contents(game).values()] == [10, 2]
    assert game.inventory.Check_Gold_In_Inventory() == 12


def test_picked_up_items_use_the_bag_and_runes_the_rune_slots(game):
    weapon, spell = sword(game), rune(game)
    assert weapon.Pick_Up() and spell.Pick_Up()
    assert contents(game) == {BAG: weapon, RUNE: spell}


def test_full_bag_refuses_items(game):
    for index in range(9):
        slot(game, index).Add_Item(loot(game))
    item = sword(game)
    assert not item.Pick_Up()
    assert item not in contents(game).values()


# ---- Using items on each other ----

def test_gem_goes_into_the_weapon(game, monkeypatch):
    weapon = put(game, BAG, sword(game))
    weapon.Add_Gem_Slot(1)
    gems = len(weapon.gem_handler.gems)
    gem = game.item_handler.Spawn_Item_By_Type(keys.gem, game.player.pos, rarity_value=50)
    put(game, 1, gem)
    drag_to_slot(game, monkeypatch, 1, BAG)
    assert contents(game) == {BAG: weapon}
    assert len(weapon.gem_handler.gems) == gems + 1


def test_last_steel_ingot_repairs_the_weapon_and_is_used_up(game, monkeypatch):
    weapon = put(game, BAG, sword(game))
    weapon.durability = weapon.max_durability // 2
    ingot = put(game, 1, game.item_handler.Spawn_Item_By_Type(keys.ingot, game.player.pos, type=keys.Steel_ingot))
    ingot.amount = 1
    before = weapon.durability
    drag_to_slot(game, monkeypatch, 1, BAG)
    assert weapon.durability > before
    assert contents(game) == {BAG: weapon}


def test_copper_ingot_adds_to_utility_items(game, monkeypatch):
    item = put(game, BAG, loot(game))
    before = item.max_amount
    ingot = put(game, 1, game.item_handler.Spawn_Item_By_Type(keys.ingot, game.player.pos, type=keys.copper_ingot))
    ingot.amount = 2
    drag_to_slot(game, monkeypatch, 1, BAG)
    assert item.max_amount > before
    assert contents(game) == {BAG: item, 1: ingot}


# ---- Gold and arrows ----

def test_arrows_are_used_one_at_a_time(game):
    for index, amount in ((0, 1), (1, 2)):
        arrow = game.item_handler.Spawn_Weapon(game.player.pos, keys.arrow)
        arrow.max_amount = 10
        arrow.Set_Amount(amount)
        slot(game, index).Add_Item(arrow)
    assert game.inventory.Get_Total_Arrows() == 3
    assert [game.inventory.Find_Arrow() for _ in range(4)] == [True, True, True, False]
    assert contents(game) == {}


def test_gold_is_paid_from_several_stacks(game):
    for index, amount in ((0, 3), (5, 4)):
        gold = game.item_handler.Spawn_Item_By_Type(keys.valuable, game.player.pos, type=keys.gold)
        gold.Set_Amount(amount)
        slot(game, index).Add_Item(gold)
    assert not game.inventory.Pay_Gold(8)
    assert game.inventory.Pay_Gold(5)
    assert game.inventory.Check_Gold_In_Inventory() == 2


# ---- Items that used to crash ----

@pytest.mark.parametrize("category, type", [
    (keys.utility, keys.echo_bell), (keys.bomb, keys.vampiric_bomb),
    (keys.revive, keys.phoenix_feather), (keys.revive, keys.light_pendant),
])
def test_item_can_be_carried_and_used_next_to_the_player(game, monkeypatch, category, type):
    item = game.item_handler.Spawn_Item_By_Type(category, game.player.pos, type=type)
    assert item and item.Pick_Up()
    click(game, monkeypatch, BAG)
    center = game.player.rect().center
    pos = [center[i] - game.render_scroll[i] for i in (0, 1)]
    press(game, monkeypatch, pos)
    play(game, 3)
    release(game, monkeypatch, pos)
    play(game, 90)
    if category != keys.revive:
        assert contents(game) == {}


def test_phoenix_feather_revives_once(game):
    health = game.player.health
    feather = game.item_handler.Spawn_Item_By_Type(keys.revive, game.player.pos, type=keys.phoenix_feather)
    assert feather.Pick_Up()
    assert game.inventory.Revive()
    assert game.player.health == feather.health_on_revive
    assert contents(game) == {}
    assert not game.inventory.Revive()
    game.player.Set_Health(health)
