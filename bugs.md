Items sometimes dissapear from inventory
Attack direction not calculated correctly




FAILED tests/test_registries.py::test_no_name_is_registered_twice - AssertionError: assert {'keys.blood_...d_shrine.py']} == {}
FAILED tests/test_registries.py::test_everything_a_dungeon_wants_to_spawn_exists[ancient_tomb] - AssertionError: assert {'effigy_tomb'} == set()
FAILED tests/test_registries.py::test_loot[utility-faded_hourglass] - AssertionError: The item did not spawn
FAILED tests/test_registries.py::test_loot[potion-healing] - AssertionError: The item did not spawn
FAILED tests/test_registries.py::test_loot[potion-regen] - AssertionError: The item did not spawn
FAILED tests/test_registries.py::test_loot[potion-increase_souls] - AssertionError: The item did not spawn
FAILED tests/test_registries.py::test_loot[potion-speed] - AssertionError: The item did not spawn
FAILED tests/test_registries.py::test_loot[potion-increase_strength] - AssertionError: The item did not spawn
FAILED tests/test_registries.py::test_loot[potion-invisibility] - AssertionError: The item did not spawn
FAILED tests/test_registries.py::test_loot[potion-silence] - AssertionError: The item did not spawn
FAILED tests/test_registries.py::test_loot[potion-fire_resistance] - AssertionError: The item did not spawn
FAILED tests/test_registries.py::test_loot[potion-frozen_resistance] - AssertionError: The item did not spawn
FAILED tests/test_registries.py::test_loot[potion-poison_resistance] - AssertionError: The item did not spawn
FAILED tests/test_registries.py::test_loot[potion-vampiric] - AssertionError: The item did not spawn
FAILED tests/test_registries.py::test_loot[potion-arcane_hunger] - AssertionError: The item did not spawn
FAILED tests/test_registries.py::test_loot[potion-luck] - AssertionError: The item did not spawn
FAILED tests/test_registries.py::test_rune[arcane_conduit_rune] - AttributeError: 'Arcane_Conduit' object has no attribute 'effect'
FAILED tests/test_registries.py::test_rune[arcane_hunger_rune] - AttributeError: 'Arcane_Hunger' object has no attribute 'effect'
FAILED tests/test_registries.py::test_rune[magnet_rune] - AttributeError: 'Arcane_Hunger' object has no attribute 'effect'
FAILED tests/test_registries.py::test_rune[freeze_storm_rune] - TypeError: Ice_Shooter.Shoot_Particles() takes 1 positional argument but 4 were given
FAILED tests/test_registries.py::test_rune[poison_plume_rune] - TypeError: Poison_Plume.Update() missing 1 required positional argument: 'power'
FAILED tests/test_registries.py::test_rune[soul_reap_rune] - AssertionError: The rune did not spawn
FAILED tests/test_registries.py::test_weapon[5-bow] - assert None is <scripts.entities.items.weapons.ranged_weapons.bow.Bow object at 0x0000025A7383A210>
FAILED tests/test_registries.py::test_weapon[5-sceptre] - TypeError: Sceptre.Update() takes from 1 to 2 positional arguments but 3 were given
FAILED tests/test_registries.py::test_weapon[5-hatchet] - assert None is <scripts.entities.items.weapons.projectiles.hatchet.Hatchet object at 0x0000025A03D18910>
FAILED tests/test_registries.py::test_weapon[5-crossbow] - TypeError: Ranged_Weapon.__init__() got an unexpected keyword argument 'max_animation'
FAILED tests/test_registries.py::test_weapon[5-scythe] - assert None is <scripts.entities.items.weapons.close_combat.scythe.Scythe object at 0x0000025A0818D590>
FAILED tests/test_registries.py::test_weapon[200-bow] - assert None is <scripts.entities.items.weapons.ranged_weapons.bow.Bow object at 0x0000025A048F60D0>
FAILED tests/test_registries.py::test_weapon[200-sceptre] - TypeError: Sceptre.Update() takes from 1 to 2 positional arguments but 3 were given
FAILED tests/test_registries.py::test_weapon[200-hatchet] - assert None is <scripts.entities.items.weapons.projectiles.hatchet.Hatchet object at 0x0000025A03A32FD0>
FAILED tests/test_registries.py::test_weapon[200-crossbow] - TypeError: Ranged_Weapon.__init__() got an unexpected keyword argument 'max_animation'
FAILED tests/test_registries.py::test_weapon[200-scythe] - assert None is <scripts.entities.items.weapons.close_combat.scythe.Scythe object at 0x0000025A0265C910>
FAILED tests/test_registries.py::test_trap[ancient_tomb-spike_trap] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_trap[ancient_tomb-rubble] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_trap[ancient_tomb-spike_poison_trap] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_trap[ancient_tomb-pit_trap] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_trap[ancient_tomb-lava_env] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_trap[ancient_tomb-water_env] - AttributeError: 'Water' object has no attribute 'slow_amount'
FAILED tests/test_registries.py::test_trap[ancient_tomb-ice_env] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_trap[ancient_tomb-arrow_trap] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_trap[ancient_tomb-bell_pressure_plate] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_trap[ancient_tomb-tomb_pressure_plate] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_trap[ancient_tomb-soul_trap] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_trap[crystal_caverns-water_env] - AttributeError: 'Water' object has no attribute 'slow_amount'
FAILED tests/test_registries.py::test_decoration[ancient_tomb-hunter_shrine] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-chest] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-mimic_chest] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-campfire] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-lever] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-teleportation_circle] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-door_basic] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-fragile_wall] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-bones] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-portal_shrine] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-soul_well] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-vase] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-weapon_rack] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-plinth] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-potion_table] - AttributeError: 'Potion_Table' object has no attribute 'Spawn_Loot'
FAILED tests/test_registries.py::test_decoration[ancient_tomb-torch] - AttributeError: 'Torch' object has no attribute 'Open'
FAILED tests/test_registries.py::test_decoration[ancient_tomb-boss_room] - TypeError: Boss_Room.__init__() missing 1 required positional argument: 'level'
FAILED tests/test_registries.py::test_decoration[ancient_tomb-blood_shrine] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-sacrifice_shrine] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-bookshelf] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[ancient_tomb-rune_shrine] - AttributeError: 'Game' object has no attribute 'rune_handler'. Did you mean: 'menu_handler'?
FAILED tests/test_registries.py::test_decoration[ancient_tomb-brazier] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_decoration[crystal_caverns-potion_table] - AttributeError: 'Potion_Table' object has no attribute 'Spawn_Loot'
FAILED tests/test_registries.py::test_decoration[crystal_caverns-torch] - AttributeError: 'Torch' object has no attribute 'Open'
FAILED tests/test_registries.py::test_decoration[crystal_caverns-boss_room] - TypeError: Boss_Room.__init__() missing 1 required positional argument: 'level'
FAILED tests/test_registries.py::test_enemy[ancient_tomb-skeleton_warrior] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_enemy[ancient_tomb-skeleton_ranger] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_enemy[ancient_tomb-spider] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_enemy[ancient_tomb-wight_king] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_enemy[ancient_tomb-vampire] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_enemy[ancient_tomb-skeleton_bell_toller] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_enemy[ancient_tomb-skeleton_cleric] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_enemy[ancient_tomb-skeleton_undertaker] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_enemy[ancient_tomb-skeleton_warlock] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_enemy[ancient_tomb-skeleton_guardian] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_enemy[ancient_tomb-skeleton_banner_bearer] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_enemy[ancient_tomb-shade] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_enemy[ancient_tomb-phantom] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_enemy[ancient_tomb-wraith] - AssertionError: (lost, gained) by saving and loading
FAILED tests/test_registries.py::test_enemy[ancient_tomb-ghoul] - AssertionError: (lost, gained) by saving and loading
ERROR tests/test_registries.py::test_loot[utility-faded_hourglass] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_rune[poison_cloud_rune] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_rune[soul_reap_rune] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_weapon[5-bow] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_weapon[5-hatchet] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_weapon[5-scythe] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_weapon[200-torch] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_weapon[200-bow] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_weapon[200-hatchet] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_weapon[200-scythe] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_effect[arcane_conduit] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_trap[ancient_tomb-water_env] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_trap[ancient_tomb-ice_env] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_trap[ancient_tomb-arrow_trap] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_trap[crystal_caverns-lava_env] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_trap[crystal_caverns-water_env] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_trap[crystal_caverns-ice_env] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_decoration[crystal_caverns-harmonic_crystal] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_decoration[crystal_caverns-crystal_fountain] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_enemy[ancient_tomb-skeleton_warlock] - AssertionError: Errors were caught and printed:
ERROR tests/test_registries.py::test_enemy[crystal_caverns-earth_elemental] - AssertionError: Errors were caught and printed: