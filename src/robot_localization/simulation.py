"""Coordinate the reference trajectory, sensor sampling and estimators."""

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np

from robot_localization.algorithms.ekf import estimate
from robot_localization.config import (
    DEFAULT,
    EstimatorSettings,
    Noise,
    SimulationConfig,
)
from robot_localization.evaluation import position_error
from robot_localization.models import Array, motion, reference, wheel_transform
from robot_localization.sensors import Sample, measure

Sensor = Callable[[Array, Array, bool, SimulationConfig, np.random.Generator], Sample]
Estimator = Callable[[Array, Array, Sample, SimulationConfig], tuple[Array, Array]]


@dataclass
class Run:
    """Store aligned times (s), poses (n,3), covariance (n,3,3) and sensors (n,5).

    Sensor columns are left, right and gyro rates (rad/s), then x and y
    (m). Missing samples are NaN only in the recorded sensor log.
    """

    time: Array
    truth: Array
    odom: Array
    ekf: Array
    covariance: Array
    sensors: Array
    config: SimulationConfig = DEFAULT

    def error(self, trajectory: Array) -> Array:
        """Return Euclidean position errors in meters."""
        return position_error(trajectory, self.truth)

    def rmse(self, trajectory: Array) -> float:
        """Return root mean square position error in meters."""
        return float(np.sqrt(np.mean(self.error(trajectory) ** 2)))


def simulate(
    seed: int = DEFAULT.seed,
    slip: float = DEFAULT.noise.slip,
    use_gyro: bool = True,
    use_beacon: bool = True,
) -> Run:
    """Run the assignment scenario with the original command options."""
    return run_simulation(
        SimulationConfig(
            seed=seed,
            noise=Noise(slip=slip),
            estimator=EstimatorSettings(use_gyro, use_beacon),
        )
    )


def run_simulation(
    config: SimulationConfig = DEFAULT,
    *,
    sensor: Sensor = measure,
    estimator: Estimator = estimate,
) -> Run:
    """Advance both estimators from a known start using the same observations."""
    rng = np.random.default_rng(config.seed)
    steps = round(config.duration_s / config.dt_s)
    interval = round(config.beacon_period_s / config.dt_s)
    time = np.arange(steps + 1, dtype=np.float64) * config.dt_s
    truth, odom, ekf = np.zeros((3, len(time), 3))
    covariance = np.zeros((len(time), 3, 3))
    sensors = np.full((len(time), 5), np.nan)
    truth[0, 2] = odom[0, 2] = ekf[0, 2] = reference(0, config)[0]
    transform = wheel_transform(config.robot)

    for index in range(1, len(time)):
        # Commands represent the midpoint of the preceding interval.
        _, speed, omega = reference(time[index] - config.dt_s / 2, config)
        command = np.array([speed, omega])
        truth[index] = motion(truth[index - 1], command, config.dt_s)[0]
        sample = sensor(
            command, truth[index, :2].copy(), index % interval == 0, config, rng
        )
        sensors[index, :2] = sample.wheel_rates
        if sample.gyro is not None:
            sensors[index, 2] = sample.gyro
        if sample.beacon is not None:
            sensors[index, 3:] = sample.beacon

        # Neither estimator receives the commanded motion or true pose.
        control = transform @ (config.robot.radius_m * sample.wheel_rates)
        odom[index] = motion(odom[index - 1], control, config.dt_s)[0]
        ekf[index], covariance[index] = estimator(
            ekf[index - 1], covariance[index - 1], sample, config
        )

    return Run(time, truth, odom, ekf, covariance, sensors, config)
