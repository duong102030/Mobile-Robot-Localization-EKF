# One Extended Kalman Filter Step by Hand

This example follows one 0.05 s interval when a beacon reading is available.
The measurements and prior are chosen for arithmetic practice. They are
independent of the default seed. The simulator starts with zero covariance,
whereas this example represents a later step with accumulated uncertainty.

Use [the equation guide](ekf_design.md) for derivations. Numbers below are
rounded for display. Keep full precision between steps.

## 1. Start with the known inputs

| Quantity | Value | Interpretation |
| --- | --- | --- |
| $\widehat{\mathbf{X}}_{k-1}^+$ | $(0,0,0)$ | Estimated x and y in m, heading in rad |
| $P_{k-1}^+$ | $\operatorname{diag}(0.01,0.01,0.04)$ | Variances in m², m² and rad² |
| $r,L$ | 0.09 m, 0.48 m | Wheel radius and separation |
| $\Delta t$ | 0.05 s | Duration of this move |
| $z_L,z_R$ | 6 rad/s each | Left and right wheel rates |
| $z_g$ | 0.04 rad/s | Gyroscope yaw rate |
| $\mathbf z_b$ | $(0.10,0.05)$ m | Measured position at the end of the move |

The previous position standard deviation is $\sqrt{0.01}=0.10$ m
on either axis. The heading standard deviation is $\sqrt{0.04}=0.20$ rad.

## 2. What do the wheels predict?

$$
\begin{aligned}
b_L=b_R &= 0.09\times6 = 0.54\,\mathrm{m/s} \\[5pt]
v_e &= \frac{0.54+0.54}{2} = 0.54\,\mathrm{m/s} \\[5pt]
\omega_e &= \frac{0.54-0.54}{0.48} = 0\,\mathrm{rad/s}
\end{aligned}
$$

The equal wheel rates imply straight motion. Encoder-only odometry would
advance $0.54\times0.05=0.027$ m along x.

Each wheel has estimated speed standard deviation $s=0.05\times0.54=0.027$ m/s. The independent wheel errors give

$$
\begin{aligned}
\operatorname{Var}(v_e) &= \frac{s^2+s^2}{4} \\[5pt]
&= 0.0003645\,(\mathrm{m/s})^2 \\[5pt]
p &= \operatorname{Var}(\omega_e) = \frac{s^2+s^2}{0.48^2} \\[5pt]
&= 0.006328125\,(\mathrm{rad/s})^2
\end{aligned}
$$

The cross-covariance is zero because the wheel variances are equal.

## 3. How much should the gyro change the prediction?

Gyro variance is $R_g=0.025^2=0.000625$ (rad/s)².
The [scalar gain](ekf_design.md#3-fuse-the-gyroscope-with-the-encoders) is

$$
g=\frac{0.006328125}{0.006328125+0.000625}\approx0.910112.
$$

The gyro receives about 91% of the weight because its rate variance
is smaller. The corrected rate and variance are

$$
\begin{aligned}
\omega_c &= 0+0.910112(0.04-0) \\[5pt]
&\approx 0.0364045\,\mathrm{rad/s} \\[5pt]
\operatorname{Var}(\omega_c) &= (1-g)^2p+g^2R_g \\[5pt]
&\approx 0.00056882\,(\mathrm{rad/s})^2
\end{aligned}
$$

The zero cross-covariance leaves $v_c=0.54$ m/s. Thus the input
covariance is $M_c\approx\operatorname{diag}(0.0003645,0.00056882)$.

## 4. Where does the robot move?

The midpoint heading $a$ projects the 0.027 m move onto world x and y.

$$
\begin{aligned}
a &= 0+0.0364045\,\frac{0.05}{2} \\[5pt]
&\approx 0.0009101\,\mathrm{rad} \\[5pt]
x^- &= 0.027\cos a \approx 0.026999989\,\mathrm{m} \\[5pt]
y^- &= 0.027\sin a \approx 0.000024573\,\mathrm{m} \\[5pt]
\theta^- &= 0.0364045\times0.05 \\[5pt]
&\approx 0.001820225\,\mathrm{rad}
\end{aligned}
$$

The end heading is twice the midpoint heading here because the initial
heading was zero. The small positive y displacement indicates a left turn.

Using $d_x=x^-$ and $d_y=y^-$ for this zero starting position in the
[Jacobians](ekf_design.md#5-predict-uncertainty-with-the-jacobians) gives

$$
P^- = F P_{k-1}^+ F^\top + G M_c G^\top
$$

$$
P^- \approx 10^{-3}
\begin{bmatrix}
10.000911 & -0.000026 & -0.000983 \\
-0.000026 & 10.029160 & 1.080019 \\
-0.000983 & 1.080019 & 40.001422
\end{bmatrix}
$$

Multiply each entry by $10^{-3}$. For example, row 2, column 3 is
$1.080019 \times 10^{-3}$ m·rad. The previous heading variance contributes
$d_x P_{\theta\theta}\approx0.027\times0.04=0.00108$ m·rad to the
y–heading covariance. A small heading error now affects lateral position.
This term explains the heading correction in the next step.

## 5. What changes when the beacon arrives?

Subtract the predicted position from the beacon reading.

$$
\begin{aligned}
\boldsymbol{\nu} &= \begin{bmatrix}0.10-0.026999989\\0.05-0.000024573\end{bmatrix}\,\mathrm{m} \\[5pt]
&\approx \begin{bmatrix}0.073000011\\0.049975427\end{bmatrix}\,\mathrm{m}
\end{aligned}
$$

The beacon variance on each axis is $0.15^2=0.0225$ m².
Add it to the diagonal of the predicted position covariance.

$$
S\approx\begin{bmatrix}
0.032500911&-0.000000026\\
-0.000000026&0.032529160
\end{bmatrix}\,\mathrm{m}^2
$$

The Kalman gain converts the position residual into a pose correction.

$$
K = P^- H_b^\top S^{-1}
$$

$$
K \approx
\begin{bmatrix}
0.307711719&-0.000000547\\
-0.000000547&0.308312916\\
-0.000030217&0.033201556
\end{bmatrix}.
$$

For a quick check, neglect the tiny off-diagonal entries of $S$.
The x gain is approximately $0.010000911/0.032500911=0.3077$.
Thus about 31% of the 7.3 cm x disagreement enters the estimate.

Each row of the gain multiplies both components of the innovation.

$$
\begin{aligned}
x^+ &= x^- + K_{11}\nu_x + K_{12}\nu_y \\[5pt]
y^+ &= y^- + K_{21}\nu_x + K_{22}\nu_y \\[5pt]
\theta^+ &= \theta^- + K_{31}\nu_x + K_{32}\nu_y
\end{aligned}
$$

$$
\boxed{\begin{aligned}
x^+ &\approx 0.049462920\,\mathrm{m} \\[5pt]
y^+ &\approx 0.015432603\,\mathrm{m} \\[5pt]
\theta^+ &\approx 0.003477281\,\mathrm{rad}
\end{aligned}}
$$

The positive y residual contributes about $0.03320\times0.04998\approx0.00166$ rad to the heading. The beacon measures only position.
The nonzero y–heading covariance supplies the link to heading.

The Joseph update gives the following diagonal entries.

| Variance | Before beacon | After beacon | Unit |
| --- | ---: | ---: | --- |
| $P_{xx}$ | 0.010000911 | 0.006923514 | m² |
| $P_{yy}$ | 0.010029160 | 0.006937041 | m² |
| $P_{\theta\theta}$ | 0.040001422 | 0.039965564 | rad² |

The x standard deviation falls from about 10.0 cm to 8.32 cm.
The next interval starts from the corrected pose and the **full** corrected
covariance, including the off-diagonal terms. No true position was supplied,
so this example cannot determine the actual localization error.

## 6. Reproduce the calculation

Run this block in Python after [installing the project](../README.md#installation).

```python
import numpy as np

from robot_localization.algorithms.ekf import estimate
from robot_localization.config import DEFAULT
from robot_localization.sensors import Sample

sample = Sample(
    wheel_rates=np.array([6.0, 6.0]),
    gyro=0.04,
    beacon=np.array([0.10, 0.05]),
)
pose, covariance = estimate(
    np.zeros(3), np.diag([0.01, 0.01, 0.04]), sample, DEFAULT
)

np.testing.assert_allclose(
    pose, [0.049462920, 0.015432603, 0.003477281], rtol=0, atol=1e-9
)
np.testing.assert_allclose(
    np.diag(covariance), [0.006923514, 0.006937041, 0.039965564],
    rtol=0, atol=1e-9,
)
print(pose)
print(covariance)
```
