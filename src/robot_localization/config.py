"""Validate physical, sampling and estimation parameters in SI units."""

from dataclasses import dataclass
from math import isclose, isfinite


@dataclass(frozen=True)
class Robot:
    """Specify wheel radius and lateral separation in meters."""

    radius_m: float = 0.09
    track_m: float = 0.48

    def __post_init__(self) -> None:
        require_positive(self.radius_m, "Wheel radius")
        require_positive(self.track_m, "Wheel track")


@dataclass(frozen=True)
class Noise:
    """Set independent Gaussian standard deviations per sample."""

    slip: float = 0.05
    gyro_radps: float = 0.025
    beacon_m: float = 0.15

    def __post_init__(self) -> None:
        for name, value in vars(self).items():
            if not isfinite(value) or value < 0:
                raise ValueError(f"{name} must be finite and non-negative.")


@dataclass(frozen=True)
class EstimatorSettings:
    """Select measurements for fusion without altering sensor sampling."""

    use_gyro: bool = True
    use_beacon: bool = True


def require_positive(value: float, name: str) -> None:
    """Reject nonfinite and nonpositive physical scales."""
    if not isfinite(value) or value <= 0:
        raise ValueError(f"{name} must be finite and positive.")


@dataclass(frozen=True)
class SimulationConfig:
    """Define one figure eight with whole sampling intervals."""

    seed: int = 8
    duration_s: float = 60.0
    dt_s: float = 0.05
    beacon_period_s: float = 1.0
    amplitude_x_m: float = 5.0
    amplitude_y_m: float = 2.0
    robot: Robot = Robot()
    noise: Noise = Noise()
    estimator: EstimatorSettings = EstimatorSettings()

    def __post_init__(self) -> None:
        if type(self.seed) is not int or self.seed < 0:
            raise ValueError("Seed must be a non-negative integer.")
        require_positive(self.dt_s, "Sample period")
        require_positive(self.amplitude_x_m, "Horizontal amplitude")
        require_positive(self.amplitude_y_m, "Vertical amplitude")
        for period in (self.duration_s, self.beacon_period_s):
            require_positive(period, "Duration or beacon period")
            steps = period / self.dt_s
            if (
                not isfinite(steps)
                or steps < 1
                or not isclose(steps, round(steps), rel_tol=0, abs_tol=1e-9)
            ):
                raise ValueError(
                    "Duration and beacon period must be multiples of dt_s."
                )


DEFAULT = SimulationConfig()
