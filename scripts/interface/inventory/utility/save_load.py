class Save_Load():

    # Returns the saved items by slot index, and which weapon slot is active
    @staticmethod
    def Save_Inventory_Data(inventory, weapon_inventory):
        saved_data = {}
        for inventory_slot in inventory:
            if not inventory_slot.item:
                continue
            inventory_slot.item.Save_Data()
            saved_data[inventory_slot.index] = inventory_slot.item.saved_data
            saved_data['active_inventory'] = weapon_inventory.active_inventory_slot.index

        return saved_data


    # Creates the saved items and puts them back in their slots
    @staticmethod
    def Load_Data(inventory, item_handler, data):
        for item_data in data.values():
            if not item_data:
                continue

            # Skip the active_inventory index
            if isinstance(item_data, int):
                continue
            if "inventory_index" not in item_data:
                continue
            
            # Find correct slot
            inventory_slot = next((slot for slot in inventory if slot.index == item_data["inventory_index"]), None)
            if not inventory_slot:
                continue
            item = item_handler.Load_Item_From_Data(item_data)
            if not item:
                continue

            item.Remove_Tile()
            if not inventory_slot.Add_Item(item):
                print("FAILED TO LOAD ITEM: ", item.type, inventory_slot)
