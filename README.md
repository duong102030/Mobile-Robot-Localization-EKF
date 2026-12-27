# Mobile Robot Localization with an Extended Kalman Filter

This Python simulation compares wheel odometry and an Extended Kalman Filter
(EKF) against ground truth on a 60 s figure eight. The EKF combines wheel
encoders, a gyroscope and position beacons.

## Installation and first run

Use Python 3.11 or later with pip. Open a terminal in the repository root
and run the block for your operating system.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m robot_localization
```

### macOS and Linux

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/python -m robot_localization
```

## Execution and configuration

Activate the environment once per terminal with `.\.venv\Scripts\Activate.ps1`
in PowerShell or `source .venv/bin/activate` in Bash. Run one command at a time.

```bash
python -m robot_localization --live
python -m robot_localization --gif
python -m robot_localization --seed 8 --slip 0.10 --out results/slip10
python -m robot_localization --no-beacon --out results/gyro
python -m robot_localization --no-gyro --out results/beacon
```

Live playback requires a graphical desktop. On Windows, the program
locates [Tcl/Tk scripts](REFERENCE.md#windows-live-playback) automatically
for the Tk backend. Close the window to finish playback. The second command saves
`results/robot.gif`. The last three commands write separate reports for
10% slip, gyro without beacons and beacons without gyro.
See [experiment comparisons](REFERENCE.md#compare-experiments) for expected results.

## Results

Open `results/comparison.png` to compare trajectories and position errors.
The same directory contains `run.csv` and `config.json`. The default run
uses seed 8 and 5% wheel slip standard deviation. The terminal reports
root mean square position error (RMSE).

```text
RMSE (m)  Odometry 0.17161  EKF 0.05885
```

## Documentation

- [Options, Python interface and tests](REFERENCE.md)
- [Architecture](docs/architecture.md) and [simulation](docs/simulation_design.md)
- [Algorithms](algorithm/algorithms.md), [EKF derivation](docs/ekf_design.md)
  and [worked example](docs/worked_example.md)
- [Validation results](docs/test_plan.md) and [assignment](Assignment_requirements/topic-08-ekf-robot-localization.md)
- [Engineering rules](AGENTS.md), [Markdown standards](rules/rules_for_markdown.md)
  and [report guidelines](báo_cáo/rules_for_docs.md)

## License

The repository has no license file.
