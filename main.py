"""Preserve the original script and its output directory."""

from pathlib import Path

from robot_localization.__main__ import main as _run
from robot_localization.visualization import animate, confidence, report, setup

__all__ = ["main", "animate", "confidence", "report", "setup"]


def main() -> None:
    """Run the legacy CLI with outputs as the default destination."""
    _run(Path("outputs"))


if __name__ == "__main__":
    main()
