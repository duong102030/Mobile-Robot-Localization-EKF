"""Export the experiment, comparison plots and an animated AGV."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.patches import Ellipse, Polygon, Rectangle
from matplotlib.transforms import Affine2D

from localization import DT, TRACK, RADIUS, simulate

INK, ORANGE, BLUE = '#192e42', '#cc501b', '#007a96'
COLORS = (INK, ORANGE, BLUE)


def confidence(ax, run, k, scale, color):
    values, vectors = np.linalg.eigh(run.covariance[k, :2, :2])
    angle = np.degrees(np.arctan2(*vectors[::-1, 1]))
    height, width = 2 * scale * np.sqrt(np.maximum(values, 0))
    ax.add_patch(Ellipse(run.ekf[k, :2], width, height, angle=angle,
                         fill=False, edgecolor=color, lw=1.3))


def setup(ax, run):
    ax.set(aspect='equal', xlabel='x (m)', ylabel='y (m)')
    paths = (run.truth, run.odom, run.ekf)
    points = np.vstack(paths)
    ax.set_xlim(points[:, 0].min() - .65, points[:, 0].max() + .65)
    ax.set_ylim(points[:, 1].min() - .65, points[:, 1].max() + .65)
    lines = [ax.plot([], [], style, color=color, label=name, lw=2)[0]
             for color, style, name in zip(COLORS, ('-', '--', '-'),
                                            ('Thực', 'Odometry', 'EKF'))]
    ax.legend(loc='upper center', ncol=3, frameon=False)
    return list(zip(lines, paths))


def report(run, out):
    fig = plt.figure(figsize=(12, 8), layout='constrained')
    grid = fig.add_gridspec(2, 3, height_ratios=[2, 1])
    ax = fig.add_subplot(grid[0, :2])
    zoom = fig.add_subplot(grid[0, 2], aspect='equal')
    errors = fig.add_subplot(grid[1, :])
    ax.set_title('Quỹ đạo AGV  /  60 giây', loc='left', weight='bold')
    for line, path in setup(ax, run):
        line.set_data(*path[:, :2].T)
    ax.scatter(*run.sensors[:, 3:].T, s=10, color='#929aaa', zorder=1)
    for k in range(round(3 / DT), len(run.time), round(3 / DT)):
        confidence(ax, run, k, np.sqrt(5.991), BLUE)
    k = round(45 / DT)
    x, y = run.ekf[k, :2]
    zoom.set(title='Tại 45 s  /  độ lệch so với EKF (cm)', xlabel='Δx (cm)', ylabel='Δy (cm)')
    for scale, color, label in [(2, BLUE, '2σ'), (np.sqrt(5.991), '#914699', '95%')]:
        confidence(zoom, run, k, scale, color)
        zoom.patches[-1].set_label(label)
    zoom.scatter(x, y, c=BLUE)
    zoom.scatter(*run.truth[k, :2], marker='x', color=INK, label='Thực')
    span = max(.04, 3.8 * np.sqrt(np.trace(run.covariance[k, :2, :2])), 1.5 * run.error(run.ekf)[k])
    zoom.set(xlim=(x-span, x+span), ylim=(y-span, y+span))
    ticks = np.linspace(-span * .8, span * .8, 5)
    zoom.set_xticks(x + ticks)
    zoom.set_yticks(y + ticks)
    zoom.xaxis.set_major_formatter(lambda a, _: f'{100*(a-x):.1f}')
    zoom.yaxis.set_major_formatter(lambda b, _: f'{100*(b-y):.1f}')
    zoom.legend(ncol=3, fontsize=8, loc='upper center')
    for path, color, label in [(run.odom, ORANGE, 'Odometry'), (run.ekf, BLUE, 'EKF')]:
        errors.plot(run.time, run.error(path), color=color,
                    label=f'{label}   RMSE {run.rmse(path):.3f} m')
    errors.set(xlabel='Thời gian (s)', ylabel='Sai số vị trí (m)', xlim=(0, 60))
    errors.legend(loc='upper left', ncol=2)
    fig.savefig(out / 'comparison.png', dpi=160)
    plt.close(fig)


def animate(run, out, live):
    fig, ax = plt.subplots(figsize=(9, 5.6))
    paths = setup(ax, run)
    ax.plot(*run.truth[:, :2].T, ':', color='#a2b2c4', zorder=0)
    body = [Rectangle((-.34, -.21), .68, .42, fc=INK),
            Polygon([(.26, 0), (-.1, .14), (-.03, 0), (-.1, -.14)], fc='white')]
    for side in (-1, 1):
        body.append(Rectangle((-RADIUS, side * TRACK / 2 - .05),
                              2 * RADIUS, .1, fc='#475b72'))
    for part in body:
        part.set_zorder(5)
        ax.add_patch(part)
    title = ax.set_title('', loc='left', weight='bold')
    status = fig.text(.5, .035, '', ha='center', color=INK)
    fig.subplots_adjust(left=.09, right=.98, top=.93, bottom=.15)
    odom_err, ekf_err = run.error(run.odom), run.error(run.ekf)

    def frame(k):
        for line, path in paths:
            line.set_data(*path[:k+1, :2].T)
        x, y, theta = run.truth[k]
        for part in body:
            part.set_transform(Affine2D().rotate(theta).translate(x, y) + ax.transData)
        title.set_text(f'AGV   /   {run.time[k]:05.2f} s      x {x:+.2f} m     y {y:+.2f} m     θ {np.degrees(theta):+.0f}°')
        status.set_text(f'Sai số vị trí      Odometry  {100*odom_err[k]:.1f} cm        EKF  {100*ekf_err[k]:.1f} cm')

    stride = 1 if live else 8
    animation = FuncAnimation(fig, frame, frames=range(0, len(run.time), stride),
                              interval=1000*DT, repeat=True)
    if live:
        plt.show()
    else:
        animation.save(out / 'robot.gif', writer=PillowWriter(fps=10), dpi=90)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--seed', type=int, default=8)
    parser.add_argument('--slip', type=float, default=.05)
    parser.add_argument('--out', type=Path, default=Path('outputs'))
    parser.add_argument('--gif', action='store_true')
    parser.add_argument('--live', action='store_true')
    parser.add_argument('--no-gyro', action='store_true')
    parser.add_argument('--no-beacon', action='store_true')
    args = parser.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    run = simulate(args.seed, args.slip, not args.no_gyro, not args.no_beacon)
    print(f'RMSE (m)  Odometry {run.rmse(run.odom):.5f}  EKF {run.rmse(run.ekf):.5f}')
    np.savetxt(args.out / 'run.csv', np.column_stack((run.time, run.truth, run.odom,
               run.ekf, run.sensors, run.covariance.reshape(len(run.time), 9))),
               delimiter=',', comments='', fmt='%.9g',
               header='t,x,y,theta,ox,oy,otheta,ex,ey,etheta,left,right,gyro,bx,by,'
                      'Pxx,Pxy,Pxt,Pyx,Pyy,Pyt,Ptx,Pty,Ptt')
    plt.rcParams.update({'axes.grid': True, 'axes.axisbelow': True,
                         'grid.color': '#e2e9ef', 'axes.spines.top': False,
                         'axes.spines.right': False, 'axes.titlepad': 12})
    report(run, args.out)
    if args.gif:
        animate(run, args.out, False)
    if args.live:
        animate(run, args.out, True)


if __name__ == '__main__':
    main()
