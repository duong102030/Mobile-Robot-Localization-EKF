# Engineering Standards for Mobile Robot Localization

Use the [Markdown standards](rules/rules_for_markdown.md) for documentation and the [simulation reference](REFERENCE.md) for supported interfaces and checks.

## 1. Purpose and Scope

This document defines mandatory engineering rules for the IMU and Wheel Encoder EKF Mobile Robot Localization project. Apply these rules to new and modified Python source code, tests, configuration, and documentation. Inspect existing code and applicable nested instructions before making changes. Preserve unrelated user changes. Do not introduce unrelated refactoring or dependencies.

The project implements a reproducible Python simulation of mobile robot localization, sensor fusion, wheel odometry, and Extended Kalman Filtering (EKF). Compare estimated trajectories against independent ground truth.

The conventions below extend PEP 8 and PEP 257. Examples are illustrative snippets, not standalone programs. Imports and surrounding definitions may be omitted where they are not the subject of the rule.

## 2. Python Coding Rules

### PY-001 — Naming conventions

Use descriptive English identifiers. Use `snake_case` for modules, packages, functions, methods, variables and parameters; `PascalCase` for classes and exceptions; `UPPER_SNAKE_CASE` for constants. Prefix internal members with one underscore. Use verbs for functions and predicates such as `is_valid` for booleans. Avoid ambiguous abbreviations. Conventional mathematical symbols are permitted within short, documented derivations; prefer descriptive names in production APIs.

| Entity | Non-compliant | Compliant |
| --- | --- | --- |
| Module | `WheelEncoder.py` | `wheel_encoder.py` |
| Variable | `robotPos` | `robot_position` |
| Function | `CalcPos()` | `calculate_position()` |
| Class | `extended_kalman_filter` | `ExtendedKalmanFilter` |
| Constant | `sampleTime` | `SAMPLE_PERIOD_S` |
| Internal method | `internalUpdate()` | `_update_covariance()` |
| Boolean | `flag` | `is_initialized` |
| Test | `test1()` | `test_predict_preserves_heading_when_stationary()` |

### PY-002 — File and module structure

Give each module a single cohesive purpose. Place the module documentation first, then imports, constants, public definitions and internal helpers as appropriate. Keep executable entry points behind a main guard. Avoid execution, plotting, network access or file writes during import.

Non-compliant:

```python
run_simulation()
```

Compliant:

```python
"""Run the localization simulation."""

from robot_localization.simulation import run_simulation


def main() -> None:
    """Execute the configured simulation."""
    run_simulation()


if __name__ == "__main__":
    main()
```

### PY-003 — Indentation and formatting

Use UTF-8, LF endings, four spaces per indentation level, no tabs, and one final newline. Use double quotes by default. Target 88 characters per code line (project convention); wrap prose comments at approximately 72 characters. Use implicit continuation inside brackets rather than backslashes. Do not combine statements with semicolons. Use whitespace around binary operators and after commas.

Non-compliant:

```python
if ready: x=1;y=2
```

Compliant:

```python
if ready:
    x = 1
    y = 2
```

### PY-004 — Blank lines and logical blocks

Use two blank lines between top-level functions and classes, one between methods, and one between logically distinct stages within a function. Keep related assignments together. Separate validation, computation, state mutation and return stages when distinct. Do not insert blank lines between every statement or use decorative separators to compensate for unclear structure.

Non-compliant:

```python
def predict(state, dt_s):
    if dt_s <= 0:
        raise ValueError("Invalid time step")
    predicted_state = propagate(state, dt_s)
    covariance = propagate_covariance(dt_s)
    return predicted_state, covariance
```

Compliant:

```python
def predict(state, dt_s):
    if dt_s <= 0:
        raise ValueError("Time step must be positive.")

    # Propagate the motion estimate before its uncertainty.
    predicted_state = propagate(state, dt_s)
    covariance = propagate_covariance(dt_s)

    return predicted_state, covariance
```

### PY-005 — Constants, macros and magic numbers

Python has no native C-style preprocessor macros. Use named constants, `Final`, enums or validated configuration instead. Centralize tunable defaults and physical parameters; do not duplicate their values across modules. Do not use mutable global state as a constant. Literals such as zero, one, simple indices or mathematical identities may remain when their meaning is obvious. Use `math.pi` or `np.pi` rather than approximations.

Non-compliant:

```python
steps = int(60 / 0.02)
heading_rad = heading_deg * 3.14 / 180
```

Compliant:

```python
from math import radians
from typing import Final

DEFAULT_DURATION_S: Final[float] = 60.0
DEFAULT_SAMPLE_PERIOD_S: Final[float] = 0.02

steps = int(DEFAULT_DURATION_S / DEFAULT_SAMPLE_PERIOD_S)
heading_rad = radians(heading_deg)
```

### PY-006 — Doxygen and docstrings

Document public modules, classes, functions and methods. Document nontrivial internal algorithms as well. Use triple-double-quoted docstrings with an imperative summary, followed by details when needed. For structured Doxygen documentation use `"""!` and `@brief`, `@param`, `@return`, `@exception`, `@note` as applicable. Configure Doxygen Python extraction and verify generated output when documentation generation is introduced. Do not duplicate identical information in a separate comment block. Include units, array dimensions, assumptions, side effects and exceptions when relevant. Keep trivial docstrings short; use ordinary Python docstrings where structured tags add no value.

Non-compliant:

```python
def get_distance(v, t):
    return v * t
```

Compliant:

```python
def calculate_distance(speed_mps: float, duration_s: float) -> float:
    """!@brief Calculate signed displacement at constant speed.

    @param speed_mps Signed linear speed in m/s.
    @param duration_s Elapsed time in seconds.
    @return Signed displacement in meters.
    @exception ValueError If the duration is negative.
    """
    if duration_s < 0.0:
        raise ValueError("Duration must be non-negative.")

    return speed_mps * duration_s
```

### PY-007 — Source code comments

Write English comments immediately above each non-obvious logical block. Explain its intent, assumptions, rationale or numerical constraint. Begin normal comments with `#` followed by one space. Add inline comments sparingly. Do not narrate every assignment, duplicate names, retain dead code in comments or add inaccurate comments. Update comments with behavior changes. Use `TODO(issue-id): reason` for tracked deferred work.

Non-compliant:

```python
# Add one to count.
count += 1
```

Compliant:

```python
# Normalize the angle to prevent discontinuities across the wrap boundary.
heading_rad = (heading_rad + np.pi) % (2.0 * np.pi) - np.pi
```

### PY-008 — Type annotations

Annotate function parameters and return values, including `None` where applicable. Use `numpy.typing.NDArray` for numeric arrays and document shape and units. Prefer precise types over `Any`; use `Protocol` for structural interfaces where useful. Type hints do not replace runtime validation at external boundaries.

Non-compliant:

```python
def distance(position):
    return np.linalg.norm(position)
```

Compliant:

```python
from numpy.typing import NDArray


def calculate_norm(position: NDArray[np.float64]) -> float:
    """Return the Euclidean norm of a position vector in meters."""
    return float(np.linalg.norm(position))
```

### PY-009 — Function and method design

Keep functions focused on one responsibility. Prefer explicit parameters and return values; avoid hidden dependencies, unnecessary mutation and mutable default arguments. Use early returns or explicit validation to reduce nesting. Split complex functions when responsibilities become distinct; do not split solely to satisfy an arbitrary line count.

Non-compliant:

```python
def record_sample(sample, samples=[]):
    samples.append(sample)
    return samples
```

Compliant:

```python
def record_sample(sample: float, samples: list[float]) -> list[float]:
    """Return a new sample history without modifying the input."""
    return [*samples, sample]
```

### PY-010 — Import organization

Group standard-library, third-party and local imports with one blank line between groups. Prefer explicit absolute imports; avoid wildcard imports and unused imports. Avoid manual `sys.path` manipulation.

Non-compliant:

```python
from numpy import *
import os, sys
```

Compliant:

```python
from pathlib import Path

import numpy as np

from robot_localization.config import SimulationConfig
```

### PY-011 — Exception handling

Validate external inputs and raise specific exceptions with actionable messages. Catch only exceptions that can be handled meaningfully. Preserve exception chains; never silently suppress errors. Do not use assertions for public input validation.

Non-compliant:

```python
try:
    data = load_measurements(path)
except Exception:
    pass
```

Compliant:

```python
try:
    data = load_measurements(path)
except FileNotFoundError as exc:
    raise FileNotFoundError(f"Measurement file not found: {path}") from exc
```

### PY-012 — Logging

Use the standard `logging` module with module-level loggers. Configure handlers and levels at the application boundary. Use parameterized messages, appropriate severity and context. Reserve `print` for intentional CLI output; avoid per-sample logging by default.

Non-compliant:

```python
print("EKF error!!!")
```

Compliant:

```python
import logging

logger = logging.getLogger(__name__)
logger.warning("Measurement rejected at t=%.3f s", timestamp_s)
```

### PY-013 — Configuration management

Use a typed configuration object for simulation parameters and validate values at construction or loading. Separate physical parameters, sensor noise and estimator settings. Use `pathlib.Path`; avoid machine-specific absolute paths. Keep secrets out of source control. Defaults are illustrative unless approved by the experiment specification.

Non-compliant:

```python
simulation_duration = 60  # Repeated across several modules.
```

Compliant:

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class SimulationConfig:
    """Define validated simulation timing parameters."""

    duration_s: float = 60.0
    sample_period_s: float = 0.02

    def __post_init__(self) -> None:
        if not 0.0 < self.sample_period_s <= self.duration_s < float("inf"):
            raise ValueError("Invalid simulation timing configuration.")
```

### PY-014 — Maintainability

Apply SOLID, DRY, KISS and YAGNI pragmatically. Prefer clear composition and pure functions for mathematics. Avoid redundant implementations, unnecessary inheritance, global mutable state and premature abstraction. Preserve public contracts unless a breaking change is explicitly required.

Non-compliant:

```python
left_speed_mps = left_rate_radps * wheel_radius_m
right_speed_mps = right_rate_radps * wheel_radius_m
# Repeat the same conversion in multiple independent modules.
```

Compliant:

```python
def wheel_linear_speed(rate_radps: float, radius_m: float) -> float:
    """Convert wheel angular speed to linear speed in m/s."""
    return rate_radps * radius_m
```

Reuse the conversion when it represents a shared domain operation; do not abstract every simple expression.

## 3. Architecture and Design Patterns

### ARCH-001 — Repository organization

Preserve the existing layout and avoid unnecessary moves. Declare runtime
dependencies in [pyproject.toml](pyproject.toml) and development tools in
the `dev` extra. Keep executable logic in the package.

| Path | Responsibility |
| --- | --- |
| [main.py](main.py) | Legacy command-line wrapper |
| [src/robot_localization](src/robot_localization/) | Configuration, simulation, sensors, models, evaluation, export and visualization |
| [algorithms](src/robot_localization/algorithms/) | Extended Kalman Filter (EKF) |
| [tests](tests/) | Unit and integration tests |
| [README](README.md) and [reference](REFERENCE.md) | First run, configuration, interfaces and checks |
| [Algorithm specification](algorithm/algorithms.md) and [design guides](docs/) | Models, coordination, derivations and validation |
| `results/` and `outputs/` | Ignored experiment artifacts |

Non-compliant: one `main.py` containing sensor simulation, EKF mathematics, file I/O and plotting.

Compliant: `algorithms/ekf.py` implements estimation; `visualization.py` renders supplied results; `simulation.py` coordinates execution. Generated artifacts belong in `results/` and are ignored by default unless selected as documented reference outputs.

### ARCH-002 — Design patterns

Use Strategy for interchangeable estimators, Dependency Injection for sensors and random generators, and Adapter for external sensor APIs when needed. Use dataclasses for structured values. Introduce Factory or Observer only when actual construction or event-distribution complexity justifies it. Avoid mandatory patterns for every class.

Non-compliant: instantiate a concrete sensor and estimator inside every simulation step.

Compliant (Strategy and Dependency Injection):

```python
from typing import Protocol


class Localizer(Protocol):
    """Define the common localization interface."""

    def predict(self, control: NDArray[np.float64], dt_s: float) -> None:
        ...


def advance_localizer(
    localizer: Localizer,
    control: NDArray[np.float64],
    dt_s: float,
) -> None:
    """Advance an injected localization strategy."""
    localizer.predict(control, dt_s)
```

### ARCH-003 — Separation of responsibilities

Keep algorithms independent of plotting, filesystem operations and simulator-specific APIs. Ground truth must not be available to an estimator except through explicitly simulated measurements or documented initialization. Pass dependencies explicitly. Avoid circular imports.

Non-compliant:

```python
estimated_state = true_state.copy()
plot_trajectory(estimated_state)
```

Compliant:

```python
localizer.predict(measured_control, dt_s)
localizer.update(position_measurement)
estimated_state = localizer.state.copy()
```

The simulation controller records the estimate; evaluation and visualization consume recorded results separately.

## 4. Robotics and Numerical Rules

### ROB-001 — Units and coordinate frames

Use SI units internally: meters, seconds, radians, m/s and rad/s. Include unit suffixes in ambiguous identifiers. Document world/body frame conventions, wheel ordering, angle sign and wrap interval. Convert at boundaries. For the planar model, use counterclockwise positive yaw and `[-pi, pi)` normalization.

Non-compliant:

```python
x_m += speed_mps * np.cos(heading_deg) * dt_s
```

Compliant:

```python
heading_rad = np.deg2rad(heading_deg)
x_m += speed_mps * np.cos(heading_rad) * dt_s
```

### ROB-002 — Numerical computation

Use NumPy arrays with explicit shape contracts and floating-point precision appropriate to the model (float64 by default). Validate finite inputs, dimensions and positive time steps. Prefer solving linear systems over explicitly inverting matrices. Use matrix multiplication (`@`) for linear algebra. Compare floating-point values with suitable tolerances.

Non-compliant:

```python
kalman_gain = cross_covariance @ np.linalg.inv(innovation_covariance)
```

Compliant:

```python
kalman_gain = np.linalg.solve(
    innovation_covariance.T,
    cross_covariance.T,
).T
```

### ROB-003 — EKF implementation

Keep state, control and measurement models consistent with their documented dimensions. The implementation uses planar pose `[x, y, theta]`, control `[v, omega]`, encoder/IMU inputs for prediction, and simulated absolute position for correction. Revise the model explicitly if angular velocity becomes a measured state. Never feed a gyroscope rate into a heading measurement equation without a justified model. Document Jacobians, noise covariance units, independence assumptions and sensor update timing. Normalize angular states and angular innovations where applicable. Prefer the Joseph covariance update and preserve covariance symmetry. Do not hide invalid or singular covariance with arbitrary jitter; diagnose and document any regularization.

Non-compliant:

```python
covariance = (identity - kalman_gain @ measurement_jacobian) @ covariance
# No distinction between predicted and corrected covariance.
```

Compliant:

```python
# Preserve covariance symmetry and numerical stability during correction.
correction = identity - kalman_gain @ measurement_jacobian
updated_covariance = (
    correction @ predicted_covariance @ correction.T
    + kalman_gain @ measurement_noise @ kalman_gain.T
)
updated_covariance = 0.5 * (updated_covariance + updated_covariance.T)
```

### ROB-004 — Reproducible simulation

Inject a NumPy random generator initialized from a recorded seed. Use identical ground truth and comparable sensor realizations for baseline and EKF evaluations. Record sample rates, noise distributions, slip definition, duration, trajectory and configuration. Use multiple predetermined seeds for robustness assessment. Do not tune on the final evaluation run alone. Report measured metrics without fabricating improvements.

The assignment requires a 60-second figure-eight trajectory and 5% random wheel slip. Explicitly document whether 5% denotes amplitude, standard deviation or event probability. Use position error and RMSE; distinguish a 2-sigma planar ellipse (approximately 86.5% Gaussian coverage) from a 95% planar ellipse (scale approximately 2.448). Document heading error with angle wrapping.

Non-compliant:

```python
noise = np.random.normal(0.0, 0.05)
```

Compliant:

```python
rng = np.random.default_rng(config.seed)
slip_fraction = rng.normal(0.0, config.noise.slip, size=2)
```

## 5. Testing Rules

### TEST-001 — Test structure and naming

Use pytest. Place tests under `tests/`; use `test_<module>.py` and `test_<behavior>_<condition>`. Use Arrange–Act–Assert with blank lines between phases. Use fixtures and parametrization to reduce duplication. Avoid test-order dependence, unseeded randomness and external services in unit tests.

Non-compliant:

```python
def test1():
    assert calculate_distance(2.0, 3.0) == 6.0
```

Compliant:

```python
def test_calculate_distance_returns_expected_displacement() -> None:
    # Arrange
    speed_mps = 2.0
    duration_s = 3.0

    # Act
    distance_m = calculate_distance(speed_mps, duration_s)

    # Assert
    assert distance_m == pytest.approx(6.0)
```

### TEST-002 — Unit and integration testing

Test individual mathematical functions independently; test sensor-to-estimator interactions through integration tests. Add a regression test for each fixed defect. Use deterministic analytical expectations where available, not a copy of the production calculation. Use fakes or mocks at external boundaries, not for the core mathematics under test.

Non-compliant: verify only that a 60-second simulation exits without raising an exception.

Compliant:

```python
def test_calculate_distance_rejects_negative_duration() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        calculate_distance(1.0, -1.0)
```

Additionally, integration tests must verify time alignment, finite estimates, output dimensions and reproducible metrics.

### TEST-003 — Coverage and edge cases

Cover nominal behavior, boundary conditions, invalid inputs and numerical invariants. Proposed target: at least 90% line coverage for core algorithm modules; coverage alone does not establish correctness. Do not weaken assertions or skip failures to satisfy CI.

| Test area | Required cases |
| --- | --- |
| Motion model | Stationary, straight, turning, angle wrapping, invalid dt |
| Jacobians | Analytical derivatives against finite differences |
| Sensors | Zero noise, seeded noise, Gaussian slip statistics, invalid parameters |
| EKF prediction | Expected pose, covariance propagation |
| EKF correction | Known analytical update, zero innovation, missing measurement |
| Covariance | Finite, symmetric and positive semidefinite within tolerance |
| Integration | 60-second figure eight, aligned samples, deterministic replay |
| Evaluation | Known RMSE, wrapped heading error, confidence ellipse axes |

Non-compliant: exact equality of floating-point trajectories or an unconditional claim that EKF wins on every random seed.

Compliant:

```python
np.testing.assert_allclose(
    estimated_position_m,
    expected_position_m,
    rtol=1e-7,
    atol=1e-9,
)
```

Select tolerances based on the numerical scale. Evaluate EKF improvements across a documented, fixed scenario suite rather than asserting universal superiority.

## 6. Documentation Rules

### DOC-001 — Technical writing

Write repository documentation in English Markdown. Follow the [required locations](rules/rules_for_markdown.md#deliverables) and keep supporting guides under `docs/`. Use concise, formal, objective technical language. Define acronyms at first use. State requirements, assumptions, interfaces, equations, units, constraints, verification methods and limitations as applicable. Avoid conversational expressions, marketing claims, filler and duplicated content. Distinguish implemented behavior from proposed behavior. Keep documentation synchronized with code.

Non-compliant: “Now let's try this really cool filter and see how well it works.”

Compliant: “The EKF estimates planar pose from encoder and gyroscope inputs. Absolute position measurements correct accumulated drift.”

For design documents, use relevant sections from: Purpose, Scope, Requirements, Architecture, Interfaces, Algorithm, Configuration, Verification, Limitations and References. Use Mermaid or equations where they convey information more efficiently than prose. Cite original technical references.

### DOC-002 — README requirements

Use uppercase `README.md` at the repository root as the project entry point. Include project title, objective, scope, architecture overview, prerequisites, installation, execution, configuration, testing, output examples, documentation links and license status. Do not turn README into a full theoretical report. Commands must match actual entry points and dependencies. Do not invent badges, screenshots, metrics or license terms.

Non-compliant: “Run the Python file to start.”

Maintain the [first run](README.md#installation-and-first-run) on Windows and POSIX systems. Keep development commands in the [testing reference](REFERENCE.md#testing-and-validation).

### DOC-003 — Markdown formatting

Use a single H1 title, sequential heading levels, fenced code blocks with language identifiers, descriptive links and repository-relative paths. Use tables for compact comparison, numbered lists for ordered procedures, and explicit units for numeric data. Keep diagrams and commands consistent with actual code. Avoid decorative emojis and excessive emphasis.

Non-compliant: an unlabelled code fence and heading levels that jump from H1 to H4.

Compliant:

````markdown
# EKF Design

## State Model

The state vector represents planar position and heading.

```python
state = np.array([x_m, y_m, heading_rad])
```
````

## 7. Quality Assurance and Agent Workflow

### QA-001 — Static analysis and formatting

Use Ruff for formatting, linting and import sorting; pytest for testing; pytest-cov for coverage; and mypy for type checking when configured. Keep tool settings in `pyproject.toml`. Configured baseline: Python 3.11+, Ruff line length 88, lint rules E4/E7/E9/F/I/N/B/UP, with narrow documented exceptions for conventional mathematical notation if required. Pin or constrain tool versions in the development environment. Do not enable conflicting docstring lint rules for Doxygen syntax.

Non-compliant: suppress lint errors globally or format unrelated files during a small fix.

Compliant: format changed files, then run configured checks. Use the following commands in the development environment.

```bash
python -m ruff check .
python -m ruff format --check .
python -m pytest -q
python -m pytest --cov=robot_localization.algorithms --cov-report=term-missing --cov-fail-under=90
python -m mypy src tests main.py
```

Do not claim checks passed unless executed. Report missing dependencies or unavailable checks explicitly.

### QA-002 — Code Review Rules

Review correctness before formatting. Flag regressions, invalid dimensions or units, wrong Jacobians, inconsistent noise models, ground-truth leakage, nondeterminism, unsafe input handling and missing tests. Verify documentation and API compatibility. Identify findings with severity, file/line, impact and suggested correction. Leave unrelated code unchanged. Use automated checks for style issues where possible.

Non-compliant: “The code looks good.”

Compliant: “High — `algorithms/ekf.py`: the position measurement Jacobian has incompatible dimensions, causing the update to fail. Use the documented 2 × 3 Jacobian and add a correction-step regression test.”

### QA-003 — Definition of Done

Before implementing, inspect the repository and applicable instructions; identify affected modules, interfaces, tests and documentation. Make the smallest cohesive change that meets the requirement. Do not silently change the mathematical model, experiment conditions or public API. Record assumptions and unresolved decisions.

A change is complete only when applicable items are satisfied:

- [ ] Implementation meets the requested behavior and relevant requirements.
- [ ] Naming, formatting, logical spacing and comments follow this document.
- [ ] No unexplained magic numbers, unused imports or dead code remain.
- [ ] Public interfaces have types and appropriate documentation.
- [ ] Unit and integration tests cover changed behavior and relevant edge cases.
- [ ] Configured lint, formatting, type and test checks pass.
- [ ] Relevant Markdown documentation and README commands remain accurate.
- [ ] Simulation results are reproducible and reported without unsupported claims.
- [ ] No unrelated changes, secrets or generated temporary files are included.
- [ ] Final summary states changes, verification results, assumptions and blockers.

Non-compliant: report all tests passed without executing them.

Compliant: report actual commands, results and any skipped checks, including the reason. Do not describe a blocked check as successful.

## 8. References

- [PEP 8 — Style Guide for Python Code](https://peps.python.org/pep-0008/)
- [PEP 257 — Docstring Conventions](https://peps.python.org/pep-0257/)
- [PEP 484 — Type Hints](https://peps.python.org/pep-0484/)
- [Doxygen — Documenting the Code](https://www.doxygen.nl/manual/docblocks.html)
- [pytest — Good Integration Practices](https://docs.pytest.org/en/stable/explanation/goodpractices.html)
- [Ruff — Linter](https://docs.astral.sh/ruff/linter/)
- [Ruff — Formatter](https://docs.astral.sh/ruff/formatter/)
- [Codex — AGENTS.md Guidance](https://learn.chatgpt.com/docs/agent-configuration/agents-md)
- Thrun, Burgard, and Fox. *Probabilistic Robotics*. MIT Press, 2005.
- Siegwart, Nourbakhsh, and Scaramuzza. *Introduction to Autonomous Mobile Robots*, 2nd ed. MIT Press, 2011.
