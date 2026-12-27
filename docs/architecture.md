# Localization Architecture

The [command line](../REFERENCE.md#command-line) launches one experiment.
The controller uses the same wheel readings for both estimators. Evaluation
compares their recorded poses against ground truth.

## Data flow

```mermaid
flowchart LR
    Command --> Truth
    Command --> Sensors
    Truth --> Sensors
    Generator[Seeded generator] --> Sensors
    Sensors --> Run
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
| `config.py` | Validate immutable experiment settings |
| `models.py` | Compute reference velocities, wheel transform and midpoint motion |
| `sensors.py` | Convert physical motion into a Sample using an injected generator |
| `algorithms/ekf.py` | Predict and correct pose with the Extended Kalman Filter (EKF) |
| `simulation.py` | Align observations and record the Run |
| `evaluation.py` | Calculate position and heading errors and ellipse axes |
| `export.py` | Persist numeric samples and experiment settings |
| `visualization.py` | Render trajectories and robot motion |
| `__main__.py` | Parse options and configure logging |

The simulation accepts keyword arguments `sensor` and `estimator`.
A sensor receives body velocity, end-of-step position, a beacon timing flag,
configuration and a seeded NumPy generator. A strategy receives the previous
pose, covariance, Sample and configuration. It returns a new pose and
covariance without modifying its inputs. Neither the reference command nor the
ground truth trajectory is passed to the strategy. Only the known starting
pose is shared. Missing observations are represented by Python `None`.

Import `simulate` directly from `robot_localization.simulation`.
Project conventions are defined in [AGENTS.md](../AGENTS.md).

## Sample sequence

```mermaid
sequenceDiagram
    participant C as Controller
    participant S as Sensor model
    participant E as Estimator
    participant R as Run arrays
    loop Each sampling interval
        C->>C: Integrate midpoint command
        C->>S: Command, end position, schedule, settings and generator
        S-->>C: Wheel rates, gyro and optional beacon
        C->>C: Advance wheel odometry
        C->>E: Previous pose, covariance, sample and settings
        E-->>C: Updated pose and covariance
        C->>R: Record aligned sample
    end
```

## Command lifecycle

```mermaid
stateDiagram-v2
    [*] --> Parsing
    Parsing --> Rejected: Invalid arguments
    Parsing --> Simulating: Parsed arguments
    Simulating --> Rejected: ValueError
    Rejected --> [*]
    Simulating --> Exporting: Run complete
    Exporting --> Reporting: JSON and CSV saved
    Reporting --> PlaybackOptions: PNG saved
    PlaybackOptions --> [*]: No playback
    PlaybackOptions --> SavingGIF: GIF requested
    PlaybackOptions --> Live: Live only
    SavingGIF --> Live: Live also requested
    SavingGIF --> [*]: GIF only
    Live --> [*]: Window closed
```

The parser reports invalid arguments and simulation `ValueError` exceptions
with exit status 2. File and rendering errors propagate. A failed render
can leave data files in place. See [troubleshooting](../REFERENCE.md#troubleshooting).
