"""Check trajectory visibility and synchronized error playback."""

import os
from pathlib import Path

import numpy as np
import pytest
from matplotlib.figure import Figure

from robot_localization.config import SimulationConfig
from robot_localization.simulation import run_simulation
from robot_localization.visualization import (
    _configure_tk_libraries,
    _create_error_chart,
    _create_playback,
    _select_gif_indices,
    confidence,
    setup,
)


def test_tk_discovers_installed_scripts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tkinter = pytest.importorskip("tkinter")
    tcl = tmp_path / "tcl" / f"tcl{tkinter.TclVersion}"
    tk = tmp_path / "tcl" / f"tk{tkinter.TkVersion}"
    for directory, script in ((tcl, "init.tcl"), (tk, "tk.tcl")):
        directory.mkdir(parents=True)
        (directory / script).touch()
    monkeypatch.setattr(os, "environ", os.environ.copy())
    monkeypatch.delenv("TCL_LIBRARY", raising=False)
    monkeypatch.delenv("TK_LIBRARY", raising=False)

    _configure_tk_libraries(tmp_path)

    assert os.environ["TCL_LIBRARY"] == str(tcl)
    assert os.environ["TK_LIBRARY"] == str(tk)


def test_tk_preserves_override_and_ignores_missing_scripts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    tkinter = pytest.importorskip("tkinter")
    tcl = tmp_path / "tcl" / f"tcl{tkinter.TclVersion}"
    tcl.mkdir(parents=True)
    (tcl / "init.tcl").touch()
    monkeypatch.setenv("TCL_LIBRARY", "custom")
    monkeypatch.delenv("TK_LIBRARY", raising=False)

    _configure_tk_libraries(tmp_path)

    assert os.environ["TCL_LIBRARY"] == "custom"
    assert "TK_LIBRARY" not in os.environ


def test_overlapping_paths_have_distinct_styles() -> None:
    run = run_simulation(SimulationConfig(duration_s=1.0))
    axes = Figure().add_subplot()

    paths = setup(axes, run)
    truth, odometry, ekf = [line for line, _ in paths]

    assert len({line.get_color() for line in (truth, odometry, ekf)}) == 3
    assert len({line.get_linestyle() for line in (truth, odometry, ekf)}) == 3
    assert truth.get_linewidth() > ekf.get_linewidth()


def test_error_chart_rewinds_without_future_samples() -> None:
    axes = Figure().add_subplot()
    time_s = np.array([0.0, 0.5, 1.0])
    values = (np.array([0.0, 2.0, 3.0]), np.zeros(3))
    update = _create_error_chart(axes, time_s, values, "Error", "cm")

    update(2)
    update(1)

    cursor, odometry, ekf = axes.lines
    np.testing.assert_allclose(
        np.asarray(cursor.get_xydata(), dtype=float)[:, 0], [0.5, 0.5]
    )
    np.testing.assert_allclose(
        np.asarray(odometry.get_xydata(), dtype=float)[:, 0], time_s[:2]
    )
    np.testing.assert_allclose(
        np.asarray(odometry.get_xydata(), dtype=float)[:, 1], [0.0, 2.0]
    )
    np.testing.assert_allclose(
        np.asarray(ekf.get_xydata(), dtype=float)[:, 1], [0.0, 0.0]
    )
    assert "2.0 cm" in axes.texts[0].get_text()


@pytest.mark.parametrize("dt_s", [0.025, 0.05, 0.1])
def test_gif_preserves_duration_and_final_pose(dt_s: float) -> None:
    run = run_simulation(SimulationConfig(duration_s=1.2, dt_s=dt_s))

    indices = _select_gif_indices(run)

    # At 4x speed and 10 frames/s, adjacent frames span 0.4 s.
    np.testing.assert_allclose(run.time[indices], [0.0, 0.4, 0.8, 1.2])
    assert indices[-1] == len(run.time) - 1


def test_gif_keeps_last_sample_between_frame_times() -> None:
    run = run_simulation(SimulationConfig(duration_s=1.05))

    indices = _select_gif_indices(run)

    assert indices[0] == 0
    assert indices[-1] == len(run.time) - 1


def test_setup_rejects_misaligned_timestamps() -> None:
    run = run_simulation(SimulationConfig(duration_s=1.0))
    run.time[1] = run.time[0]

    with pytest.raises(ValueError, match="timestamps"):
        setup(Figure().add_subplot(), run)


def test_setup_rejects_nonfinite_pose() -> None:
    run = run_simulation(SimulationConfig(duration_s=1.0))
    run.ekf[1, 0] = np.nan

    with pytest.raises(ValueError, match="finite"):
        setup(Figure().add_subplot(), run)


def test_confidence_rejects_negative_sample() -> None:
    run = run_simulation(SimulationConfig(duration_s=1.0))

    with pytest.raises(IndexError, match="sample"):
        confidence(Figure().add_subplot(), run, -1, 2.0, "black")


def test_playback_converts_units_across_yaw_boundary() -> None:
    run = run_simulation(SimulationConfig(duration_s=1.0))
    run.truth[1] = [0.0, 0.0, np.deg2rad(179.0)]
    run.ekf[1] = [0.03, 0.04, np.deg2rad(-179.0)]
    figure = Figure()
    render = _create_playback(figure, run)

    render(1)

    trajectory, position, heading = figure.axes
    assert "0.05 s" in trajectory.get_title(loc="left")
    assert "5.0 cm" in position.texts[1].get_text()
    assert "2.0 °" in heading.texts[1].get_text()
