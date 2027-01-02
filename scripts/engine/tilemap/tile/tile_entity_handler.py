from scripts.engine.utility.cooldown_handler import Cooldown_Handler

class Tile_Entity_Handler:
    __slots__ = ['tile', 'entities', 'update_entity_cooldown_handler']

    def __init__(self, tile):
        self.tile = tile
        self.entities = {}
        self.update_entity_cooldown_handler = Cooldown_Handler(0.1)

    def Add_Entity(self, entity):
        if not entity:
            return
        self.entities[entity.ID] = entity
        entity.Set_Active(int(self.tile.active)) # Entities use it as opacity, so whole numbers only
        if self.tile.trap:
            self.tile.trap.Add_Entity(entity)

    def Remove_Entity(self, entity_ID):
        self.entities.pop(entity_ID, None)
        if self.tile.trap:
            self.tile.trap.Remove_Entity(entity_ID)

    def Set_Entity_Active(self, delta_time):
        if not self.update_entity_cooldown_handler.Update_Cooldown(delta_time):
            return
        
        for entity in self.entities.values():
            entity.Update_Active(int(self.tile.active))

    def Search_Entities(self, category, ID=0):
        return [e for e in self.entities.values() 
                if e.category == category and e.ID != ID]

    def Search_Type(self, type, ID=0):
        return [e for e in self.entities.values() 
                if e.type == type and e.ID != ID]