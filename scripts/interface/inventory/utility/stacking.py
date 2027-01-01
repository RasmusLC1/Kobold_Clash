class Stacking():

    # Moves as much as possible of the item onto stacks of the same type
    # Returns True if nothing is left of the item
    @staticmethod
    def Merge(slots, item, delta_time):
        if item.max_amount <= 1:
            return False

        for inventory_slot in slots:
            stack = inventory_slot.item
            if not stack or stack.sub_type != item.sub_type:
                continue

            amount = int(min(item.amount, stack.max_amount - stack.amount))
            if amount <= 0:
                continue

            stack.Increase_Amount(amount)
            item.Set_Amount(item.amount - amount)
            item.Set_Description()

            if item.amount <= 0:
                stack.Update(delta_time)
                return True

        return False
