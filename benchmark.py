"""Paired experiments. Each sensor configuration uses the same random draws."""

import numpy as np

from robot_localization.simulation import simulate

SEEDS = range(30)


def compare(seed: int) -> list[float]:
    """Return paired RMSE values in meters for four sensor settings."""
    full = simulate(seed)
    gyro = simulate(seed, use_beacon=False)
    beacon = simulate(seed, use_gyro=False)
    return [
        full.rmse(full.odom),
        gyro.rmse(gyro.ekf),
        beacon.rmse(beacon.ekf),
        full.rmse(full.ekf),
    ]


if __name__ == "__main__":
    results = np.array([compare(seed) for seed in SEEDS])
    for label, values in zip(
        ["Odometry", "+ gyro", "+ beacon", "+ gyro + beacon"], results.T, strict=True
    ):
        print(f"{label:18} mean RMSE {values.mean():.5f} m")
    print(
        "Full EKF beats odometry:",
        np.sum(results[:, 3] < results[:, 0]),
        f"/ {len(SEEDS)}",
    )
