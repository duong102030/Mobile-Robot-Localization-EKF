"""Export the experiment, comparison plots and an animated AGV."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.axes import Axes
from matplotlib.lines import Line2D
from matplotlib.patches import Ellipse, Patch, Polygon, Rectangle
from matplotlib.transforms import Affine2D

from robot_localization.evaluation import SCALE_95, ellipse_axes
from robot_localization.models import Array
from robot_localization.simulation import Run

INK, ORANGE, BLUE = "#192e42", "#cc501b", "#007a96"
COLORS = (INK, ORANGE, BLUE)


def confidence(ax: Axes, run: Run, k: int, scale: float, color: str) -> None:
    """Add a scaled position ellipse at sample k."""
    major, minor, angle = ellipse_axes(run.covariance[k, :2, :2], scale)
    ax.add_patch(
        Ellipse(
            tuple(run.ekf[k, :2]),
            2 * major,
            2 * minor,
            angle=np.degrees(angle),
            fill=False,
            edgecolor=color,
            lw=1.3,
        )
    )


def setup(ax: Axes, run: Run) -> list[tuple[Line2D, Array]]:
    """Create aligned trajectory artists with equal world scales."""
    ax.set(aspect="equal", xlabel="x (m)", ylabel="y (m)")
    paths = (run.truth, run.odom, run.ekf)
    points = np.vstack(paths)
    ax.set_xlim(points[:, 0].min() - 0.65, points[:, 0].max() + 0.65)
    ax.set_ylim(points[:, 1].min() - 0.65, points[:, 1].max() + 0.65)
    lines = [
        ax.plot([], [], style, color=color, label=name, lw=2)[0]
        for color, style, name in zip(
            COLORS, ("-", "--", "-"), ("Thực", "Odometry", "EKF"), strict=True
        )
    ]
    ax.legend(loc="upper center", ncol=3, frameon=False)
    return list(zip(lines, paths, strict=True))


def report(run: Run, out: Path) -> None:
    """Write trajectory, uncertainty and error panels to comparison.png."""
    duration = run.time[-1]
    fig = plt.figure(figsize=(12, 8), layout="constrained")
    grid = fig.add_gridspec(2, 3, height_ratios=[2, 1])
    ax = fig.add_subplot(grid[0, :2])
    zoom = fig.add_subplot(grid[0, 2], aspect="equal")
    errors = fig.add_subplot(grid[1, :])
    ax.set_title(f"Quỹ đạo AGV  /  {duration:g} giây", loc="left", weight="bold")
    for line, path in setup(ax, run):
        line.set_data(*path[:, :2].T)
    ax.scatter(run.sensors[:, 3], run.sensors[:, 4], s=10, color="#929aaa", zorder=1)
    for k in range(
        max(1, round(3 / run.config.dt_s)),
        len(run.time),
        max(1, round(3 / run.config.dt_s)),
    ):
        confidence(ax, run, k, SCALE_95, BLUE)
    k = round(0.75 * (len(run.time) - 1))
    x, y = run.ekf[k, :2]
    zoom.set(
        title=f"Tại {run.time[k]:g} s  /  độ lệch so với EKF (cm)",
        xlabel="Δx (cm)",
        ylabel="Δy (cm)",
    )
    for scale, color, label in [(2, BLUE, "2σ"), (SCALE_95, "#914699", "95%")]:
        confidence(zoom, run, k, scale, color)
        zoom.patches[-1].set_label(label)
    zoom.scatter(x, y, c=BLUE)
    zoom.scatter(*run.truth[k, :2], marker="x", color=INK, label="Thực")
    span = max(
        0.04,
        3.8 * np.sqrt(np.trace(run.covariance[k, :2, :2])),
        1.5 * run.error(run.ekf)[k],
    )
    zoom.set(xlim=(x - span, x + span), ylim=(y - span, y + span))
    ticks = np.linspace(-span * 0.8, span * 0.8, 5)
    zoom.set_xticks(x + ticks)
    zoom.set_yticks(y + ticks)
    zoom.xaxis.set_major_formatter(lambda a, _: f"{100 * (a - x):.1f}")
    zoom.yaxis.set_major_formatter(lambda b, _: f"{100 * (b - y):.1f}")
    zoom.legend(ncol=3, fontsize=8, loc="upper center")
    for path, color, label in [(run.odom, ORANGE, "Odometry"), (run.ekf, BLUE, "EKF")]:
        errors.plot(
            run.time,
            run.error(path),
            color=color,
            label=f"{label}   RMSE {run.rmse(path):.3f} m",
        )
    errors.set(xlabel="Thời gian (s)", ylabel="Sai số vị trí (m)", xlim=(0, duration))
    errors.legend(loc="upper left", ncol=2)
    fig.savefig(out / "comparison.png", dpi=160)
    plt.close(fig)


def animate(run: Run, out: Path, live: bool) -> None:
    """Display the run or write a fourfold speed GIF at default timing."""
    radius = run.config.robot.radius_m
    track = run.config.robot.track_m
    fig = plt.figure(figsize=(9, 5.6))
    ax = fig.add_subplot()
    paths = setup(ax, run)
    ax.plot(*run.truth[:, :2].T, ":", color="#a2b2c4", zorder=0)
    body: list[Patch] = [
        Rectangle((-0.34, -0.21), 0.68, 0.42, fc=INK),
        Polygon([(0.26, 0), (-0.1, 0.14), (-0.03, 0), (-0.1, -0.14)], fc="white"),
    ]
    for side in (-1, 1):
        body.append(
            Rectangle((-radius, side * track / 2 - 0.05), 2 * radius, 0.1, fc="#475b72")
        )
    for part in body:
        part.set_zorder(5)
        ax.add_patch(part)
    title = ax.set_title("", loc="left", weight="bold")
    status = fig.text(0.5, 0.035, "", ha="center", color=INK)
    fig.subplots_adjust(left=0.09, right=0.98, top=0.93, bottom=0.15)
    odom_err, ekf_err = run.error(run.odom), run.error(run.ekf)

    def frame(k: int) -> None:
        for line, path in paths:
            line.set_data(*path[: k + 1, :2].T)
        x, y, theta = run.truth[k]
        for part in body:
            part.set_transform(Affine2D().rotate(theta).translate(x, y) + ax.transData)
        title.set_text(
            f"AGV   /   {run.time[k]:05.2f} s      x {x:+.2f} m "
            f"    y {y:+.2f} m     θ {np.degrees(theta):+.0f}°"
        )
        status.set_text(
            f"Sai số vị trí      Odometry  {100 * odom_err[k]:.1f} cm "
            f"       EKF  {100 * ekf_err[k]:.1f} cm"
        )

    stride = 1 if live else 8
    animation = FuncAnimation(
        fig,
        frame,
        frames=range(0, len(run.time), stride),
        interval=1000 * run.config.dt_s,
        repeat=True,
    )
    if live:
        plt.show()
    else:
        animation.save(out / "robot.gif", writer=PillowWriter(fps=10), dpi=90)
    plt.close(fig)
