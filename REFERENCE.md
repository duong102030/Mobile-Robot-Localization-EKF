# Simulation Reference

Complete the [first run](README.md#installation-and-first-run) before using
these examples. In commands below, replace `python` with
`.\.venv\Scripts\python.exe` on Windows or `.venv/bin/python` on macOS and
Linux unless the virtual environment is active.

## Command line

```bash
python -m robot_localization --help
python -m robot_localization --live
python -m robot_localization --gif
```

| Option | Default | Effect |
| --- | --- | --- |
| `--seed` | `8` | Nonnegative integer for the NumPy generator |
| `--slip` | `0.05` | Finite, nonnegative fractional standard deviation per wheel and step |
| `--out` | `results` | Create the directory and replace matching output files |
| `--gif` | Off | Write `robot.gif` at 10 frames/s, targeting 4× speed |
| `--live` | Off | Display repeating playback with an interactive Matplotlib backend |
| `--no-gyro` | Off | Skip gyroscope fusion before prediction |
| `--no-beacon` | Off | Skip position correction after prediction |

The [package entry point](src/robot_localization/__main__.py) always exports
data and a static report. If both playback options are set, it saves the
animation first. The [legacy script](main.py) accepts the same options and
defaults to `outputs/`. Reusing a directory can leave an old GIF in place.

## Compare experiments

Run the [README examples](README.md#execution-and-configuration) or use
the following sequence to compare all five configurations without a display.
The first run saves the default settings in a separate directory. The last
run disables both corrections to check the encoder-only baseline.

```bash
python -m robot_localization --out results/default
python -m robot_localization --seed 8 --slip 0.10 --out results/slip10
python -m robot_localization --no-beacon --out results/gyro
python -m robot_localization --no-gyro --out results/beacon
python -m robot_localization --no-gyro --no-beacon --out results/odometry
```

Open `comparison.png` in each directory and compare the terminal root
mean square position errors (RMSE). These measurements use seed 8.

| Directory under `results/` | Slip | Inputs used by the filter | Odometry RMSE (m) | EKF RMSE (m) |
| --- | ---: | --- | ---: | ---: |
| `default` | 5% | Encoders, gyro and beacon | 0.17161 | 0.05885 |
| `slip10` | 10% | Encoders, gyro and beacon | 0.34445 | 0.07090 |
| `gyro` | 5% | Encoders and gyro | 0.17161 | 0.13230 |
| `beacon` | 5% | Encoders and beacon | 0.17161 | 0.07657 |
| `odometry` | 5% | Encoders only | 0.17161 | 0.17161 |

Compare `default` with `slip10` to isolate the effect of increasing slip.
Compare the four 5% runs to isolate the effect of sensor selection.
Disabling fusion preserves the sensor log, so the odometry error stays
constant across those runs. With both corrections disabled, the filter
follows wheel odometry. See the [30-seed experiment](docs/test_plan.md#paired-experiment)
for results across multiple noise realizations.

## Python configuration

[SimulationConfig](src/robot_localization/config.py) groups immutable
settings. The command line exposes only a subset. This example doubles
the sampling rate and reduces slip to 3%.

```python
from pathlib import Path

from robot_localization.config import Noise, SimulationConfig
from robot_localization.export import save_run
from robot_localization.simulation import run_simulation
from robot_localization.visualization import report

config = SimulationConfig(dt_s=0.025, noise=Noise(slip=0.03))
run = run_simulation(config)
out = Path("results/custom")
save_run(run, out)
report(run, out)
print(run.rmse(run.ekf))
```

| Field | Default | Meaning |
| --- | --- | --- |
| `seed` | 8 | Random seed |
| `duration_s` | 60 s | One complete figure eight |
| `dt_s` | 0.05 s | Encoder, gyro and pose interval |
| `beacon_period_s` | 1 s | Interval between position readings |
| `amplitude_x_m`, `amplitude_y_m` | 5 m, 2 m | Reference amplitudes |
| `robot.radius_m`, `robot.track_m` | 0.09 m, 0.48 m | Wheel radius and wheel separation |
| `noise.slip` | 0.05 | Fractional encoder noise |
| `noise.gyro_radps` | 0.025 rad/s | Gyro standard deviation |
| `noise.beacon_m` | 0.15 m | Position standard deviation per axis |
| `estimator.use_gyro`, `estimator.use_beacon` | Both `True` | Select readings for fusion while preserving sensor draws |

Physical scales and periods must be finite and positive. Duration and beacon
period must each span a whole number of steps. A beacon period longer than
the run produces no position readings. Noise scales may be zero.

## Interfaces

| Function | Contract |
| --- | --- |
| [simulate](src/robot_localization/simulation.py)`(seed=8, slip=0.05, use_gyro=True, use_beacon=True)` | Return a `Run` using the command-line scenario |
| `run_simulation(config, *, sensor=measure, estimator=estimate)` | Return a `Run` with optional [injected functions](docs/architecture.md#interfaces) |
| [motion](src/robot_localization/models.py)`(pose, control, dt_s)` | Return pose (3,), state Jacobian (3, 3) and input Jacobian (3, 2) |
| [estimate](src/robot_localization/algorithms/ekf.py)`(pose, covariance, sample, config)` | Return pose (3,) and covariance (3, 3) after one interval |
| `Run.error(trajectory)`, `Run.rmse(trajectory)` | Return position distances (N,) and scalar root mean square error in meters |
| [save_run](src/robot_localization/export.py)`(run, out)` | Create the output path and write data and metadata |
| [report](src/robot_localization/visualization.py)`(run, out)`, `animate(run, out, live)` | Use an existing directory for file output |

The sensor callback returns a [Sample](src/robot_localization/sensors.py)
with a left/right `wheel_rates` array of shape (2,) in rad/s, an optional
scalar `gyro` in rad/s and an optional `beacon` array of shape (2,) in m.
Use `None` for missing optional readings.

## Output schema

`run.csv` contains 24 columns with nine significant digits. Each row
corresponds to one recorded time, including the initial state. The default
run has N = 1,201 rows excluding the header. Arrays use float64.

| `Run` field | Shape | CSV columns | Units |
| --- | --- | --- | --- |
| `time` | (N,) | `t` | s |
| `truth` | (N, 3) | `x,y,theta` | m, m, rad |
| `odom` | (N, 3) | `ox,oy,otheta` | m, m, rad |
| `ekf` | (N, 3) | `ex,ey,etheta` | m, m, rad |
| `sensors` | (N, 5) | `left,right,gyro,bx,by` | rad/s for rates, m for positions |
| `covariance` | (N, 3, 3) | `Pxx,Pxy,Pxt,Pyx,Pyy,Pyt,Ptx,Pty,Ptt` | m², m·rad or rad² in row-major order |

In covariance labels, `t` denotes heading. Missing readings appear as `nan`.
`config.json` records `Run.config` plus `trajectory`, `slip_model`,
`sample_hz` and `beacon_hz`. Preserve the software versions separately
when comparing runs.

## Testing and validation

[Project metadata](pyproject.toml) requires Python 3.11+, NumPy 1.26+,
Matplotlib 3.8+ and Pillow 10+. Install the development extra for Ruff,
mypy, pytest and pytest-cov. Run from the repository root.

```bash
python -m pip install -e ".[dev]"
python -m ruff check .
python -m ruff format --check .
python -m mypy src tests main.py
python -m pytest -q --cov=robot_localization.algorithms --cov-report=term-missing --cov-fail-under=90
```

The coverage threshold applies to the algorithm package.
See the [test plan](docs/test_plan.md) for acceptance criteria and the
30-seed comparison.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| `No module named robot_localization` | Install from the root with the same interpreter used to run the module. |
| Invalid seed, slip or timing | Check the ranges above. Pass `0.05` for 5% slip. |
| Missing `init.tcl` or `tk.tcl` | Check the [Windows Tcl/Tk installation](#windows-live-playback). |
| No display | Use `--gif` for file playback. GIF export uses an off-screen canvas. |
| No live window | Check that Matplotlib uses an interactive backend and a display is available. |
| Singular innovation covariance | Check the independent noise assumptions and exact observations in the [filter model](algorithm/algorithms.md). |

### Windows live playback

With a Tk backend, `--live` checks the base Python installation under
`sys.base_prefix/tcl` for the matching Tcl and Tk versions. It sets
missing `TCL_LIBRARY` and `TK_LIBRARY` values only in the running process
when the corresponding scripts exist. Explicit settings take precedence.

If the terminal previously selected `Agg` for headless use, clear that
override in the current PowerShell session before opening the live window.

```powershell
Remove-Item Env:MPLBACKEND -ErrorAction SilentlyContinue
python -m robot_localization --live
```

If Tk still reports a missing script, check any existing library overrides
and verify that the base Python installation includes Tcl/Tk support.
Repair the Python installation if the scripts are missing.
