from .move_items_rules import Moving_Items_Rules


class Move_Items():

    @staticmethod
    def Move(source, target):
        if not Moving_Items_Rules.Validate_Source_And_Target(source, target):
            return False

        source_item, target_item = source.item, target.item

        source.Clear()
        target.Clear()
        target.Add_Item(source_item)

        if target_item:
            source.Add_Item(target_item)

        return True