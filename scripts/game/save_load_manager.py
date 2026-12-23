import pickle
import os
from scripts.engine.keys.keys import keys

class Save_Load_Manager():
    def __init__(self, game, file_extension, save_folder):
        self.game = game
        self.file_extension = file_extension
        self.save_folder = save_folder
        self.data_structures = []
        self.entities_to_load = []
        self.data_structure_names = []
        self.saved_data = {}


    def Load_Game_Data(self, data):
        # Iterate over the data and assign it correctly to the appropriate entity
        for index, name in enumerate(self.entities_to_load_names):
            entity = self.entities_to_load[index]
            entity_data = data[name]
            entity.Load_Data(entity_data)


    def Clear_Data_File(self, name):
        file_name = self.save_folder+"/"+name+self.file_extension
        if not self.Check_For_File(file_name):
            print("File not found\t", file_name)
            exit(0)
        try:
            os.remove(file_name)
            print(f"File deleted: {file_name}")
        except Exception as e:
            print(f"Error deleting file: {file_name}\n{e}")
            exit(0)


    def Check_For_File(self, file_name):
        return os.path.exists(file_name)


    def Save_Game_Data(self, name):
        file_path = (self.save_folder+"/"+name+self.file_extension)
        temp_path = file_path + ".tmp"
        # Write to a temporary file first, so a failed save never damages the old one
        try:
            os.makedirs(self.save_folder, exist_ok=True)
            with open(temp_path, "wb") as data_file:
                pickle.dump(self.saved_data, data_file)
                data_file.flush()
                os.fsync(data_file.fileno())
            os.replace(temp_path, file_path)
        except Exception as e:
            print("Error saving game, previous save kept", e)
            if os.path.exists(temp_path):
                os.remove(temp_path)
            return False
        return True

    # Initialise the data that needs to be saved
    def Save_Data(self):
        self.game.pathfinding.Save_Data()
        self.game.tilemap.Save_data()
        self.game.player.Save_Data()
        self.game.enemy_handler.Save_Enemy_Data()
        self.game.item_handler.Save_Item_Data()
        self.game.item_handler.rune_handler.Save_Rune_Data()
        self.game.trap_handler.Save_Trap_Data()
        self.game.decoration_handler.Save_Decoration_Data()
        self.game.inventory.Save_Inventory_Data()
        self.game.ray_caster.Save_Data()


    def Save_Data_Structure(self):
        self.Save_Data()

        self.data_structures = [self.game.pathfinding.Save_Data(),
                                self.game.tilemap.saved_data,
                                self.game.player.saved_data,
                                self.game.item_handler.saved_data,
                                self.game.item_handler.rune_handler.saved_data,
                                self.game.enemy_handler.saved_data,
                                self.game.trap_handler.saved_data,
                                self.game.inventory.saved_data,
                                self.game.decoration_handler.saved_data,
                                self.game.level_loader.saved_data,
                                self.game.ray_caster.saved_data,
                                ]
        
        self.data_structure_names = ['pathfinding',
                                    'tilemap',
                                    'player',
                                    'item_handler',
                                    'rune_handler',
                                    'enemy_handler',
                                    'trap_handler',
                                    'inventory',
                                    'decoration_handler',
                                    'level_loader',
                                    'ray_caster'
                                    ]
        
        for index, name in enumerate(self.data_structure_names):
            self.saved_data[name] = self.data_structures[index]
            


        self.Save_Game_Data('save_Data')


    def Load_Data_Structure(self, data):
        self.entities_to_load = [
                                self.game.tilemap,
                                self.game.pathfinding,
                                self.game.player,
                                self.game.item_handler,
                                self.game.item_handler.rune_handler,
                                self.game.enemy_handler,
                                self.game.trap_handler,
                                self.game.inventory,
                                self.game.decoration_handler,
                                self.game.ray_caster,
                                ]
        
        self.entities_to_load_names = [
                                    'tilemap',
                                    'pathfinding',
                                    'player',
                                    'item_handler',
                                    'rune_handler',
                                     'enemy_handler',
                                    'trap_handler',
                                     'inventory',
                                    'decoration_handler',
                                    'ray_caster',
                                    ]
        self.Load_Game_Data(data)
        