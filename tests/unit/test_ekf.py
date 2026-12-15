"""Verify covariance propagation and linear corrections."""

import numpy as np
import pytest

from robot_localization.algorithms.ekf import (
    correct,
    estimate,
    predict,
    validate_covariance,
)
from robot_localization.config import Noise, SimulationConfig
from robot_localization.evaluation import SCALE_95, ellipse_axes, heading_error
from robot_localization.sensors import Sample


def test_predict_propagates_control_noise_when_stationary() -> None:
    pose = np.array([1.0, 2.0, 0.0])

    state, covariance = predict(pose, np.eye(3), np.zeros(2), np.diag([4.0, 9.0]), 0.5)

    np.testing.assert_allclose(state, pose)
    np.testing.assert_allclose(covariance, np.diag([2.0, 1.0, 3.25]))


@pytest.mark.parametrize(("reading", "expected"), [(5.0, 4.0), (1.0, 1.0)])
def test_correct_scalar_measurement(reading: float, expected: float) -> None:
    prior = np.array([1.0])

    mean, covariance = correct(
        prior, np.array([[3.0]]), [reading], np.eye(1), np.eye(1)
    )

    np.testing.assert_allclose(mean, [expected])
    np.testing.assert_allclose(covariance, [[0.75]])


@pytest.mark.parametrize(
    "invalid",
    [
        np.diag([-1.0, 1.0]),
        np.array([[1.0, 0.0], [1.0, 1.0]]),
        np.eye(3),
        np.full((2, 2), np.nan),
    ],
)
def test_reject_invalid_covariance(invalid: np.ndarray) -> None:
    with pytest.raises(ValueError):
        validate_covariance(invalid, 2)


def test_singular_innovation_is_reported() -> None:
    zero = np.zeros((1, 1))

    with pytest.raises(np.linalg.LinAlgError):
        correct(np.zeros(1), zero, [0.0], np.eye(1), zero)


def test_correct_rejects_empty_measurement() -> None:
    with pytest.raises(ValueError, match="nonempty"):
        correct(np.zeros(1), np.eye(1), [], np.empty((0, 1)), np.eye(0))


def test_heading_error_crosses_wrap_boundary() -> None:
    truth = np.array([[0.0, 0.0, np.pi - 0.1]])
    estimate = np.array([[0.0, 0.0, -np.pi + 0.1]])

    error = heading_error(estimate, truth)

    np.testing.assert_allclose(error, [0.2])


def test_ellipse_axes_follow_largest_variance() -> None:
    matrix = np.diag([1.0, 4.0])

    major, minor, yaw = ellipse_axes(matrix, SCALE_95)

    assert major == pytest.approx(4.8953, abs=1e-4)
    assert minor == pytest.approx(2.44765, abs=1e-4)
    assert abs(yaw) == pytest.approx(np.pi / 2)


def test_contradictory_exact_gyro_is_rejected() -> None:
    sample = Sample(np.zeros(2), 1.0, None)
    config = SimulationConfig(noise=Noise(0.0, 0.0, 0.0))

    with pytest.raises(ValueError, match="contradicts"):
        estimate(np.zeros(3), np.zeros((3, 3)), sample, config)
