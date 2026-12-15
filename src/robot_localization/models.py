"""Model differential drive in world x, y and counterclockwise yaw."""

from math import isfinite
from typing import overload

import numpy as np
from numpy.typing import ArrayLike, NDArray

from robot_localization.config import DEFAULT, Robot, SimulationConfig, require_positive

Array = NDArray[np.float64]


def as_array(data: ArrayLike, shape: tuple[int, ...]) -> Array:
    """Require finite float64 data with the specified dimensions."""
    values = np.asarray(data, dtype=np.float64)
    if values.shape != shape or not np.isfinite(values).all():
        raise ValueError(f"Expected finite data of shape {shape}, got {values.shape}.")
    return values


@overload
def wrap(angle: float) -> float: ...


@overload
def wrap(angle: Array) -> Array: ...


def wrap(angle: float | Array) -> float | Array:
    """Normalize yaw in radians to [-pi, pi)."""
    if not np.all(np.isfinite(angle)):
        raise ValueError("Angle must be finite.")
    return (angle + np.pi) % (2 * np.pi) - np.pi


def reference(
    t: float, config: SimulationConfig = DEFAULT
) -> tuple[float, float, float]:
    """Return tangent yaw (rad), speed (m/s) and yaw rate (rad/s) at t seconds."""
    if not isfinite(t):
        raise ValueError("Time must be finite.")
    rate = 2 * np.pi / config.duration_s
    phase = rate * t
    # Differentiate the two harmonics with respect to phase.
    dx = config.amplitude_x_m * np.cos(phase)
    dy = 2 * config.amplitude_y_m * np.cos(2 * phase)
    ddx = -config.amplitude_x_m * np.sin(phase)
    ddy = -4 * config.amplitude_y_m * np.sin(2 * phase)
    speed = np.hypot(dx, dy)
    return np.arctan2(dy, dx), rate * speed, rate * (dx * ddy - dy * ddx) / speed**2


def wheel_transform(robot: Robot) -> Array:
    """Map left/right linear speeds (m/s) to forward and yaw rates."""
    return np.array([[0.5, 0.5], [-1 / robot.track_m, 1 / robot.track_m]])


def motion(
    pose: ArrayLike, control: ArrayLike, dt_s: float = DEFAULT.dt_s
) -> tuple[Array, Array, Array]:
    """Advance [x m, y m, yaw rad] with [m/s, rad/s] over dt_s seconds.

    Return the pose (3,), state Jacobian (3,3) and input Jacobian (3,2).
    """
    require_positive(dt_s, "Sample period")
    state = as_array(pose, (3,))
    speed, omega = as_array(control, (2,))

    # Evaluate translation halfway through the heading increment.
    angle = state[2] + omega * dt_s / 2
    cosine, sine = np.cos(angle), np.sin(angle)
    dx, dy = speed * dt_s * cosine, speed * dt_s * sine
    result = state + np.array([dx, dy, omega * dt_s])
    result[2] = wrap(result[2])
    state_jacobian = np.array([[1.0, 0.0, -dy], [0.0, 1.0, dx], [0.0, 0.0, 1.0]])
    input_jacobian = dt_s * np.array([[cosine, -dy / 2], [sine, dx / 2], [0.0, 1.0]])
    return result, state_jacobian, input_jacobian
