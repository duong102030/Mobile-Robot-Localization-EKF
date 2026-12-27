"""Generate synchronous encoder and inertial samples plus sparse positions."""

from dataclasses import dataclass
from math import isfinite

import numpy as np

from robot_localization.config import SimulationConfig
from robot_localization.models import Array, as_array


@dataclass(frozen=True)
class Sample:
    """Group left/right rates (2, rad/s), yaw rate (rad/s) and position (2, m)."""

    wheel_rates: Array
    gyro: float | None
    beacon: Array | None

    def __post_init__(self) -> None:
        as_array(self.wheel_rates, (2,))
        if self.gyro is not None and not isfinite(self.gyro):
            raise ValueError("Gyroscope rate must be finite.")
        if self.beacon is not None:
            as_array(self.beacon, (2,))


def measure(
    control: Array,
    position_m: Array,
    has_beacon: bool,
    config: SimulationConfig,
    rng: np.random.Generator,
) -> Sample:
    """Sample independent Gaussian errors using an injected generator."""
    speed, omega = as_array(control, (2,))
    position_m = as_array(position_m, (2,))
    offset = omega * config.robot.track_m / 2
    wheels = np.array([speed - offset, speed + offset])

    # Slip scales each encoder separately, including during turns.
    noise = config.noise
    rates = wheels * (1 + rng.normal(0, noise.slip, 2)) / config.robot.radius_m
    gyro = omega + rng.normal(0, noise.gyro_radps)
    beacon = position_m + rng.normal(0, noise.beacon_m, 2) if has_beacon else None
    return Sample(rates, gyro, beacon)
