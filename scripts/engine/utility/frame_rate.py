# Base framerate
FRAME_RATE = 144

# The amount of frames that passed at FRAME_RATE, so the game runs equally fast at any frame rate
def Frames(delta_time):
    return delta_time * FRAME_RATE
