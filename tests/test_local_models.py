import numpy as np

from adapters.local_models import RATE, WINDOW, ask_times, window


def test_first_ask_at_200ms_then_every_100ms():
    assert ask_times([{"start": 1.0, "end": 1.5}]) == [1.2, 1.3, 1.4, 1.5]


def test_pauses_shorter_than_200ms_are_never_asked():
    assert ask_times([{"start": 1.0, "end": 1.1}]) == []


def test_window_never_uses_future_audio():
    ramp = np.arange(20 * RATE, dtype=np.float32) / RATE  # each sample stores its own time
    assert window(ramp, 5.0).max() < 5.0
    assert window(ramp, 12.0).max() < 12.0


def test_short_audio_is_padded_in_front_and_long_audio_keeps_the_end():
    ones = np.ones(20 * RATE, dtype=np.float32)
    w = window(ones, 2.0)
    assert len(w) == WINDOW and w[0] == 0 and w[-1] == 1
    assert len(window(ones, 15.0)) == WINDOW
