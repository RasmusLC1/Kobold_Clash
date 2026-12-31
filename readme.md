# Kobold Clash

A 2D roguelike dungeon crawler built from scratch in Python and Pygame, with no game engine, Entity Component System or physics library. Pathfinding, lighting, level generation, enemy AI, save/load and the effect system are all hand-written.

I started this in August 2024 and have kept building on it since. It's partly a game I'd like to release, and partly a place to practise maintaining a large codebase the way I would at work.

## Why build the engine instead of using one

I wanted to understand the problems an engine solves for you instead of relying on the solution. A* for 100 enemies without stutter, fog-of-war that doesn't leak through corners, and saving a deeply interconnected world without corrupting it are all things that engines usually handles behind the scenes. But I wanted to understand how and this is the project that taught me.

The trade-off is real: this took much longer than using Godot or Unity, and the older systems (inventory and weapons, in particular) show it. But the newer systems, like the enemy AI, show why it was worth it and how much I've learnt from this project.

## What's in the game

- **Two dungeon types**, the Ancient Tomb and the Crystal Caverns, each with its own enemies, decorations, traps and tile set. New runs currently always generate the Crystal Caverns; the Ancient Tomb is switched off in `level_loader.py` while I work on it. Later more dungeons will be added, for now the focus is on engine over content.
- **Responsive AI** There are two seperate AI's running in the game. The first and most obvious is the enemies AI, they can pathfind, patrol, react to player decisions, analyse terrain etc. The second is more hidden and acts as a game master, called "The Awakening", this responds to player actions and spawns enemies, applies buffs and debuffs and changes the dungeon.
- **Procedurally generated levels** with lakes, loot rooms and boss rooms
- **A large enemy roster:** skeletons, dwellers, void spawn, elementals and mythical bosses
- **Combat** with melee, ranged and magic weapons, shields, bombs and a rune system
- **Shrines, traps, chests, levers and portals** to interact with
- **Over 40 status effects**, some of which interact with each other
- **A minimap, inventory and HUD**, plus save/load

## Engine systems

- **Raycaster:** drives visibility, lighting and the minimap, and keeps a list of active tiles so entities out of range aren't updated
- **Spatially aware AI:** enemies read the environment and adapt to the player's actions, state and behaviour
- **The Awakening:** an AI director that shapes the player's experience by changing the dungeon in response to what they do
- **Dynamic lighting:** explosions, projectiles, the player and moving light sources are tracked in real time
- **Particle engine:** a pre-allocated pool of 200 particles that grows on demand, so effects like wall impacts and fire rarely allocate during a frame
- **Clatter:** noise made by the player travels through the dungeon and draws enemies in
- **Font engine:** renders all text from pixel-art sheets and changes style with status effects

## Systems worth looking at

### Pathfinding queue
Running full A* for 100+ enemies on the same frame causes stutter, so requests are spread across frames. `Enemy_Pathfinding_Handler` uses a `deque` for O(1) queue operations and two priority streams: enemies actively chasing the player, and a low-priority one for idle patrols, so patrolling never competes with combat. Sorting is throttled to once per frame with a simple latch instead of on every insertion.

Paths prefer routes with some clearance from the walls. If there isn't one, enemies up to one tile wide fall back to a map that allows narrow corridors, while larger enemies stay out of gaps they can't fit through.

Look in: `scripts/engine/pathfinding/`, `scripts/entities/moving_entities/enemies/enemy_pathfinding_handler.py`

### Spatial knowledge hub
Tiles cache their local boundaries and the entities on them, so situational queries ("what is next to this tile?", "who is standing here?") are O(1) lookups instead of scans.
Look in: `scripts/engine/tilemap/`

### Registries instead of subclassing
Decorations, light sources, traps, abilities and effects register themselves with a decorator (for example `@register_trap`) into a plain dictionary at import time. Each package has a `load_all.py` whose only job is importing every module so the decorators run. Adding a new trap means writing the class and adding one import line, and the spawner doesn't change. Enemies are the exception: each dungeon type lists its own in a spawn table.

It has a cost: a missing import means a type silently doesn't exist instead of crashing loudly, and import order can bring back circular imports that are hard to trace. I think it's worth it for a project that keeps growing content, but I wouldn't use it everywhere.

### Enemy behaviour and abilities
Enemies are assembled from a behaviour profile and a set of abilities, split into active abilities (dash, charge, jump attack, healer, rally) and passive ones (ethereal, anti-magic, crystal scale, bone seeker, echo location). A shared intent manager decides what an enemy does each frame. New enemy variety mostly comes from recombining existing parts.
Look in: `scripts/entities/moving_entities/enemies/behavior/`

### Fog of war and lighting
360° raycasting for visibility, with per-source tile lighting on top. The two hard parts of the lighting: stepping rays in half-tile increments so light doesn't leak through a diagonal wall corner, and using true Euclidean distance for falloff so light is a circle instead of a diamond. Ray vectors are precomputed instead of being recalculated every frame.
Look in: `scripts/engine/ray_caster.py`, `scripts/engine/lights/`

### The Awakening (AI director)
Loosely inspired by Left 4 Dead's director. Noise triggers it, and it weighs its options by the current awakening level and how many enemies are alive, instead of following a fixed script. It's a state machine that dispatches to world-mutation functions (spawn enemies, buff enemies, block doors, replace chests, debuff the player, spawn elites) from a weighted table that shifts over time.
Look in: `scripts/engine/awakening/`

### Clatter (sound-based AI)
Noise made by the player and by combat travels through the world, and enemies subscribe to it. This is what lets certain enemies locate the player by sound.
Look in: `scripts/engine/awakening/clatter.py`, `scripts/entities/moving_entities/enemies/clatter_subscription.py`

### Procedural generation
Cave-style layouts use cellular automata and noise maps, with circle and rectangle rooms layered on for structured areas such as boss and loot rooms.
Look in: `scripts/level_generation/`

### Status effects
Effects are defined once in a registry and instantiated lazily, so an entity only pays for a `Poison` instance the first time it's poisoned, and that instance is reused afterwards. Some effects read each other's state directly, which keeps interactions simple to write but makes the coupling implicit, so it's worth knowing when reading that code.

### Save/load
Every subsystem that owns persistent state implements its own `Save_Data` and `Load_Data`, and a central manager collects them into one dictionary and writes it with `pickle`. The save is written to a temporary file that only replaces the old one once it's complete, so a crash mid-save leaves the previous save intact.

Look in: `scripts/game/save_load_manager.py`, `scripts/game/level_loader.py`

## Tests

The suite uses pytest and covers pathfinding, spatial queries, raycasting, lighting, level generation, enemy AI and abilities, effects, traps, decorations, the player and the game initialiser. Most components are tested in isolation with mocks. `tests/test_full_game.py` runs the real game instead: it generates levels, plays them, saves and loads, and checks that the level comes back the same. Everything runs headless, so no game window opens.

```sh
python -m pytest
python -m pytest --ignore=tests/test_full_game.py   # skip the slower full-game tests
python -m pytest --cov                              # coverage report
```

## Running the game

```sh
pip install -r requirements.txt
python main.py
```

Developed and tested on Python 3.14.

### Controls

| Input | Action |
| --- | --- |
| W A S D | Move |
| Mouse | Aim |
| Left click | Attack, or hold to charge |
| Scroll wheel | Switch weapon |
| Space | Roll |
| Left Alt | Backstep |
| E | Pick up items, open chests and doors, use shrines |
| 1-9, Z, X, C | Use the item or rune in that inventory slot |
| Esc | Pause menu |
| P / T | Hold to show hitboxes / tiles (debug) |

## Project structure

```
Kobold_Clash/
├── scripts/
│   ├── engine/            # Reusable systems: pathfinding, tilemap, lights, particles,
│   │                      # awakening, sound, fonts, raycaster
│   ├── entities/          # Game content: moving entities, items, decorations, traps
│   ├── level_generation/  # Dungeon generation
│   ├── game/              # State machine, update loops, save/load
│   ├── input/             # Keyboard and mouse
│   └── interface/         # Menus, inventory, HUD
├── tests/                 # pytest suite
├── data/                  # Sprites, sounds, maps
├── design_document.md
└── main.py
```

## State of the codebase

- **Newer systems** (enemy AI, lighting, tiles, effects, registries) reflect how I design now.
- **Older systems** (inventory, weapons) are due for refactoring and show where the project started.
