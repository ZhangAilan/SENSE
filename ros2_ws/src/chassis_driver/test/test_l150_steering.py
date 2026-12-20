"""Check the L150 steering field without opening a serial device."""

import math
import pytest

from chassis_driver.protocol import encode_command_frame, l150_steering


@pytest.mark.parametrize("curvature", [-2.6, -1.8, -.2, .2, 1.8, 2.6])
def test_steering_round_trip(curvature):
    for speed in (.08, .13):
        z = l150_steering(speed, speed * curvature)
        assert z * curvature < 0.
        frame = encode_command_frame(speed, 0., z)
        delta = -int.from_bytes(frame[7:9], "big", signed=True) / 1000.
        radius = .144 / math.tan(delta) - .081
        assert 1. / radius == pytest.approx(curvature, abs=.006)


def test_straight_stop_and_unachievable_commands():
    assert l150_steering(.13, 0.) == l150_steering(0., 0.) == 0.
    for v, w in [(0., .08), (-.1, 0.), (.1, .27), (.1, -.27), (.16, 0.),
                 (math.nan, 0.), (.1, math.inf)]:
        assert l150_steering(v, w) is None
