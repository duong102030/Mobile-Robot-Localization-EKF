"""Verify synchronized recordings and the original assignment scenario."""

import json
from pathlib import Path

import numpy as np
import pytest

from robot_localization.config import Noise, SimulationConfig
from robot_localization.export import save_run
from robot_localization.simulation import Run, run_simulation, simulate


@pytest.fixture(scope="module")
def experiment() -> Run:
    """Record a repeatable default run."""
    return simulate()


def test_default_figure_eight_alignment(experiment: Run) -> None:
    time = experiment.time

    np.testing.assert_allclose(time, np.linspace(0, 60, 1201))
    np.testing.assert_allclose(
        experiment.truth[::300, :2],
        [[0, 0], [5, 0], [0, 0], [-5, 0], [0, 0]],
        atol=2e-4,
    )
    for path in (experiment.truth, experiment.odom, experiment.ekf):
        assert path.shape == (1201, 3)
        assert np.isfinite(path).all()
    assert experiment.sensors.shape == (1201, 5)
    np.testing.assert_allclose(
        time[np.isfinite(experiment.sensors[:, 3])], np.arange(1, 61)
    )


def test_covariance_invariants(experiment: Run) -> None:
    covariance = experiment.covariance

    assert covariance.shape == (1201, 3, 3)
    assert np.isfinite(covariance).all()
    np.testing.assert_allclose(covariance, covariance.transpose(0, 2, 1), atol=1e-12)
    assert np.linalg.eigvalsh(covariance).min() >= -1e-12


def test_replay_matches_original_metrics(experiment: Run) -> None:
    replay = simulate()

    np.testing.assert_allclose(replay.sensors, experiment.sensors)
    np.testing.assert_allclose(replay.ekf, experiment.ekf)
    assert replay.rmse(replay.odom) == pytest.approx(0.1716096285)
    assert replay.rmse(replay.ekf) == pytest.approx(0.0588457203)


def test_missing_corrections_match_odometry(experiment: Run) -> None:
    result = simulate(use_gyro=False, use_beacon=False)

    np.testing.assert_allclose(result.sensors, experiment.sensors)
    np.testing.assert_allclose(result.ekf, result.odom, atol=1e-12)


def test_zero_slip_recovers_truth() -> None:
    result = simulate(slip=0.0)

    np.testing.assert_allclose(result.odom, result.truth, atol=1e-10)
    np.testing.assert_allclose(result.ekf, result.truth, atol=1e-10)


def test_configurable_export_and_known_rmse(tmp_path: Path) -> None:
    result = run_simulation(SimulationConfig(duration_s=1.0, dt_s=0.1, seed=42))
    shifted = result.truth + [3.0, 4.0, 0.0]

    save_run(result, tmp_path)
    metadata = json.loads((tmp_path / "config.json").read_text(encoding="utf-8"))
    rows = np.loadtxt(tmp_path / "run.csv", delimiter=",", skiprows=1)

    assert rows.shape == (11, 24)
    assert metadata["sample_hz"] == 10
    assert metadata["seed"] == 42
    assert result.rmse(shifted) == pytest.approx(5.0)


def test_exact_sensors_need_no_regularization() -> None:
    config = SimulationConfig(noise=Noise(0.0, 0.0, 0.0))

    result = run_simulation(config)

    np.testing.assert_allclose(result.ekf, result.truth, atol=1e-12)
    np.testing.assert_allclose(result.covariance, 0.0, atol=1e-15)
