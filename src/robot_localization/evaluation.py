"""Evaluate planar trajectories and position uncertainty."""

import numpy as np

from robot_localization.algorithms.ekf import validate_covariance
from robot_localization.config import require_positive
from robot_localization.models import Array, as_array, wrap

SCALE_95 = float(np.sqrt(5.991))


def _difference(estimate: Array, truth: Array) -> Array:
    """Check alignment of two nonempty pose histories."""
    if truth.ndim != 2 or not len(truth):
        raise ValueError("Expected nonempty pose histories.")
    shape = (len(truth), 3)
    return as_array(estimate, shape) - as_array(truth, shape)


def position_error(estimate: Array, truth: Array) -> Array:
    """Return distances in meters between aligned (n,3) poses."""
    return np.linalg.norm(_difference(estimate, truth)[:, :2], axis=1)


def heading_error(estimate: Array, truth: Array) -> Array:
    """Return signed yaw errors in [-pi, pi) radians for two (n,3) histories."""
    return wrap(_difference(estimate, truth)[:, 2])


def ellipse_axes(covariance: Array, scale: float) -> tuple[float, float, float]:
    """Return major/minor radii (m) and orientation (rad) from (2,2) m²."""
    require_positive(scale, "Ellipse scale")
    values, vectors = np.linalg.eigh(validate_covariance(covariance, 2))
    # Clip only roundoff after the positive semidefinite check.
    minor, major = scale * np.sqrt(np.maximum(values, 0))
    return major, minor, np.arctan2(vectors[1, 1], vectors[0, 1])
