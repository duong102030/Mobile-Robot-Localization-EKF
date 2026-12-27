# Test Plan and Validation Results

## Automated checks

Run the [verification commands](../REFERENCE.md#testing-and-validation) in the development
environment. The algorithm package has a 90% minimum line coverage target.

| Area | Acceptance criterion |
| --- | --- |
| Motion | Analytical stationary, straight and turning poses, wrapped yaw, positive time step |
| Linearization | Both midpoint Jacobians agree with central differences to 1e-8 absolute tolerance |
| Sensors | Exact wheel rates without noise, reproducible Gaussian slip and validated settings |
| Filter | Analytical scalar correction, zero innovation, prediction, missing and exact readings |
| Covariance | Finite and symmetric, minimum eigenvalue at least −1e-12 |
| Evaluation | Known 5 m offset, wrapped angular difference and ellipse axes |
| Integration | Time-aligned 60 s figure eight, 60 beacons, deterministic replay and CSV dimensions |

## Paired experiment

Run `python -m robot_localization --seed N` for each integer N from 0 through
29. For each seed, use the default settings, `--no-beacon` and `--no-gyro`
in separate runs. Use distinct `--out` directories to retain each run.
Record odometry once per seed. Each run reports
the root mean square error (RMSE) over all recorded position distances,
including the initial zero. Average the 30 per-run values. Sensor draws
are paired across configurations within each seed.

| Inputs | Mean RMSE (m) |
| --- | ---: |
| Encoders | 0.39964 |
| Encoders and gyro | 0.15193 |
| Encoders and beacon | 0.08095 |
| Encoders, gyro and beacon | 0.05774 |

These measurements use the [default simulation](simulation_design.md).
They do not establish performance under different slip distributions or
on a physical robot.

### Reproduction

Run this Python example in the installed environment. The output order
matches the table. Each sensor comparison checks the pairing before
averaging the per-run scores.

```python
import numpy as np

from robot_localization.simulation import simulate

scores = []
for seed in range(30):
    full = simulate(seed)
    gyro = simulate(seed, use_beacon=False)
    beacon = simulate(seed, use_gyro=False)
    for variant in (gyro, beacon):
        np.testing.assert_allclose(variant.sensors, full.sensors)
    scores.append([
        full.rmse(full.odom), gyro.rmse(gyro.ekf),
        beacon.rmse(beacon.ekf), full.rmse(full.ekf),
    ])

print(np.round(np.mean(scores, axis=0), 5))
```

## Rendering check

Generate the animation with `python -m robot_localization --gif`.
The plots use Vietnamese labels. In `comparison.png`, verify that the
solid black ground truth (`Thực`), dashed orange odometry and green
dash-dot EKF paths remain distinguishable. The default trajectory panel
shows 95% ellipses every 3 s. The detail panel compares 2σ and 95%
at 45 s in centimeters relative to the EKF. The lower panel shows
position error in meters.
The live view and animation use the same frame callback. Confirm that the
position error (cm) and absolute wrapped heading error (degrees) advance
with the robot. Both charts must reset when playback repeats.

The default animation targets 4× speed at 10 frames/s. It includes the
initial and final poses (151 frames for 60 s). For other durations, the
number of intervals is rounded and each frame uses the nearest recorded
sample. Automated tests check the endpoint, unit conversions, the ±180°
boundary, and export of a short animation.
Interactive playback requires a graphical display. On Windows, run
`python -m robot_localization --live` with the Tk backend and no manual
library overrides. Verify that the time advances and closing the window
returns control to the terminal. Automated tests cover library discovery,
existing overrides, missing scripts and GIF export without a GUI window.
