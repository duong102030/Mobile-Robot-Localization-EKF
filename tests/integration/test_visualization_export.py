"""Verify headless export of the report and synchronized playback."""

from pathlib import Path

import pytest
from PIL import Image, ImageSequence

from robot_localization.config import SimulationConfig
from robot_localization.simulation import run_simulation
from robot_localization.visualization import animate, report


def test_export_writes_complete_short_animation(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run = run_simulation(SimulationConfig(duration_s=1.2, dt_s=0.1))
    monkeypatch.setattr(
        "matplotlib.pyplot.figure", lambda **kwargs: pytest.fail("GUI requested")
    )

    report(run, tmp_path)
    animate(run, tmp_path, live=False)

    with Image.open(tmp_path / "comparison.png") as image:
        image.verify()
    with Image.open(tmp_path / "robot.gif") as animation:
        assert sum(1 for _ in ImageSequence.Iterator(animation)) == 4
        animation.seek(3)
        assert animation.info["duration"] == 100
