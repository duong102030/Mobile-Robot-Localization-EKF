# Simulation Design

## Frames and timing

World coordinates are in meters. The body origin is the axle midpoint,
with forward x and left y. Positive yaw is counterclockwise from world x,
wrapped to [-π, π). Wheel order is left then right. Wheel radius is 0.09 m
and track width is 0.48 m.

For phase s = 2πt/T the reference coordinates are x = 5 sin(s) m and
y = 2 sin(2s) m. The forward speed is the norm of the time derivative.
Yaw rate is the derivative of the tangent angle. The simulation integrates
midpoint commands over T = 60 s in 0.05 s steps. The exact initial pose is
(0 m, 0 m, atan2(4, 5) rad). Duration and beacon period must be integer
multiples of the integration step.

## Measurements

| Channel | Rate | Independent Gaussian error per sample |
| --- | ---: | --- |
| Wheel encoders | 20 Hz | Fractional standard deviation 0.05 per wheel |
| Gyroscope | 20 Hz | Standard deviation 0.025 rad/s |
| Absolute position beacon | 1 Hz | Standard deviation 0.15 m per axis |

For forward speed v, yaw rate ω and track L, left and right linear speeds
are v − Lω/2 and v + Lω/2. Each encoder returns its speed multiplied by
(1 + ε) and divided by wheel radius. Errors are zero mean. The 5% value is
a standard deviation with unbounded Gaussian tails. This models encoder
disagreement with actual travel. Sustained sliding, sensor biases and
actuator dynamics are excluded.

Each interval draws two wheel errors, one gyro error and, when due, two
beacon errors from the same seeded generator. Disabling fusion leaves this
sequence unchanged. The first beacon arrives at 1 s.

## Output schema

The default CSV contains 1,201 rows plus a header. Time is the interval end
in seconds. The first row stores initialization. The next nine columns are
truth, odometry and filtered poses (x in m, y in m, heading in rad).
The next five columns record wheel rates and gyro in rad/s followed by
beacon x and y in m. NaN denotes missing observations. The final nine
columns are the row-major pose covariance. The JSON sidecar records inputs
for replay. CSV values use nine significant digits.
