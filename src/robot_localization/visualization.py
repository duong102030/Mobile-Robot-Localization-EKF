"""Export the experiment, comparison plots and an animated AGV."""

import os
import sys
from collections.abc import Callable
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.axes import Axes
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Ellipse, Patch, Polygon, Rectangle
from matplotlib.transforms import Affine2D

from robot_localization.evaluation import SCALE_95, ellipse_axes, heading_error
from robot_localization.models import Array, as_array
from robot_localization.simulation import Run

INK, ORANGE, GREEN = "#141a2b", "#cf4900", "#00863c"
TRAJECTORIES = (
    ("Thực", INK, "-", 4.4),
    ("Odometry", ORANGE, "--", 2.1),
    ("EKF", GREEN, "-.", 2.4),
)
CM_PER_M = 100
MS_PER_S = 1000
GIF_FPS = 10
GIF_SPEED = 4
GIF_DPI = 90
PLAYBACK_SIZE_IN = (10.0, 7.4)
ELLIPSE_PERIOD_S = 3.0
DETAIL_TIME_FRACTION = 0.75
PATH_MARGIN_M = 0.65
ERROR_AXIS_HEADROOM = 1.15
BODY_LENGTH_M = 0.68
BODY_WIDTH_M = 0.42
WHEEL_WIDTH_M = 0.10


def confidence(ax: Axes, run: Run, k: int, scale: float, color: str) -> None:
    """Draw the position ellipse in meters at zero-based sample k."""
    if not 0 <= k < len(run.time):
        raise IndexError("Ellipse sample must be within the recorded time range.")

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
    """Pair each line with its (n, 3) pose history in meters and radians."""
    _validate_paths(run)
    ax.set(aspect="equal", xlabel="x (m)", ylabel="y (m)")
    paths = (run.truth, run.odom, run.ekf)
    points = np.vstack(paths)
    ax.set_xlim(points[:, 0].min() - PATH_MARGIN_M, points[:, 0].max() + PATH_MARGIN_M)
    ax.set_ylim(points[:, 1].min() - PATH_MARGIN_M, points[:, 1].max() + PATH_MARGIN_M)

    # A wider solid trace remains visible beneath overlapping estimates.
    lines = [
        ax.plot([], [], style, color=color, label=name, lw=width)[0]
        for name, color, style, width in TRAJECTORIES
    ]
    ax.legend(loc="upper center", ncol=3, frameon=False, handlelength=3)
    return list(zip(lines, paths, strict=True))


def _validate_paths(run: Run) -> None:
    """Require synchronized finite poses sampled from zero at the configured rate."""
    count = run.time.size
    time_s = as_array(run.time, (count,))
    if count < 2 or not np.allclose(
        time_s, np.arange(count) * run.config.dt_s, rtol=1e-10, atol=1e-12
    ):
        raise ValueError(
            "Expected timestamps from zero at the configured sample period."
        )

    for path in (run.truth, run.odom, run.ekf):
        as_array(path, (count, 3))


def report(run: Run, out: Path) -> None:
    """Write trajectory, uncertainty and error panels to comparison.png."""
    fig = Figure(figsize=(12, 8), layout="constrained")
    grid = fig.add_gridspec(2, 3, height_ratios=[2, 1])
    ax = fig.add_subplot(grid[0, :2])
    zoom = fig.add_subplot(grid[0, 2], aspect="equal")
    errors = fig.add_subplot(grid[1, :])
    paths = setup(ax, run)
    duration = run.time[-1]
    ax.set_title(f"Quỹ đạo AGV  /  {duration:g} giây", loc="left", weight="bold")
    for line, path in paths:
        line.set_data(*path[:, :2].T)
    ax.scatter(run.sensors[:, 3], run.sensors[:, 4], s=10, color="#929aaa", zorder=1)
    interval = max(1, round(ELLIPSE_PERIOD_S / run.config.dt_s))
    for index in range(interval, len(run.time), interval):
        confidence(ax, run, index, SCALE_95, GREEN)

    _plot_uncertainty_detail(zoom, run)
    _plot_position_error(errors, run)
    fig.savefig(out / "comparison.png", dpi=160)


def _plot_uncertainty_detail(zoom: Axes, run: Run) -> None:
    """Compare the two ellipse scales in centimeters relative to the EKF."""
    k = round(DETAIL_TIME_FRACTION * (len(run.time) - 1))
    x, y = run.ekf[k, :2]
    zoom.set(
        title=f"Tại {run.time[k]:g} s  /  độ lệch so với EKF (cm)",
        xlabel="Δx (cm)",
        ylabel="Δy (cm)",
    )
    for scale, color, label in [(2, GREEN, "2σ"), (SCALE_95, "#914699", "95%")]:
        confidence(zoom, run, k, scale, color)
        zoom.patches[-1].set_label(label)
    zoom.scatter(x, y, c=GREEN)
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
    zoom.xaxis.set_major_formatter(lambda a, _: f"{CM_PER_M * (a - x):.1f}")
    zoom.yaxis.set_major_formatter(lambda b, _: f"{CM_PER_M * (b - y):.1f}")
    zoom.legend(ncol=3, fontsize=8, loc="upper center")


def _plot_position_error(errors: Axes, run: Run) -> None:
    """Plot both position error histories and their RMSE in meters."""
    for path, (label, color, style, _) in zip(
        (run.odom, run.ekf), TRAJECTORIES[1:], strict=True
    ):
        errors.plot(
            run.time,
            run.error(path),
            style,
            color=color,
            label=f"{label}   RMSE {run.rmse(path):.3f} m",
        )
    errors.set(
        xlabel="Thời gian (s)", ylabel="Sai số vị trí (m)", xlim=(0, run.time[-1])
    )
    errors.legend(loc="upper left", ncol=2)


def _create_error_chart(
    ax: Axes, time_s: Array, values: tuple[Array, Array], title: str, unit: str
) -> Callable[[int], None]:
    """Plot two nonnegative (n,) errors in display units against (n,) seconds."""

    # Fixed limits keep the scale stable during playback, even at zero error.
    upper = max(
        1.0, ERROR_AXIS_HEADROOM * max(float(series.max()) for series in values)
    )
    ax.set(xlim=(0, time_s[-1]), ylim=(0, upper), xlabel="Thời gian (s)")
    ax.set_title(f"{title} ({unit})", loc="left", fontsize=11, weight="bold", pad=30)
    cursor = ax.axvline(0, color="#8794a6", lw=1)

    lines = []
    for offset, (label, color, style, _) in zip(
        (0.0, 0.55), TRAJECTORIES[1:], strict=True
    ):
        line = ax.plot(
            [],
            [],
            style,
            color=color,
            lw=1.9,
            marker="o",
            markersize=5,
            markevery=[-1],
            clip_on=False,
        )[0]
        readout = ax.text(
            offset,
            1.05,
            "",
            transform=ax.transAxes,
            color=color,
            weight="bold",
            fontsize=10,
        )
        lines.append((line, readout, label))

    def update(index: int) -> None:
        """Reveal only samples through the current robot pose."""
        cursor.set_xdata([time_s[index]] * 2)
        for (line, readout, label), series in zip(lines, values, strict=True):
            line.set_data(time_s[: index + 1], series[: index + 1])
            readout.set_text(f"{label}  {series[index]:.1f} {unit}")

    return update


def _draw_robot(ax: Axes, run: Run) -> list[Patch]:
    """Draw the robot in body coordinates centered on the axle, in meters."""
    radius = run.config.robot.radius_m
    track = run.config.robot.track_m
    body: list[Patch] = [
        Rectangle(
            (-BODY_LENGTH_M / 2, -BODY_WIDTH_M / 2), BODY_LENGTH_M, BODY_WIDTH_M, fc=INK
        ),
        Polygon([(0.26, 0), (-0.1, 0.14), (-0.03, 0), (-0.1, -0.14)], fc="white"),
    ]
    for side in (-1, 1):
        body.append(
            Rectangle(
                (-radius, side * track / 2 - WHEEL_WIDTH_M / 2),
                2 * radius,
                WHEEL_WIDTH_M,
                fc="#475b72",
            )
        )
    for part in body:
        part.set_zorder(5)
        ax.add_patch(part)
    return body


def _create_playback(fig: Figure, run: Run) -> Callable[[int], None]:
    """Create the synchronized display and its zero-based sample callback."""
    grid = fig.add_gridspec(2, 2, height_ratios=(2.55, 1), hspace=0.55, wspace=0.22)
    fig.subplots_adjust(left=0.075, right=0.97, top=0.93, bottom=0.085)
    ax = fig.add_subplot(grid[0, :])
    paths = setup(ax, run)
    ax.plot(*run.truth[:, :2].T, ":", color="#a2b2c4", zorder=0)
    body = _draw_robot(ax, run)
    title = ax.set_title("", loc="left", weight="bold")
    update_position = _create_error_chart(
        fig.add_subplot(grid[1, 0]),
        run.time,
        (run.error(run.odom) * CM_PER_M, run.error(run.ekf) * CM_PER_M),
        "Sai số vị trí",
        "cm",
    )

    # Wrap before taking the magnitude to avoid spikes at the yaw boundary.
    update_heading = _create_error_chart(
        fig.add_subplot(grid[1, 1]),
        run.time,
        (
            np.abs(np.degrees(heading_error(run.odom, run.truth))),
            np.abs(np.degrees(heading_error(run.ekf, run.truth))),
        ),
        "Sai số góc hướng",
        "°",
    )

    def frame(k: int) -> None:
        """Use one sample index for paths, robot pose and both error panels."""
        for line, path in paths:
            line.set_data(*path[: k + 1, :2].T)

        x, y, theta = run.truth[k]
        transform = Affine2D().rotate(theta).translate(x, y) + ax.transData
        for part in body:
            part.set_transform(transform)
        title.set_text(
            f"AGV   /   {run.time[k]:05.2f} s      x {x:+.2f} m "
            f"    y {y:+.2f} m     θ {np.degrees(theta):+.0f}°"
        )
        update_position(k)
        update_heading(k)

    return frame


def _select_gif_indices(run: Run) -> list[int]:
    """Sample the nearest recorded poses at the target GIF speed, including both ends."""
    last = len(run.time) - 1

    # Spread rounding across the run instead of accumulating stride error.
    intervals = max(1, round(run.time[-1] * GIF_FPS / GIF_SPEED))
    return np.rint(np.linspace(0, last, intervals + 1)).astype(int).tolist()


def _configure_tk_libraries(base_prefix: Path) -> None:
    """Locate matching Tcl/Tk scripts in the Windows Python installation."""
    import tkinter

    # A virtual environment may omit the base interpreter's script paths.
    for name, version, script in (
        ("tcl", tkinter.TclVersion, "init.tcl"),
        ("tk", tkinter.TkVersion, "tk.tcl"),
    ):
        directory = base_prefix / "tcl" / f"{name}{version}"
        if (directory / script).is_file():
            os.environ.setdefault(f"{name.upper()}_LIBRARY", str(directory))


def animate(run: Run, out: Path, live: bool) -> None:
    """Play a run interactively or save robot.gif to an existing directory.

    Live playback requests the simulation sample interval. GIF playback
    targets fourfold speed with timestamps rounded to recorded samples.
    """
    if live:
        if sys.platform == "win32" and plt.get_backend().lower().startswith("tk"):
            _configure_tk_libraries(Path(sys.base_prefix))
        fig = plt.figure(figsize=PLAYBACK_SIZE_IN)
    else:
        # Render GIF frames without initializing the desktop backend.
        fig = Figure(figsize=PLAYBACK_SIZE_IN)
        FigureCanvasAgg(fig)

    try:
        frame = _create_playback(fig, run)
        frames = range(len(run.time)) if live else _select_gif_indices(run)
        animation = FuncAnimation(
            fig, frame, frames=frames, interval=MS_PER_S * run.config.dt_s, repeat=True
        )
        if live:
            plt.show()
        else:
            animation.save(
                out / "robot.gif", writer=PillowWriter(fps=GIF_FPS), dpi=GIF_DPI
            )
    finally:
        if live:
            plt.close(fig)
