from scripts.entities.moving_entities.enemies.ancient_tomb.ancient_tomb_spawn import Ancient_Tomb_Spawn
from scripts.entities.moving_entities.enemies.crystal_caverns.crystal_cavern_spawn import Crystal_Cavern_Spawn
from scripts.entities.moving_entities.enemies.enemy_pathfinding_handler import Enemy_Pathfinding_Handler
from scripts.entities.moving_entities.enemies.clatter_subscription import Clatter_Subscription
from scripts.engine.keys.keys import keys
import random

INTIAL_ENEMIES = 5
MAX_ENEMIES = 100
SPAWN_CLEARANCE = 64 # Pixels, size of the largest enemies
SPAWN_ATTEMPTS = 20

class Enemy_Handler():
    def __init__(self, game):
        self.game = game
        self.enemy_spawner = None
        self.enemies = []
        self.pathfinding_handler = Enemy_Pathfinding_Handler(game)
        self.clatter_subscription = Clatter_Subscription() # Used for clatter mechanics
        self.nearby_enemies = []
        self.saved_data = {}
        self.should_sort_queue = False # Optimization state latch

    def Save_Enemy_Data(self):
        self.saved_data.clear() # Drop enemies that died since the last save
        for enemy in self.enemies:
            enemy.Save_Data()
            self.saved_data[enemy.ID] = enemy.saved_data

    def Load_Data(self, data):
        self.Set_Spawner_Type()
        for ID, item_data in data.items():
            if not item_data:
                continue
            try:
                type = item_data[keys.type]
                pos = item_data[keys.pos]
                if item_data['category'] == keys.enemy:
                    self.Enemy_Spawner(pos, type, item_data)
                    continue
            except Exception as e:
                print("DATA WRONG", item_data, e)

    def Clear_Enemies(self):
        self.enemies.clear()
        self.nearby_enemies.clear()
        self.saved_data.clear()
        self.pathfinding_handler.pathfinding_queue.clear()
        self.pathfinding_handler.patrol_queue.clear() # Added structural reset safety
        self.clatter_subscription.Clear_Acoustic_Listeners()
        self.should_sort_queue = False

    def Initialise(self):
        spawners = self.game.tilemap.extract([(keys.spawners, 1)])
        spawners_length = len(spawners)

        self.Set_Spawner_Type()
        
        # Guard clause: Abort initialization gracefully if map has no spawner pads
        if spawners_length == 0:
            print("Warning: No spawner tiles found in current map layout configuration.")
            return

        for i in range(INTIAL_ENEMIES):
            type = self.Get_Random_Enemy_Type()
            if type:
                self.Enemy_Spawner(self.Get_Spawn_Position(spawners), type)

    # An enemy that starts inside a wall gets pushed out of it, sometimes off the map
    def Get_Spawn_Position(self, spawners):
        for _ in range(SPAWN_ATTEMPTS):
            x, y = random.choice(spawners)[keys.pos]
            pos = (x + random.randint(-10, 10), y + random.randint(-10, 10))
            if self.Is_Clear_Of_Walls(pos):
                return pos
        return random.choice(spawners)[keys.pos]

    def Is_Clear_Of_Walls(self, pos):
        tilemap = self.game.tilemap
        tile_size = tilemap.tile_size
        for x in range(int(pos[0] // tile_size), int((pos[0] + SPAWN_CLEARANCE - 1) // tile_size) + 1):
            for y in range(int(pos[1] // tile_size), int((pos[1] + SPAWN_CLEARANCE - 1) // tile_size) + 1):
                tile = tilemap.Get_Tile((x, y))
                if not tile or tile.physics:
                    return False
        return True

    def Set_Spawner_Type(self):
        spawner_types = {
            keys.ancient_tomb : Ancient_Tomb_Spawn,
            keys.crystal_caverns : Crystal_Cavern_Spawn
        }
        spawner_type = spawner_types.get(self.game.dungeon_type)
        self.enemy_spawner = spawner_type(self.game)

    def Get_Random_Enemy_Type(self):
        return random.choices(list(self.enemy_spawner.enemy_types.keys()),
                              weights=list(self.enemy_spawner.enemy_types.values()))[0]

    def Enemy_Spawner(self, pos, type=None, data=None):
        if not type:
            type = self.Get_Random_Enemy_Type()
        
        if len(self.enemies) >= MAX_ENEMIES:
            return True
        
        base_type = type
        parts = type.split('_')
        if parts[-1].isdigit():
            base_type = '_'.join(parts[:-1])

        enemy_to_spawn = self.enemy_spawner.Get_Spawn_Function(base_type)
        if not enemy_to_spawn:
            print(f"Warning: Enemy type '{type}' not recognized.")
            return None

        enemy = enemy_to_spawn(self.game, pos)
        if enemy:
            if data:
                enemy.Load_Data(data)
            self.enemies.append(enemy)
            self.Add_To_Patrol_Queue(enemy)
        return enemy

    def Delete_Enemy(self, enemy):
        self.game.entities_render.Remove_Entity(enemy)
        if enemy in self.enemies:
            self.enemies.remove(enemy)

        self.clatter_subscription.Unsubscribe_From_Acoustics(enemy)
        
        # Completely untangle references from BOTH load-balanced processing streams
        if enemy in self.pathfinding_handler.pathfinding_queue:
            self.pathfinding_handler.pathfinding_queue.remove(enemy) 
        if enemy in self.pathfinding_handler.patrol_queue:
            self.pathfinding_handler.patrol_queue.remove(enemy)

    def Update(self, delta_time):
        self.Update_Pathfinding(delta_time)


        for enemy in self.enemies:
            if not enemy.target:
                self.Add_To_Patrol_Queue(enemy)
            enemy.Update(self.game.tilemap, delta_time)      

    # Sort at most once per frame tick instead of on every element insertion
    def Update_Pathfinding(self, delta_time):
        if self.should_sort_queue:
            self.pathfinding_handler.Sort_Pathfinding_Queue()
            self.should_sort_queue = False

        self.pathfinding_handler.Update(delta_time)

    def Get_Number_Of_Enemies(self):
        return len(self.enemies)

    def Find_Nearby_Enemies(self, entity, max_distance):
        if max_distance <= 10:
            return self.game.tilemap.Search_Nearby_Tiles(max_distance, entity.pos, keys.enemy, entity.ID)
        else:
            return self.Find_Nearby_Enemies_Long_Distance(entity, max_distance)

    def Find_Nearby_Enemies_Long_Distance(self, entity, max_distance):
        nearby_enemies = []
        max_distance_px = max_distance * self.game.tilemap.tile_size
        max_distance_squared = max_distance_px * max_distance_px
        for enemy in self.enemies:
            distance = (enemy.pos[0] - entity.pos[0]) ** 2 + (enemy.pos[1] - entity.pos[1]) ** 2
            if distance < max_distance_squared and enemy.ID != entity.ID:
                nearby_enemies.append(enemy)
        return nearby_enemies
    
    def Subscribe_To_Acoustics(self, entity):
        self.clatter_subscription.Subscribe_To_Acoustics(entity)
    
     # Add enemies to a pathfinding queue for performance and lock them in and set their destination
    def Add_To_Pathfinding_Queue(self, enemy, destination):
        self.pathfinding_handler.Add_To_Pathfinding_Queue(enemy, destination)
        # Flip our optimization latch to sort the entire queue cleanly at the start of the next frame
        self.should_sort_queue = True

    # Patrol queue that makes enemies pathfind to random enemies
    # Seperate low priority queue for patrol to prevent patrol
    # from clogging the active pathfinding
    def Add_To_Patrol_Queue(self, enemy):
        self.pathfinding_handler.Add_To_Patrol_Queue(enemy)