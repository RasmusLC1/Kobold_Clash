from scripts.engine.utility.cooldown_handler import Cooldown_Handler


class Pause_Handler():
    def __init__(self, entity):
        self.entity = entity
        # Enemy stands still while this runs
        self.pause_cooldown = Cooldown_Handler()

    # Stand still for a while. Getting hurt, hearing something or spotting the player ends it early
    def Pause(self, seconds):
        self.pause_cooldown.Set_Cooldown(seconds)
        self.entity.movement.Reset_Velocity() # Stop now instead of sliding to a halt

    def Stop_Pause(self):
        self.pause_cooldown.Set_Cooldown(0)

    def Is_Paused(self):
        return self.pause_cooldown.value > 0

    def Update_Pause(self, delta_time):
        if not self.Is_Paused():
            return
        self.pause_cooldown.Tick(delta_time)
        self.entity.Set_Direction((0, 0))