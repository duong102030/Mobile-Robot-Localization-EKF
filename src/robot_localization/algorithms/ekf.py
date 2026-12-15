"""Fuse wheel and yaw rates before correcting the predicted planar pose."""

import numpy as np
from numpy.typing import ArrayLike

from robot_localization.config import SimulationConfig
from robot_localization.models import Array, as_array, motion, wheel_transform, wrap
from robot_localization.sensors import Sample


def validate_covariance(data: ArrayLike, size: int) -> Array:
    """Reject asymmetric or indefinite covariance beyond roundoff tolerance."""
    matrix = as_array(data, (size, size))
    tolerance = 1e-12 * max(1.0, float(np.max(np.abs(matrix))))
    if (
        not np.allclose(matrix, matrix.T, rtol=0, atol=tolerance)
        or np.linalg.eigvalsh(matrix)[0] < -tolerance
    ):
        raise ValueError("Covariance must be symmetric and positive semidefinite.")
    return matrix


def correct(
    mean: Array, cov: Array, measurement: ArrayLike, jacobian: Array, noise: Array
) -> tuple[Array, Array]:
    """Condition a vector (n,) on linear measurements (m,) with independent noise.

    Require covariance (n,n), Jacobian (m,n) and noise covariance (m,m).
    Raise LinAlgError for a singular innovation covariance.
    """
    size = np.size(mean)
    count = np.size(measurement)
    if size == 0 or count == 0:
        raise ValueError("State and measurement must be nonempty.")
    mean = as_array(mean, (size,))
    cov = validate_covariance(cov, size)
    observation = as_array(measurement, (count,))
    jacobian = as_array(jacobian, (count, size))
    noise = validate_covariance(noise, count)

    cross = cov @ jacobian.T
    innovation_cov = jacobian @ cross + noise
    try:
        gain = np.linalg.solve(innovation_cov.T, cross.T).T
    except np.linalg.LinAlgError as exc:
        raise np.linalg.LinAlgError(
            "Singular innovation covariance. Check independent measurement noise."
        ) from exc
    updated = mean + gain @ (observation - jacobian @ mean)

    # Joseph form preserves uncertainty with finite precision.
    residual = np.eye(size) - gain @ jacobian
    posterior = residual @ cov @ residual.T + gain @ noise @ gain.T
    return updated, (posterior + posterior.T) / 2


def predict(
    pose: Array, covariance: Array, control: Array, control_cov: Array, dt_s: float
) -> tuple[Array, Array]:
    """Propagate pose (3,) and covariance (3,3) with uncertain rates (2,)."""
    state, transition, drive = motion(pose, control, dt_s)
    prior = validate_covariance(covariance, 3)
    rates = validate_covariance(control_cov, 2)
    predicted = transition @ prior @ transition.T + drive @ rates @ drive.T
    return state, (predicted + predicted.T) / 2


def _is_redundant(
    prior: Array, observation: Array, covariance: Array, std: float
) -> bool:
    """Recognize consistent exact readings of an already deterministic state."""
    if std != 0 or np.any(covariance):
        return False
    if not np.allclose(prior, observation, atol=1e-12, rtol=1e-12):
        raise ValueError("Exact measurement contradicts a deterministic prediction.")
    return True


def estimate(
    pose: Array, covariance: Array, sample: Sample, config: SimulationConfig
) -> tuple[Array, Array]:
    """Advance a pose and its covariance using only the selected sensors."""
    transform = wheel_transform(config.robot)
    speeds = config.robot.radius_m * sample.wheel_rates
    control = transform @ speeds

    # Approximate unavailable true wheel speeds with encoder readings.
    noise = config.noise
    wheel_cov = np.diag((noise.slip * speeds) ** 2)
    rates = transform @ wheel_cov @ transform.T
    if (
        sample.gyro is not None
        and config.estimator.use_gyro
        and not _is_redundant(
            control[1:], np.array([sample.gyro]), rates[1:, 1:], noise.gyro_radps
        )
    ):
        control, rates = correct(
            control,
            rates,
            [sample.gyro],
            np.array([[0.0, 1.0]]),
            np.array([[noise.gyro_radps**2]]),
        )

    predicted, uncertainty = predict(pose, covariance, control, rates, config.dt_s)
    if sample.beacon is None or not config.estimator.use_beacon:
        return predicted, uncertainty

    if _is_redundant(predicted[:2], sample.beacon, uncertainty[:2, :2], noise.beacon_m):
        return predicted, uncertainty

    updated, posterior = correct(
        predicted,
        uncertainty,
        sample.beacon,
        np.eye(2, 3),
        noise.beacon_m**2 * np.eye(2),
    )
    updated[2] = wrap(updated[2])
    return updated, posterior
