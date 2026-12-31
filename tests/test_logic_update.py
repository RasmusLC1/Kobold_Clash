# tests/test_logic_update.py
import pytest

from scripts.game.logic_update import Logic_Update

def test_no_freeze_by_default(mock_game):
    logic_update = Logic_Update(mock_game)

    assert logic_update.freeze_frame == 0
    assert logic_update.Update_Freeze_Frame(1 / 60) is True

# A freeze lasts equally long at every frame rate
@pytest.mark.parametrize("fps", [30, 60, 144])
def test_freeze_lasts_the_same_time_at_every_frame_rate(mock_game, fps):
    logic_update = Logic_Update(mock_game)
    logic_update.Set_Freeze_Frame(72) # Half a second

    frozen_frames = 0
    while not logic_update.Update_Freeze_Frame(1 / fps):
        frozen_frames += 1

    assert frozen_frames / fps == pytest.approx(0.5, abs=1.5 / fps) # Rounding can add a frame
