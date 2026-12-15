"""Planar differential-drive AGV. SI units, angles in radians."""
from dataclasses import dataclass

import numpy as np

DT = 0.05
DURATION = 60
TRACK = 0.48
RADIUS = 0.09
GYRO_STD = 0.025
BEACON_STD = 0.15
BEACON_PERIOD = 20  # samples
WHEELS_TO_BODY = np.array([[0.5, 0.5], [-1 / TRACK, 1 / TRACK]])
H_GYRO = np.array([[0., 1.]])
H_POSITION = np.eye(2, 3)


def wrap(angle):
    return (angle + np.pi) % (2 * np.pi) - np.pi


def reference(t):
    """x = 5 sin(s), y = 2 sin(2s). Return heading and body speeds."""
    rate = 2 * np.pi / DURATION
    s = rate * t
    dx, dy = 5 * np.cos(s), 4 * np.cos(2 * s)
    ddx, ddy = -5 * np.sin(s), -8 * np.sin(2 * s)
    speed = np.hypot(dx, dy)
    return np.arctan2(dy, dx), rate * speed, rate * (dx * ddy - dy * ddx) / speed**2


def motion(pose, control):
    """Midpoint integration and Jacobians w.r.t. pose and control."""
    v, omega = control
    a = pose[2] + omega * DT / 2
    c, s = np.cos(a), np.sin(a)
    dx, dy = v * DT * c, v * DT * s
    result = pose + np.array([dx, dy, omega * DT])
    result[2] = wrap(result[2])
    F = np.array([[1., 0., -dy], [0., 1., dx], [0., 0., 1.]])
    G = DT * np.array([[c, -dy / 2], [s, dx / 2], [0., 1.]])
    return result, F, G


def correct(mean, cov, z, H, R):
    """Linear measurement update with Joseph covariance form."""
    S = H @ cov @ H.T + R
    K = np.linalg.solve(S, H @ cov.T).T
    A = np.eye(len(mean)) - K @ H
    return mean + K @ (z - H @ mean), A @ cov @ A.T + K @ R @ K.T


def estimate(pose, P, wheel_rates, gyro, beacon, slip):
    speeds = RADIUS * wheel_rates
    u = WHEELS_TO_BODY @ speeds
    M = WHEELS_TO_BODY @ np.diag((slip * speeds)**2) @ WHEELS_TO_BODY.T
    if gyro is not None:
        u, M = correct(u, M, [gyro], H_GYRO, np.array([[GYRO_STD**2]]))
    pose, F, G = motion(pose, u)
    P = F @ P @ F.T + G @ M @ G.T
    if beacon is not None:
        pose, P = correct(pose, P, beacon, H_POSITION, BEACON_STD**2 * np.eye(2))
        pose[2] = wrap(pose[2])
    return pose, P


@dataclass
class Run:
    time: np.ndarray
    truth: np.ndarray
    odom: np.ndarray
    ekf: np.ndarray
    covariance: np.ndarray
    sensors: np.ndarray  # left, right, gyro, beacon x, beacon y

    def error(self, trajectory):
        return np.linalg.norm(trajectory[:, :2] - self.truth[:, :2], axis=1)

    def rmse(self, trajectory):
        return np.sqrt(np.mean(self.error(trajectory)**2))


def simulate(seed=8, slip=0.05, use_gyro=True, use_beacon=True):
    rng = np.random.default_rng(seed)
    t = np.arange(round(DURATION / DT) + 1) * DT
    truth, odom, ekf = np.zeros((3, len(t), 3))
    P = np.zeros((len(t), 3, 3))
    sensors = np.full((len(t), 5), np.nan)
    truth[0, 2] = odom[0, 2] = ekf[0, 2] = reference(0)[0]
    for k in range(1, len(t)):
        _, v, w = reference(t[k] - DT / 2)
        truth[k] = motion(truth[k-1], [v, w])[0]
        wheels = np.array([v - w * TRACK / 2, v + w * TRACK / 2])
        rates = wheels * (1 + rng.normal(0, slip, 2)) / RADIUS
        gyro = w + rng.normal(0, GYRO_STD)
        sensors[k, :3] = *rates, gyro
        beacon = None
        if k % BEACON_PERIOD == 0:
            beacon = truth[k, :2] + rng.normal(0, BEACON_STD, 2)
            sensors[k, 3:] = beacon
        odom[k] = motion(odom[k-1], WHEELS_TO_BODY @ (rates * RADIUS))[0]
        ekf[k], P[k] = estimate(ekf[k-1], P[k-1], rates,
                                gyro if use_gyro else None,
                                beacon if use_beacon else None, slip)
    return Run(t, truth, odom, ekf, P, sensors)
