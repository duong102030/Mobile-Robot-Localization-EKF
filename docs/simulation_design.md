# From the Figure Eight to Sensor Readings

The simulator answers two different questions. Given a path, how fast should
the robot drive and turn? Given that motion, what would each sensor report?
The [filter](ekf_design.md) works in the opposite direction, starting with
the readings and estimating the pose.

## 1. Time and coordinate frames

The robot origin is halfway between the wheels. Body x points forward and
body y points left. World x and y stay fixed as the robot turns. Heading
$\theta$ is measured counterclockwise from world x in radians (rad).

$$
\begin{aligned}
t_k &= k\,\Delta t \\[5pt]
f_s &= \frac{1}{\Delta t} \\[5pt]
N &= 1 + \frac{T}{\Delta t}
\end{aligned}
$$

| Symbol | Meaning | Unit and default |
| --- | --- | --- |
| $k$ | Sample index starting at zero | Integer, 0 to 1,200 |
| $t_k$ | End time of interval $k$ for $k>0$ | s |
| $\Delta t$ | Time between two poses, `dt_s` | 0.05 s |
| $T$ | Time for one complete figure eight | 60 s |
| $f_s$ | Encoder and gyroscope sampling frequency | 20 Hz |
| $N$ | Number of poses including the start | 1,201 samples |

There are 1,200 moves but 1,201 poses. At each move the simulator uses
the command at $t_k-\Delta t/2$. The beacon reports the position at $t_k$
every $1/0.05=20$ moves. The first reading arrives at 1 s. Both the
duration and beacon period must be integer multiples of the step.

## 2. From a path to forward speed and turn rate

### Original path

One horizontal oscillation and two vertical oscillations produce two loops.

$$
\begin{aligned}
\phi(t) &= \frac{2\pi t}{T} \\[5pt]
x_r(t) &= A_x\sin\phi \\[5pt]
y_r(t) &= A_y\sin(2\phi)
\end{aligned}
$$

| Symbol | Meaning | Unit and default |
| --- | --- | --- |
| $t$ | Elapsed time | s |
| $\phi$ | Phase along the path, distinct from robot heading | rad |
| $A_x,A_y$ | Maximum horizontal and vertical displacement | 5 m, 2 m |
| $x_r,y_r$ | Reference coordinates in the world | m |

At 0, 15, 30, 45 and 60 s the reference passes through $(0,0)$,
$(5,0)$, $(0,0)$, $(-5,0)$ and $(0,0)$ m. The robot crosses the origin
with different headings at 0 and 30 s.

### Differentiate the path

A dot means a derivative with respect to time. A prime means a derivative
with respect to phase. For example, the chain rule gives
$\dot y_r=A_y\cos(2\phi)\cdot2\dot\phi$. With $q=\dot\phi=2\pi/T$,

$$
\begin{aligned}
x'_r &= A_x\cos\phi, & y'_r &= 2A_y\cos(2\phi),\\
x''_r &= -A_x\sin\phi, & y''_r &= -4A_y\sin(2\phi),\\
\dot x_r &= qx'_r, & \dot y_r &= qy'_r,\\
\ddot x_r &= q^2x''_r, & \ddot y_r &= q^2y''_r.
\end{aligned}
$$

Here $q$ is the phase rate in rad/s. First and second phase derivatives
have units m/rad and m/rad². The time derivatives are velocity components
in m/s and acceleration components in m/s².

### Convert world velocity to body motion

The forward speed is the length of the velocity vector. Its direction is
the tangent heading. The two-argument arctangent preserves the quadrant.

$$
\begin{aligned}
v &= \sqrt{\dot x_r^2+\dot y_r^2} \\[5pt]
&= q\sqrt{(x^\prime_r)^2+(y^\prime_r)^2} \\[5pt]
\theta_r &= \operatorname{atan2}(\dot y_r,\dot x_r)
\end{aligned}
$$

Differentiate the tangent direction using
$d\theta_r=(\dot x_r\,d\dot y_r-\dot y_r\,d\dot x_r)/v^2$.
Substituting the derivatives above cancels two powers of $q$.

$$
\begin{aligned}
\omega &= \frac{d\theta_r}{dt} \\[5pt]
&= \frac{\dot x_r\ddot y_r-\dot y_r\ddot x_r}{\dot x_r^2+\dot y_r^2} \\[5pt]
&= q\,\frac{x^\prime_r y^{\prime\prime}_r-y^\prime_r x^{\prime\prime}_r}{(x^\prime_r)^2+(y^\prime_r)^2}
\end{aligned}
$$

| Symbol | Physical interpretation | Unit |
| --- | --- | --- |
| $v$ | Speed of the axle midpoint along the tangent | m/s |
| $\theta_r$ | Desired direction of travel | rad |
| $\omega$ | Body yaw rate, positive for a left turn | rad/s |

At $t=0$, the phase derivatives are 5 and 4 m/rad. The robot starts at
$\operatorname{atan2}(4,5)\approx0.67474$ rad with reference speed
$(2\pi/60)\sqrt{41}\approx0.67053$ m/s and zero yaw rate.
This is an instantaneous reference value. The first simulated move uses
the command at 0.025 s.

In [models.py](../src/robot_localization/models.py), `reference` uses
`dx` and `dy` for phase derivatives. In `motion` the same local names
denote **displacements in meters**. The simulator integrates the commands
with the [midpoint equation](ekf_design.md#4-predict-the-pose), so small
differences from the analytical path are expected.

## 3. From the axle to the wheels

A point at distance $d$ from a rotation center travels an arc
$\ell=d\,\Delta\theta$ in meters for an angle $\Delta\theta$ in radians.
Dividing by elapsed time gives tangential speed $d\omega$.
Each wheel is $L/2$ from the midpoint, on opposite sides.

$$
\boxed{\begin{aligned}
v_L &= v-\frac{L}{2}\omega \\[5pt]
v_R &= v+\frac{L}{2}\omega
\end{aligned}}
$$

| Symbol | Meaning | Unit and default |
| --- | --- | --- |
| $L$ | Distance between wheel centers across the axle | 0.48 m |
| $r$ | Radius of either wheel | 0.09 m |
| $v_L,v_R$ | Ideal left and right linear speeds | m/s |
| $\dot\alpha_L,\dot\alpha_R$ | Wheel rotation rates about their axles | rad/s |

For $v=0.60$ m/s and $\omega=0.50$ rad/s, the offset is
$0.48\times0.50/2=0.12$ m/s. The left wheel travels at 0.48 m/s and
the right at 0.72 m/s. The faster right wheel turns the robot left.

## 4. From wheel motion to measurements

### Encoders

For wheel $i$ (left or right), rolling through angle $\alpha_i$ rad
covers $\ell_i=r\alpha_i$ m. Differentiating gives $v_i=r\dot\alpha_i$.
The simulator applies fractional error before reporting the wheel rate.

$$
\begin{aligned}
\dot\alpha_i &= \frac{v_i}{r} \\[5pt]
z_i &= \frac{v_i}{r}(1+\epsilon_i) \\[5pt]
\epsilon_i &\sim \mathcal N(0,\sigma_s^2)
\end{aligned}
$$

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $z_i$ | Measured encoder rate | rad/s |
| $\epsilon_i$ | Random fractional error for this wheel and step | Dimensionless |
| $\sigma_s$ | Standard deviation of fractional error | 0.05, dimensionless |

$\mathcal N(\mu,\sigma^2)$ denotes a Gaussian distribution with mean
$\mu$ and variance $\sigma^2$. A wheel at 0.72 m/s ideally reports
$0.72/0.09=8$ rad/s. A draw of $-0.05$ gives $8(1-0.05)=7.6$ rad/s.
The 5% parameter describes the spread. Individual draws can exceed 5%.

### Gyroscope and beacon

$$
\begin{aligned}
z_g &= \omega+n_g \\[5pt]
\mathbf z_b &= \begin{bmatrix}x\\y\end{bmatrix}+\mathbf n_b
\end{aligned}
$$

| Symbol | Meaning | Unit and noise level |
| --- | --- | --- |
| $z_g$ | Gyroscope measurement of body yaw rate | rad/s |
| $n_g$ | Zero-mean gyro error | Standard deviation $\sigma_g=0.025$ rad/s |
| $x,y$ | Actual integrated position at the end of the step | m |
| $\mathbf z_b$ | Two absolute position readings | m per axis |
| $\mathbf n_b$ | Independent zero-mean position errors | Standard deviation $\sigma_b=0.15$ m per axis |

[Sensor sampling](../src/robot_localization/sensors.py) draws two wheel
errors, one gyro error and, when due, two beacon errors from the seeded
generator. All errors are independent across channels and steps. Disabling
fusion preserves the draws. The model excludes sustained sliding, sensor
bias and motor dynamics.

## 5. Read a recorded run

The comma-separated values (CSV) file starts with the initial pose.
The settings in `config.json` describe the experiment.

| Columns in `run.csv` | Meaning | Units |
| --- | --- | --- |
| `t` | Time | s |
| `x,y,theta` | Ground truth | m, m, rad |
| `ox,oy,otheta` | Encoder-only odometry | m, m, rad |
| `ex,ey,etheta` | Filtered pose | m, m, rad |
| `left,right,gyro` | Wheel rates and body yaw rate | rad/s |
| `bx,by` | Absolute position | m, m |
| `Pxx` through `Ptt` | Pose covariance in row-major order, t denotes heading here | m², m·rad or rad² |

Missing sensor values are recorded as `NaN`. The CSV uses nine significant
digits. Continue with [the filter equations](ekf_design.md) to interpret
the difference between the three trajectories.

## Reference

Siegwart, Nourbakhsh and Scaramuzza. *Introduction to Autonomous Mobile
Robots*. 2nd edition, MIT Press, 2011, Chapter 3.
