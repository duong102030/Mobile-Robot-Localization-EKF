# Localization Architecture

## Reading order

1. [Derive sensor readings from the robot path](simulation_design.md).
2. [Follow one filter step with numbers](worked_example.md).
3. [Derive the motion, gain and covariance equations](ekf_design.md).
4. [Check the simulation against the test plan](test_plan.md).

## Data flow

```mermaid
flowchart LR
    Command --> Truth
    Command --> Sensors
    Truth --> Sensors
    Generator --> Sensors
    Sensors --> Odometry
    Sensors --> Filter
    Truth --> Run
    Odometry --> Run
    Filter --> Run
    Run --> Evaluation
    Run --> Export
    Run --> Visualization
```

## Interfaces

Modules are under [src/robot_localization](../src/robot_localization/).

| Module | Responsibility |
| --- | --- |
| config | Validate immutable experiment settings |
| models | Compute reference velocities, wheel transform and midpoint motion |
| sensors | Convert physical motion into a Sample using an injected generator |
| algorithms/ekf | Predict and correct pose with the Extended Kalman Filter (EKF) |
| simulation | Align observations and record the Run |
| evaluation | Calculate position and heading errors and ellipse axes |
| export | Persist numeric samples and experiment settings |
| visualization | Render trajectories and robot motion |
| __main__ | Parse options and configure logging |

The simulation accepts keyword arguments `sensor` and `estimator`.
A sensor receives body velocity, end-of-step position, a beacon timing flag,
configuration and a seeded NumPy generator. A strategy receives the previous
pose, covariance, Sample and configuration. It returns a new pose and
covariance without modifying its inputs. Neither the reference command nor the
ground truth trajectory is passed to the strategy. Only the known starting
pose is shared. Missing observations are represented by Python `None`.

The root [localization.py](../localization.py) preserves the original
script-level functions and constants for repository users. Use the package
for new work. Project conventions are defined in [AGENTS.md](../AGENTS.md).
