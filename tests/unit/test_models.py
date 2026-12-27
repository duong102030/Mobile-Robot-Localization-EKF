"""Check analytical motion cases and derivatives."""

import numpy as np
import pytest

from robot_localization.models import Array, motion, wrap


@pytest.mark.parametrize(
    ("control", "expected"),
    [
        ([0, 0], [0, 0, 0]),
        ([2, 0], [2, 0, 0]),
        ([1, np.pi], [0, 1, -np.pi]),
        ([0, -1.5 * np.pi], [0, 0, np.pi / 2]),
    ],
)
def test_motion_from_origin(control: list[float], expected: list[float]) -> None:
    pose = np.zeros(3)

    result, _, _ = motion(pose, control, 1.0)

    np.testing.assert_allclose(result, expected, atol=1e-12)


@pytest.mark.parametrize("dt", [0.0, -1.0, np.inf, np.nan])
def test_motion_rejects_invalid_time(dt: float) -> None:
    with pytest.raises(ValueError, match="positive"):
        motion(np.zeros(3), np.zeros(2), dt)


def test_motion_jacobians_match_finite_differences() -> None:
    point = np.array([1.0, -2.0, 0.7, 0.62, -0.43])
    epsilon = 1e-6

    def step(values: Array) -> Array:
        return motion(values[:3], values[3:])[0]

    _, state, control = motion(point[:3], point[3:])
    numerical = np.column_stack(
        [
            (step(point + delta) - step(point - delta)) / (2 * epsilon)
            for delta in np.eye(5) * epsilon
        ]
    )

    np.testing.assert_allclose(np.column_stack([state, control]), numerical, atol=1e-8)


def test_wrap_rejects_nan() -> None:
    with pytest.raises(ValueError, match="finite"):
        wrap(np.nan)
