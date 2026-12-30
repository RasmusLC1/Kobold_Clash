
import math
import random
import pygame

# Pixels an entity can be off a tile's row or column and still be lined up with it
ALIGN_TOLERANCE = 4

# Seconds an enemy looks around at the end of its path before patrolling again
PATROL_PAUSE = (2, 4)

# Chance to stop and look around at each tile along a patrol
PATROL_STOP_CHANCE = 0.05

# Responsible for navigating dungeon
class Path_Finding():
    def __init__(self, game, entity, path_finding_strategy) -> None:
        self.game = game
        self.entity = entity
        self.path_finding_strategy = path_finding_strategy # Maptype that is used for navigation

        self.path = [] # Path to destination

        # self.pos in self.game.tilemap.tile_size/self.game.tilemap.tile_size tileformat
        self.src_x = 0
        self.src_y = 0

        # destination in self.game.tilemap.tile_size/self.game.tilemap.tile_size tileformat
        self.des_x = 0
        self.des_y = 0

        self.pos_holder_timer = 0

        self.player_found = False

        self.direct_pathing_cooldown = 0


    def Save_Data(self):
        self.entity.saved_data['path'] = self.path
        self.entity.saved_data['src_x'] = self.src_x
        self.entity.saved_data['src_y'] = self.src_y
        self.entity.saved_data['des_x'] = self.des_x
        self.entity.saved_data['des_y'] = self.des_y
        self.entity.saved_data['player_found'] = self.player_found


    def Load_Data(self, data):
        self.path = data['path']
        self.src_x = data['src_x']
        self.src_y = data['src_y']
        self.des_x = data['des_x']
        self.des_y = data['des_y']
        self.player_found = data['player_found']

    def Path_Finding(self, delta_time):
        # Pathfind towards the target
        if self.entity.Movement_Strategy(delta_time):
            return
        else:
            # If enemy looses sight of player he will try to go to the last known location
            if self.player_found:
                self.player_found = False
                self.entity.Set_Target(self.game.player.pos)

        self.Navigate_Path()

    # Path to a random part of the dungeon
    # Path towards the position of a random enemy
    # since they all need to be able to reach each other
    # Makes the pathing easier
    def Find_Patrol_Path(self):
        try:
            self.game.enemy_handler.Add_To_Patrol_Queue(self.entity)
        except Exception as e:
            print(f'ERROR FINDING PATROL PATH{e}', self.entity.pos)


    def Navigate_Path(self):
        # Pathfinding
        if len(self.path) < 2:
            if not self.entity.Is_Paused():
                self.Find_Patrol_Path()
            return False
        
        # Calculate the updated position
        self.Calculate_Position()
        # Assign the target to be the next position
        target = self.path[1]

        # Move the entity away from walls
        if self.Path_Segment_Complete(target):
            return
        self.Calculate_Path_Segment(target)

        return True


    def Calculate_Path_Segment(self, target):
        target_pos = (target[0] * self.game.tilemap.tile_size, target[1] * self.game.tilemap.tile_size)
        self.Align_With_Tile(target_pos)
        direction = pygame.math.Vector2(target_pos[0] - self.entity.pos[0], target_pos[1] - self.entity.pos[1])
        self.entity.Set_Direction(direction) 

    # An entity as wide as a corridor gets stuck on its corners if it is a pixel off
    def Align_With_Tile(self, target_pos):
        for axis in (0, 1):
            if abs(target_pos[axis] - self.entity.pos[axis]) <= ALIGN_TOLERANCE:
                self.entity.pos[axis] = target_pos[axis]

    # Check if enemy has reached target, pop the first element and set direction to 0
    def Path_Segment_Complete(self, target):

        # Use a threshold for reaching the target to avoid precision issues
        reach_threshold = self.game.tilemap.tile_size
        if math.hypot(self.entity.pos[0] - target[0] * self.game.tilemap.tile_size, self.entity.pos[1] - target[1] * self.game.tilemap.tile_size) > reach_threshold:
            return False
        direction = pygame.math.Vector2(0, 0)
        self.entity.Set_Direction(direction) 
        self.path.pop(0)
        if self.Should_Pause():
            self.entity.Pause(random.uniform(*PATROL_PAUSE))
        return True

    def Should_Pause(self):
        if len(self.path) < 2: # That was the last tile
            return True
        return self.entity.on_patrol and random.random() < PATROL_STOP_CHANCE

    def Find_Shortest_Path(self) -> bool:
        if not self.entity.target:
            return False

        self.path.clear()
        self.Calculate_Position()
        self.Calculate_Destination_Position(self.entity.target)

        self.path = self.game.pathfinding.Find_Entity_Path(
            (self.src_x, self.src_y),
            (self.des_x, self.des_y),
            which_map=self.path_finding_strategy,
            allow_narrow=max(self.entity.size) <= self.game.tilemap.tile_size,
        )
        return bool(self.path)

    
    def Calculate_Position(self):
        tile_size = self.game.tilemap.tile_size
        self.src_x = int(self.entity.pos[0] // tile_size)
        self.src_y = int(self.entity.pos[1] // tile_size)
        
    def Calculate_Destination_Position(self, destination):
        tile_size = self.game.tilemap.tile_size
        self.des_x = int(destination[0] // tile_size)
        self.des_y = int(destination[1] // tile_size)
