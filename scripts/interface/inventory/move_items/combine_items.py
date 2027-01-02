from scripts.interface.inventory.utility.stacking import Stacking
from scripts.engine.keys.keys import keys

# The items that each ingot can be used on
INGOT_TARGETS = {
    keys.Steel_ingot : keys.weapon,
    keys.Gold_ingot : keys.weapon,
    keys.Silver_ingot : keys.rune,
    keys.jade_ingot : keys.rune,
    keys.copper_ingot : keys.utility,
}

# What happens when an item is dropped on another item, apart from swapping places
# Gems and ingots are used on the item, and items of the same type are stacked
class Combine_Items():

    # Returns True if the source item was used on the target item
    @staticmethod
    def Combine(source, target):
        if source is target or not source.item or not target.item:
            return False

        if Combine_Items.Can_Add_Gem(source.item, target.item):
            return Combine_Items.Add_Gem(source, target.item)
        if Combine_Items.Can_Add_Ingot(source.item, target.item):
            return Combine_Items.Add_Ingot(source, target.item)
        return Combine_Items.Stack(source, target)

    # Check if a gem or ingot can be used on the item in the target slot
    @staticmethod
    def Can_Use_On(source, target):
        if source is target or not source.item or not target.item:
            return False
        return (Combine_Items.Can_Add_Gem(source.item, target.item)
                or Combine_Items.Can_Add_Ingot(source.item, target.item))

    @staticmethod
    def Can_Add_Gem(gem, weapon):
        if gem.type != keys.gem or weapon.sub_category != keys.weapon:
            return False
        return len(weapon.gem_handler.gems) < weapon.gem_handler.max_gems

    @staticmethod
    def Can_Add_Ingot(ingot, item):
        if ingot.type != keys.ingot:
            return False
        return INGOT_TARGETS.get(ingot.sub_type) in (item.sub_category, getattr(item, 'loot_type', None))

    @staticmethod
    def Add_Gem(source, weapon):
        if not weapon.Add_Gem(source.item):
            return False
        source.Clear() # The weapon has the gem now
        return True

    @staticmethod
    def Add_Ingot(source, item):
        if not source.item.Add_Ingot_To_Item(item):
            return False
        source.Check_Item_Durability() # Remove the ingot when the last one is used
        return True

    # What does not fit on the target stack stays in the source slot
    @staticmethod
    def Stack(source, target):
        amount = source.item.amount
        if Stacking.Merge([target], source.item, source.game.delta_time):
            source.Clear()
            return True
        return source.item.amount < amount
