class Moving_Items_Rules():

    @staticmethod
    def Validate_Source_And_Target(source, target):
        if source is target or not source.item:
            return False
        
        if not target.Accept(source.items):
            return False
        
        if target.item and not source.Accept(target.item):
            return False

        return True