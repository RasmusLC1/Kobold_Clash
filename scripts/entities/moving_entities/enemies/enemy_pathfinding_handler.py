import random
from collections import deque
import math
from scripts.engine.utility.cooldown_handler import Cooldown_Handler

class Enemy_Pathfinding_Handler():
    def __init__(self, game):
        self.game = game
        # deques give O(1) performance for popping from the front of the queue
        self.pathfinding_queue = deque()
        self.pathfinding_queue_cooldown_handler = Cooldown_Handler(0.5) # Seconds between combat pathfinds

        self.patrol_queue = deque()
        self.patrol_queue_cooldown_handler = Cooldown_Handler(1.5) # Patrol requests can happen less frequently

    def Update(self, delta_time):
        self.Update_Pathfinding_Queue(delta_time)
        self.Update_Patrol_Queue(delta_time)

    def Add_To_Pathfinding_Queue(self, entity, destination):
        if entity in self.pathfinding_queue:  # this line must be first
            return

        if entity in self.patrol_queue:
            self.patrol_queue.remove(entity)

        entity.Set_Target(destination)
        entity.Set_On_Patrol(False) # It has somewhere to be, so no stopping on the way
        self.pathfinding_queue.append(entity)

    def Update_Pathfinding_Queue(self, delta_time):
        if not self.pathfinding_queue:
            return
        
        if self.pathfinding_queue_cooldown_handler.value > 0:
            self.pathfinding_queue_cooldown_handler.Tick(delta_time)
            return
        
        # Safe Object Validation: Drop dead or deleted enemies instantly
        enemy = self.pathfinding_queue.popleft()
        if enemy in self.game.enemy_handler.enemies and enemy.health > 0:
            enemy.Find_New_Path()
            self.pathfinding_queue_cooldown_handler.Reset_Cooldown()

    def Sort_Pathfinding_Queue(self):
        # Sort back into a list based on distance to simulate sound travel speed, then wrap in deque
        player_pos = self.game.player.pos
        sorted_list = sorted(
            self.pathfinding_queue,
            key=lambda entity: math.hypot(entity.pos[0] - player_pos[0], entity.pos[1] - player_pos[1])
        )
        self.pathfinding_queue = deque(sorted_list)

    def Add_To_Patrol_Queue(self, enemy):
        if enemy in self.patrol_queue or enemy in self.pathfinding_queue:
            return
        
        enemy_target = self.Get_Random_Enemy()
        if not enemy_target:
            return
        
        destination = enemy_target.pos

            
        self.patrol_queue.append(enemy)
        enemy.Set_Target(destination)
        enemy.Set_On_Patrol(True)

    def Update_Patrol_Queue(self, delta_time):
        if not self.patrol_queue:
            return
        
        if self.patrol_queue_cooldown_handler.value > 0:
            self.patrol_queue_cooldown_handler.Tick(delta_time)
            return
        
        enemy = self.patrol_queue.popleft()
        if enemy in self.game.enemy_handler.enemies and enemy.health > 0:
            enemy.Find_New_Path()
            self.patrol_queue_cooldown_handler.Reset_Cooldown()


    def Find_Enemy(self, ID):
        for enemy in self.game.enemy_handler.enemies:
            if enemy.ID == ID:
                return enemy
        return None
    
    def Get_Random_Enemy(self):
        if not self.game.enemy_handler.enemies:
            return None
        return random.choice(self.game.enemy_handler.enemies)