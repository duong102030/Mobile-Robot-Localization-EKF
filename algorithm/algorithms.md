# Localization Algorithms

The [simulation](../src/robot_localization/simulation.py) compares wheel
odometry with an Extended Kalman Filter (EKF). Both start at the origin
with the reference tangent heading and zero initial pose error. The EKF
starts with zero covariance. Subsequent estimates use sensor readings.

## Time and frames

The world pose is $X=(x,y,\theta)^\top$ in meters and radians. Body x
points forward and body y points left. Positive yaw is counterclockwise.
Wrap heading to $[-\pi,\pi)$ after propagation and position correction.

For phase $\phi=2\pi t/T$, the reference is
$p=(A_x\sin\phi,A_y\sin(2\phi))^\top$. At each interval midpoint,
evaluate $v=\|\dot p\|$ and
$\omega=(\dot x\ddot y-\dot y\ddot x)/v^2$.
Integrate these commands to obtain ground truth. The
[trajectory derivation](../docs/simulation_design.md) explains the
difference between the continuous reference and the sampled trajectory.

## Sensor coordination

```mermaid
flowchart TD
    A[Generate one sensor sample] --> B[Advance wheel odometry]
    B --> C[Compute encoder control and covariance]
    C --> D{Gyro enabled and present?}
    D -->|Yes| E[Condition control on yaw rate]
    D -->|No| F[Predict pose and covariance]
    E --> F
    F --> G{Beacon enabled and present?}
    G -->|Yes| H[Condition pose on position]
    G -->|No| I[Record aligned estimates]
    H --> I
```

For track width $L$ and wheel radius $r$, the ideal left and right speeds
are $v_L=v-L\omega/2$ and $v_R=v+L\omega/2$. Each reported wheel rate
is $z_i=v_i(1+\epsilon_i)/r$ with independent
$\epsilon_i\sim\mathcal N(0,s^2)$. The default standard deviation is $s=0.05$.
Individual errors can exceed 5%. Slip affects encoder readings only.

Convert the readings to linear speeds $b=r[z_L,z_R]^\top$.
Odometry uses $u_e$ directly. The filter approximates wheel variances
using measured speeds and retains speed–yaw cross-covariance.

$$
A=\begin{bmatrix}1/2&1/2\\-1/L&1/L\end{bmatrix},
\quad u_e=Ab,\quad
M_e=A\,\operatorname{diag}(s^2b_L^2,s^2b_R^2)A^\top .
$$

## Linear conditioning

The [filter](../src/robot_localization/algorithms/ekf.py) applies the
same operation to two different vectors. Each measurement has independent
zero-mean Gaussian noise.

| Stage | Prior mean and covariance | Reading | Observation matrix | Noise covariance |
| --- | --- | --- | --- | --- |
| Before prediction | $u_e,M_e$ | Gyro rate in rad/s | $[0,1]$ | $\sigma_g^2$ |
| After prediction | $X^-,P^-$ | End position in m | First two rows of $I_3$ | $\sigma_b^2 I_2$ |

For prior $(m,C)$ and observation $(z,H,R)$, solve for $K$ and apply
the Joseph covariance update.

$$
S=HCH^\top+R,\qquad SK^\top=(CH^\top)^\top
$$

$$
m'=m+K(z-Hm),\quad J=I-KH,\quad C'=JCJ^\top+KRK^\top .
$$

The gyro constrains yaw rate. Correlated wheel-derived controls allow
the same reading to adjust speed. The beacon can adjust heading through
position–heading covariance. Missing or disabled readings leave the
corresponding prior unchanged.

## Midpoint prediction

Let $u=(v,\omega)^\top$ and $M$ denote the control and covariance after
optional gyro fusion. For interval $h$, set $a=\theta+\omega h/2$,
$d_x=vh\cos a$ and $d_y=vh\sin a$.

$$
X^-=\begin{bmatrix}x+d_x\\y+d_y\\\operatorname{wrap}(\theta+\omega h)\end{bmatrix},
\qquad P^-=FPF^\top+GMG^\top
$$

$$
F=\begin{bmatrix}1&0&-d_y\\0&1&d_x\\0&0&1\end{bmatrix},
\qquad G=h\begin{bmatrix}\cos a&-d_y/2\\\sin a&d_x/2\\0&1\end{bmatrix}.
$$

Prediction assumes independent prior and input errors. Prediction and
correction symmetrize their covariance outputs. Consistent exact readings
of deterministic predictions are skipped. Contradictions raise `ValueError`.
A singular solve raises `numpy.linalg.LinAlgError`.

## Evaluation

Position root mean square error is
$\sqrt{\sum_k[(\hat x_k-x_k)^2+(\hat y_k-y_k)^2]/N}$ including the start.
Heading error is $\operatorname{wrap}(\hat\theta_k-\theta_k)$.
For position covariance eigenvalues $\lambda_i$, ellipse radii are
$c\sqrt{\lambda_i}$. Under a calibrated full-rank planar Gaussian,
$c=2$ covers about 86.5% and $c=\sqrt{5.991}$ covers about 95%.

See the [full derivation and references](../docs/ekf_design.md),
[numerical example](../docs/worked_example.md) and
[paired experiment](../docs/test_plan.md#paired-experiment).
