# Test Plan

## Automated checks

Run the [verification commands](../README.md#verification) in the development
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

Run `python benchmark.py` for seeds 0 through 29. For each run, compute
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

## Rendering check

Generate the animation with `python -m robot_localization --gif`.
Inspect the image for distinct paths, the ellipse detail and error plot.
Check the animation for a complete loop and heading alignment.
Interactive playback requires a graphical display.
