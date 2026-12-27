"""Run the localization experiment from the command line."""

import argparse
import logging
from pathlib import Path

import matplotlib.pyplot as plt

from robot_localization.config import DEFAULT
from robot_localization.export import save_run
from robot_localization.simulation import simulate
from robot_localization.visualization import animate, report

logger = logging.getLogger(__name__)


def main(default_out: Path = Path("results")) -> None:
    """Parse simulation arguments and export results."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=DEFAULT.seed)
    parser.add_argument("--slip", type=float, default=DEFAULT.noise.slip)
    parser.add_argument("--out", type=Path, default=default_out)
    parser.add_argument("--gif", action="store_true")
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--no-gyro", action="store_true")
    parser.add_argument("--no-beacon", action="store_true")
    args = parser.parse_args()
    try:
        run = simulate(args.seed, args.slip, not args.no_gyro, not args.no_beacon)
    except ValueError as exc:
        parser.error(str(exc))
    save_run(run, args.out)
    logger.info("Seed %d, slip %.3g, output %s", args.seed, args.slip, args.out)
    print(f"RMSE (m)  Odometry {run.rmse(run.odom):.5f}  EKF {run.rmse(run.ekf):.5f}")
    plt.rcParams.update(
        {
            "axes.grid": True,
            "axes.axisbelow": True,
            "grid.color": "#e2e9ef",
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.titlepad": 12,
        }
    )
    report(run, args.out)
    if args.gif:
        animate(run, args.out, False)
    if args.live:
        animate(run, args.out, True)


if __name__ == "__main__":
    main()
