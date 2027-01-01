from scripts.engine.keys.keys import keys

# The items that each ingot can be used on
INGOT_TARGETS = {
    keys.Steel_ingot : keys.weapon,
    keys.Gold_ingot : keys.weapon,
    keys.Silver_ingot : keys.rune,
    keys.jade_ingot : keys.rune,
    keys.copper_ingot : keys.utility,
}

# Gems and ingots are used on the item they are dropped on
class Combine_Items():

    # Returns True if the source item was used on the target item
    @staticmethod
    def Combine(source, target):
        if source is target or not source.item or not target.item:
            return False

        if source.item.type == keys.gem:
            return Combine_Items.Add_Gem(source, target.item)
        if source.item.type == keys.ingot:
            return Combine_Items.Add_Ingot(source, target.item)
        return False

    @staticmethod
    def Add_Gem(source, weapon):
        if weapon.sub_category != keys.weapon or not weapon.Add_Gem(source.item):
            return False
        source.Clear() # The weapon has the gem now
        return True

    @staticmethod
    def Add_Ingot(source, item):
        target_type = INGOT_TARGETS.get(source.item.sub_type)
        if target_type not in (item.sub_category, getattr(item, 'loot_type', None)):
            return False
        if not source.item.Add_Ingot_To_Item(item):
            return False
        source.Check_Item_Durability() # Remove the ingot when the last one is used
        return True
