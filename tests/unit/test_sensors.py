"""Exercise noise and timing boundaries."""

import numpy as np
import pytest

from robot_localization.config import Noise, Robot, SimulationConfig
from robot_localization.sensors import measure


@pytest.mark.parametrize("invalid", [-0.01, np.inf, np.nan])
def test_reject_invalid_parameters(invalid: float) -> None:
    with pytest.raises(ValueError):
        Noise(slip=invalid)
    with pytest.raises(ValueError):
        Robot(radius_m=invalid)
    with pytest.raises(ValueError):
        Noise(gyro_radps=invalid)
    with pytest.raises(ValueError):
        Noise(beacon_m=invalid)


def test_reject_misaligned_beacon_period() -> None:
    with pytest.raises(ValueError, match="multiples"):
        SimulationConfig(beacon_period_s=0.075)


def test_zero_noise_recovers_wheel_rates() -> None:
    config = SimulationConfig(noise=Noise(0.0, 0.0, 0.0), robot=Robot(0.1, 0.4))

    sample = measure(
        np.array([1.0, 0.5]), np.ones(2), True, config, np.random.default_rng(8)
    )

    np.testing.assert_allclose(sample.wheel_rates, [9.0, 11.0])
    assert sample.gyro == pytest.approx(0.5)
    assert sample.beacon is not None
    np.testing.assert_allclose(sample.beacon, [1.0, 1.0])


def test_slip_is_fractional_standard_deviation() -> None:
    config = SimulationConfig()
    rng = np.random.default_rng(config.seed)

    rates = np.array(
        [
            measure(np.array([1.0, 0.0]), np.zeros(2), False, config, rng).wheel_rates
            for _ in range(4000)
        ]
    )
    slip = rates * config.robot.radius_m - 1

    np.testing.assert_allclose(slip.std(axis=0), 0.05, atol=0.003)
    assert np.max(abs(slip)) > 0.05
