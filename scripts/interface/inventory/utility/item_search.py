from scripts.engine.keys.keys import keys

# Finds and uses items in a list of inventory slots
class Item_Search():

    @staticmethod
    def Find_Type(slots, type):
        return [slot.item for slot in slots if slot.item and slot.item.type == type]

    @staticmethod
    def Find_Sub_Type(slots, sub_type):
        return [slot.item for slot in slots if slot.item and slot.item.sub_type == sub_type]

    @staticmethod
    def Find_Loot(slots):
        return [slot.item for slot in slots if slot.item and slot.item.sub_category == keys.loot]

    @staticmethod
    def Total_Amount(items):
        return sum(item.amount for item in items)

    # Uses the first item that can revive the player
    @staticmethod
    def Revive(slots):
        for slot in slots:
            if slot.item and hasattr(slot.item, "Revive") and slot.item.Revive():
                return True
        return False

    @staticmethod
    def Pay_Gold(slots, amount):
        gold = Item_Search.Find_Sub_Type(slots, keys.gold)
        if amount > Item_Search.Total_Amount(gold):
            return False

        for stack in gold:
            payment = min(amount, stack.amount)
            stack.Decrease_Amount(payment)
            amount -= payment
            if amount <= 0:
                break
        return True
