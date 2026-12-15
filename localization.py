"""Preserve the original localization imports for existing scripts."""

import numpy as np
from numpy.typing import ArrayLike

from robot_localization.algorithms.ekf import correct as _correct
from robot_localization.algorithms.ekf import estimate as _estimate
from robot_localization.config import DEFAULT, Noise, SimulationConfig
from robot_localization.models import Array, motion, reference, wheel_transform, wrap
from robot_localization.sensors import Sample
from robot_localization.simulation import Run, simulate

__all__ = [
    "Run",
    "motion",
    "reference",
    "simulate",
    "wrap",
    "correct",
    "estimate",
    "DT",
    "DURATION",
    "TRACK",
    "RADIUS",
    "GYRO_STD",
    "BEACON_STD",
    "BEACON_PERIOD",
    "WHEELS_TO_BODY",
    "H_GYRO",
    "H_POSITION",
]

DT = DEFAULT.dt_s
DURATION = int(DEFAULT.duration_s)
TRACK = DEFAULT.robot.track_m
RADIUS = DEFAULT.robot.radius_m
GYRO_STD = DEFAULT.noise.gyro_radps
BEACON_STD = DEFAULT.noise.beacon_m
BEACON_PERIOD = round(DEFAULT.beacon_period_s / DT)
WHEELS_TO_BODY = wheel_transform(DEFAULT.robot)
H_GYRO = np.array([[0.0, 1.0]])
H_POSITION = np.eye(2, 3)
WHEELS_TO_BODY.setflags(write=False)
H_GYRO.setflags(write=False)
H_POSITION.setflags(write=False)


# Preserve mathematical keyword names for existing callers.
def correct(
    mean: Array,
    cov: Array,
    z: ArrayLike,
    H: Array,  # noqa: N803
    R: Array,  # noqa: N803
) -> tuple[Array, Array]:
    """Apply a linear Joseph update with measurement matrix H and noise R."""
    return _correct(mean, cov, z, H, R)


def estimate(
    pose: Array,
    P: Array,  # noqa: N803
    wheel_rates: Array,
    gyro: float | None,
    beacon: Array | None,
    slip: float,
) -> tuple[Array, Array]:
    """Advance one default sample given pose and covariance P."""
    return _estimate(
        pose,
        P,
        Sample(wheel_rates, gyro, beacon),
        SimulationConfig(noise=Noise(slip=slip)),
    )
