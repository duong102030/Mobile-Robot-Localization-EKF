"""Persist reproducible experiment records."""

import json
from dataclasses import asdict
from pathlib import Path

import numpy as np

from robot_localization.simulation import Run


def save_run(run: Run, out: Path) -> None:
    """Write aligned CSV samples and a JSON sidecar in the output directory."""
    out.mkdir(exist_ok=True, parents=True)
    metadata = asdict(run.config)
    metadata.update(
        trajectory="figure-eight",
        slip_model="independent Gaussian fractional standard deviation per wheel and step",
        sample_hz=1 / run.config.dt_s,
        beacon_hz=1 / run.config.beacon_period_s,
    )
    (out / "config.json").write_text(
        json.dumps(metadata, indent=2) + "\n", encoding="utf-8"
    )
    np.savetxt(
        out / "run.csv",
        np.column_stack(
            (
                run.time,
                run.truth,
                run.odom,
                run.ekf,
                run.sensors,
                run.covariance.reshape(len(run.time), 9),
            )
        ),
        delimiter=",",
        comments="",
        fmt="%.9g",
        header="t,x,y,theta,ox,oy,otheta,ex,ey,etheta,left,right,gyro,bx,by,"
        "Pxx,Pxy,Pxt,Pyx,Pyy,Pyt,Ptx,Pty,Ptt",
    )
