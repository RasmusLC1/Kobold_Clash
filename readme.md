# Kobold Clash

A 2D roguelike dungeon crawler built from scratch in Python and Pygame, with no game engine, Entity Component System or physics library. Pathfinding, lighting, level generation, enemy AI, save/load and the effect system are all hand-written.

<<<<<<< Updated upstream
I started this in August 2024 and have kept working on it since, on and off, treating it partly as a real product I'd like to eventually release, and partly as a space to practice building and maintaining a codebase the way I would at work — with tests, PR-style self-review, and refactors instead of rewrites.

---
## How to Run
## How to Run

* **Prerequisites:** Python 3.11+ and Pip must be installed in advance.
* **Install dependencies:**
  ```powershell
  # Windows (Python Launcher)
  py -m pip install -r requirements.txt

  # macOS / Linux
  python3 -m pip install -r requirements.txt
  
* To run the game run py main.py
* To run the test suite py -m pytest
---
=======
I started this in August 2024 and have kept building on it since whenever I have time. It's partly a game I'd like to release, and partly a place to practise maintaining a large codebase the way I would at work.
>>>>>>> Stashed changes

## Why build the engine instead of using one

I wanted to understand the problems an engine solves for you instead of relying on the solution. A* for 100+ enemies without stutter, fog-of-war that doesn't leak through corners, and saving a deeply interconnected world without corrupting it are all easy to wave away with "the engine handles that." Here I couldn't.

The trade-off is real: this took much longer than using Godot or Unity, and the older systems (inventory and weapons, in particular) show it. I'd rather that be visible than hidden. But newer systems shows the payoff and how much this project has taught me.

## What's in the game

- **Cached Raycaster** The raycaster is central and used throughout the engine, therefore optimising it as much as possible has been critical
- **Two dungeon types**, the Ancient Tomb and the Crystal Caverns, each with its own enemies, decorations, traps and tile set, built on shared systems
- **Procedurally generated levels** from cellular automata, noise maps and room generators, with lakes, loot rooms and boss rooms
- **A large enemy roster** with composable behaviours and abilities: skeletons, dwellers, void spawn, elementals and mythical bosses
- **Combat** with melee, ranged and magic weapons, shields, bombs, rune system and 
- **Shrines, traps, chests, levers and portals** to interact with
- **26 unique status effects** that interact with each other (a wet enemy that is immune to fire but vulnerable to electricity)
- **Save/load** across every subsystem using a centralised handler
- **A minimap, inventory UI and HUD**
- **Dynamic lighting** Explosions, projetiles, player and moving light sources are all tracked in real time
- **Spatially aware AI** Enemies are aware of the environment and will adapt to player actions, state and behavior
- **Game Master** The awakening is resposible for creating the player experience and will alter the dungeon depending on player actions
- **Custom font engine** Responsible for rendering all text dynamically in the game based on different pixel art sheet, will dynamically change with status effects
- **Particle engine** Thousands of particles are lazily loaded and can be activated for example on impacting a wall or from a fire
- **Noise engine** Sound is dynamically created by player actions and travels across the dungeon


## Systems worth looking at

### Pathfinding queue
Running full A* for 50+ enemies on the same frame causes stutter, so requests are spread across frames. `Enemy_Pathfinding_Handler` uses a `deque` for O(1) queue operations and two priority streams: enemies actively chasing the player, and a low-priority one for idle patrols, so patrolling never competes with combat. Sorting is throttled to once per frame with a simple latch instead of on every insertion.
Look in: `scripts/engine/pathfinding/`, `scripts/entities/moving_entities/enemies/enemy_pathfinding_handler.py`

### Spatial knowledge hub
Tiles cache their local boundaries and the entities on them, so situational queries ("what is next to this tile?", "who is standing here?") are O(1) lookups instead of scans.
Look in: `scripts/engine/tilemap/`

### Registries instead of subclassing
Enemies, decorations, traps, abilities and effects register themselves with a decorator (for example `@register_trap`) into a plain dictionary at import time. Each package has a `load_all.py` whose only job is importing every module so the decorators run. Adding a new trap means writing the class and adding one import line, and the spawner doesn't change.

It has a cost: a missing import means a type silently doesn't exist instead of crashing loudly, and import order can bring back circular imports that are hard to trace. I think it's worth it for a project that keeps growing content, but I wouldn't use it everywhere.

### Enemy behaviour and abilities
Enemies are assembled from a behaviour profile and a set of abilities, split into active abilities (dash, charge, jump attack, healer, rally) and passive ones (ethereal, anti-magic, crystal scale, bone seeker, echo location). A shared intent manager decides what an enemy does each frame. New enemy variety mostly comes from recombining existing parts.
Look in: `scripts/entities/moving_entities/enemies/behavior/`

### Fog of war and lighting
360° raycasting for visibility, with additive per-source tile lighting on top. The two hard parts: stepping rays in half-tile increments so a diagonal wall corner can't be seen through, and using true Euclidean distance for falloff so light is a circle instead of a diamond. Ray vectors are precomputed outside the render loop, and tile surfaces are cached to minimise redraws.
Look in: `scripts/engine/ray_caster.py`, `scripts/engine/lights/`

### The Awakening (AI director)
Loosely inspired by Left 4 Dead's director. It watches the player's noise and the density of the current room, then adjusts spawn rates and traps in response, instead of following a fixed script. It's a state machine that dispatches to world-mutation functions (spawn enemies, buff enemies, block doors, debuff the player, spawn elites) from a weighted table that shifts over time.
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
Every subsystem that owns persistent state implements its own `Save_Data` and `Load_Data`, and a central manager collects them into one dictionary and writes it with `pickle`. The file write is guarded so a crash mid-save can't leave a corrupted file that blocks the next launch.

## Tests

The suite uses pytest and covers pathfinding, spatial queries, raycasting, lighting, level generation, enemy AI and abilities, effects, traps, decorations, the player and the game initialiser. Components are tested in isolation with mock architectures, so no live game window is needed.

```sh
pytest
pytest --cov      # coverage report
```

<!-- TODO: add the coverage percentage, e.g. "Current coverage: NN%" -->

## Running the game

```sh
pip install -r requirements.txt
python main.py
```

<!-- TODO: Python version, controls, and whether a packaged build exists (main.spec suggests PyInstaller) -->

## Project structure

<details>
<summary>Show structure</summary>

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

</details>

## State of the codebase

- **Newer systems** (enemy AI, lighting, tiles, effects, registries) reflect how I design now.
- **Older systems** (inventory, weapons) are due for refactoring and show where the project started.
- Known bugs and next steps are in `bugs.md`. 
