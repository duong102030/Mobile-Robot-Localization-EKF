# Mobile Robot Localization with an Extended Kalman Filter

This Python project compares wheel odometry and an Extended Kalman Filter
(EKF) against a simulated differential-drive robot on a 60 s figure eight.
The EKF fuses wheel encoders with the gyroscope of an inertial measurement
unit (IMU) and simulated absolute position measurements.
The scope is planar kinematics. Motor dynamics, contact physics and
accelerometer integration are outside the model.

## Installation

Use Python 3.11 or later and pip. Run these commands from the repository root
in a POSIX shell. The development extra includes testing and analysis tools.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

## Execution and configuration

```bash
python -m robot_localization --live
python -m robot_localization --gif
python -m robot_localization --seed 8 --slip 0.10 --out results/slip10
python -m robot_localization --no-beacon --out results/gyro
python -m robot_localization --no-gyro --out results/beacon
```

Use `--live` with an interactive Matplotlib backend and a display.
The live view and GIF show ground truth as a thick near-black line,
odometry as orange dashes and EKF as a green dash-dot line. The two
charts track position error (cm) and absolute wrapped heading error
(degrees) against ground truth. Dots mark the current sample.

The original `python main.py` command still defaults to `outputs/`.
The package entry point defaults to `results/`. Use a separate directory
per experiment because existing files with matching names are replaced.

| File | Content |
| --- | --- |
| `config.json` | Seed, timing, geometry, noise and enabled corrections |
| `run.csv` | Synchronized states, sensor samples and EKF covariance |
| `comparison.png` | Trajectories, position ellipses and error history |
| `robot.gif` | Optional top-down animation at 4× default speed |

The default seed is 8. Slip is a fractional standard deviation of 0.05.
The default root mean square position error (RMSE) in meters is shown below.

```text
RMSE (m)  Odometry 0.17161  EKF 0.05885
```

## Architecture

The simulation coordinates the motion model, sensors and estimator.
Evaluation, export and visualization consume the recorded run.
Use the Python interface to change timing, geometry or noise.

```python
from robot_localization.config import Noise, SimulationConfig
from robot_localization.simulation import run_simulation

config = SimulationConfig(dt_s=0.025, noise=Noise(slip=0.03))
run = run_simulation(config)
print(run.rmse(run.ekf))
```

## Verification

```bash
python -m ruff check .
python -m ruff format --check .
python -m mypy .
python -m pytest -q --cov=robot_localization.algorithms --cov-report=term-missing --cov-fail-under=90
```

## Documentation

- [Assignment specification](Assignment_requirements/topic-08-ekf-robot-localization.md)
- [Architecture and interfaces](docs/architecture.md)
- [Simulation and sensor assumptions](docs/simulation_design.md)
- [EKF equations and uncertainty](docs/ekf_design.md)
- [Test plan](docs/test_plan.md)
- [Engineering rules](AGENTS.md)

## License

No license file is present in this repository.
