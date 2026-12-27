# Extended Kalman Filter Derivation

The Extended Kalman Filter (EKF) estimates planar pose and propagates its
uncertainty. This derivation follows [estimate](../src/robot_localization/algorithms/ekf.py)
from [sensor readings](simulation_design.md) to the corrected pose.
The [algorithm specification](../algorithm/algorithms.md) summarizes update
timing and the [worked example](worked_example.md) evaluates one interval.

## 1. State and observation models

$$
\begin{aligned}
\mathbf{X}_k &= f(\mathbf{X}_{k-1},\mathbf u_k) + \mathbf w_k \\[5pt]
\mathbf z_k &= h(\mathbf{X}_k) + \mathbf n_k
\end{aligned}
$$

The first equation describes motion. The second describes what a sensor
would observe. In this project the position beacon follows the second
equation. The gyroscope observes a component of the input before prediction.

$$
\mathbf{X}=\begin{bmatrix}x\\y\\\theta\end{bmatrix},\qquad
\mathbf u=\begin{bmatrix}v\\\omega\end{bmatrix}.
$$

| Symbol | Meaning | Size and units |
| --- | --- | --- |
| $k-1,k$ | Previous and current sample indices | Integers |
| $\mathbf{X}_k$ | Pose at the end of step $k$ | 3 entries, m, m, rad |
| $x,y$ | World coordinates of the axle midpoint | m |
| $\theta$ | Heading relative to world x, positive counterclockwise | rad |
| $\mathbf u_k$ | Body motion over this interval | 2 entries, m/s and rad/s |
| $v,\omega$ | Forward velocity and heading rate | m/s, rad/s |
| $f$ | Motion function returning the next pose | m, m, rad |
| $\mathbf w_k$ | Effective motion error due to uncertain input | m, m, rad |
| $h$ | Measurement function mapping pose to expected beacon reading | m, m |
| $\mathbf z_k,\mathbf n_k$ | Beacon reading and its additive error | 2 entries each, m |

A hat denotes an estimate. The superscript $-$ means before the beacon
update and $+$ means after it. These signs indicate timing.
$\widehat{\mathbf{X}}_{k-1}^+$ is the starting estimate for this step.
The simulator initializes it at the known start with zero uncertainty.

### How to read covariance

For a scalar error $e$ with mean $\mu$, the variance is
$\sigma^2=E[(e-\mu)^2]$. Here $E$ means an average over possible outcomes.
A standard deviation of 0.15 m gives a variance of 0.0225 m².
For a centered error vector $\mathbf e$, the corresponding matrix is
$P=E[\mathbf e\mathbf e^\top]$, where $\top$ transposes rows and columns.

$$
P=\begin{bmatrix}
P_{xx}&P_{xy}&P_{x\theta}\\
P_{yx}&P_{yy}&P_{y\theta}\\
P_{\theta x}&P_{\theta y}&P_{\theta\theta}
\end{bmatrix}.
$$

| Entry | Meaning | Unit |
| --- | --- | --- |
| $P_{xx},P_{yy}$ | Variances of the position errors | m² |
| $P_{\theta\theta}$ | Variance of the heading error | rad² |
| $P_{xy}=P_{yx}$ | How x and y errors vary together | m² |
| $P_{x\theta},P_{y\theta}$ and their transposes | How position and heading errors vary together | m·rad |

For example, $P_{xx}=0.01$ m² means a standard deviation of
$\sqrt{0.01}=0.10$ m. It does not reveal the actual error on this run.
A positive $P_{y\theta}$ means that larger y errors tend to accompany
larger heading errors. This relationship lets a beacon correct heading.

## 2. Recover body motion from both wheels

Start with the [wheel equations](simulation_design.md#3-from-the-axle-to-the-wheels).
Adding cancels the turning term. Subtracting cancels forward motion.

$$
\begin{aligned}
v_L+v_R&=2v &\Rightarrow v&=\frac{v_L+v_R}{2},\\
v_R-v_L&=L\omega &\Rightarrow \omega&=\frac{v_R-v_L}{L}.
\end{aligned}
$$

The filter sees encoder rates $z_L,z_R$ in rad/s. Multiply by wheel
radius $r$ in m to estimate linear speeds $b_L,b_R$ in m/s.
$L$ is the wheel separation in m. Stacking the two equations gives

$$
\mathbf b = r\begin{bmatrix}z_L\\z_R\end{bmatrix},\qquad B = \begin{bmatrix}\tfrac12 & \tfrac12\\[3pt]-1/L & 1/L\end{bmatrix}
$$

$$
\boxed{\mathbf u_e = B\mathbf b = \begin{bmatrix}v_e\\\omega_e\end{bmatrix}}
$$

The first row of $B$ averages speeds. The second divides their difference
by distance to give rad/s. Radians are dimensionless in this conversion.
Odometry passes $\mathbf u_e$ directly to the motion model.

### Derive the uncertainty of the encoder input

The measured speed approximates the unavailable true speed. For independent
wheel errors with fractional standard deviation $\sigma_s=0.05$, define
$s_L=\sigma_s|b_L|$ and $s_R=\sigma_s|b_R|$ in m/s.
The wheel covariance is $D=\operatorname{diag}(s_L^2,s_R^2)$.
The diagonal operator places its arguments on the diagonal and zeros elsewhere.

A small wheel error $\delta\mathbf b$ produces $\delta\mathbf u=B\delta\mathbf b$.
Taking the expected outer product gives

$$
\begin{aligned}
M_e &= E\!\left[(B\delta\mathbf b)(B\delta\mathbf b)^\top\right] \\[5pt]
&= B D B^\top
\end{aligned}
$$

$$
M_e =
\begin{bmatrix}
\dfrac{s_L^2+s_R^2}{4} & \dfrac{s_R^2-s_L^2}{2L} \\[10pt]
\dfrac{s_R^2-s_L^2}{2L} & \dfrac{s_L^2+s_R^2}{L^2}
\end{bmatrix}
$$

$M_e$ is the $2\times2$ encoder input covariance. Its diagonal entries
are in (m/s)² and (rad/s)². The off-diagonal entries are in m·rad/s².
Equal wheel speed magnitudes give zero cross-covariance. During a turn,
the same wheel error can affect both forward velocity and turn rate.

## 3. Fuse the gyroscope with the encoders

### Derive the gain for one quantity

The gyroscope measures yaw rate $z_g$ in rad/s. A robot pointing east
could be stationary or turning, so heading alone cannot predict this reading.

Start with a weighted average of two independent, unbiased rate estimates.

$$
\begin{aligned}
\omega_c &= (1-g)\omega_e + g z_g \\[5pt]
&= \omega_e + g(z_g-\omega_e)
\end{aligned}
$$

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $\omega_e,\omega_c$ | Encoder rate and fused rate | rad/s |
| $g$ | Weight assigned to the gyro | Dimensionless |
| $z_g-\omega_e$ | Innovation, the unexpected part of the reading | rad/s |
| $p=(M_e)_{22}$ | Encoder yaw-rate variance | (rad/s)² |
| $R_g=\sigma_g^2$ | Gyro variance, with $\sigma_g=0.025$ rad/s | (rad/s)² |

Independence makes the variance of the weighted sum equal to the sum
of the two weighted variances. Minimize it with respect to $g$.

$$
\begin{aligned}
V(g) &= (1-g)^2p + g^2R_g \\[5pt]
\frac{dV}{dg} &= -2(1-g)p + 2gR_g = 0 \\[5pt]
g(p+R_g) &= p
\end{aligned}
$$

$$
\boxed{g = \frac{p}{p+R_g}}
$$

For equal nonzero variances, $g=0.5$. For a much noisier gyro, $g$ approaches
zero. The same reasoning applies to a single position coordinate in meters.

### Extend the update to the two input components

The observation function is $h_g(v,\omega)=\omega$. Its partial
derivatives are 0 with respect to $v$ and 1 with respect to $\omega$.
Thus $H_g=[0\;\;1]$ selects the second component.

$$
\begin{aligned}
K_g &= \frac{M_e H_g^\top}{H_g M_e H_g^\top + R_g} \\[5pt]
&= \frac{1}{p+R_g}\begin{bmatrix}(M_e)_{12}\\p\end{bmatrix}
\end{aligned}
$$

$$
\mathbf u_c = \mathbf u_e + K_g(z_g-H_g\mathbf u_e)
$$

$K_g$ is a two-row gain. Its first entry in m/rad converts a rate residual
to a speed correction. Its second entry is $g$. The updated covariance
$M_c$ follows the [Joseph equation](#6-correct-the-pose-with-a-beacon)
with prior $M_e$, gain $K_g$, Jacobian $H_g$ and noise $R_g$.
Without the gyro, $\mathbf u_c=\mathbf u_e$ and $M_c=M_e$.

## 4. Predict the pose

### Original continuous model

Project forward speed onto the world axes. A dot denotes change per second.

$$
\dot x=v\cos\theta,\qquad \dot y=v\sin\theta,\qquad \dot\theta=\omega.
$$

For constant inputs over $\Delta t$ seconds, heading at elapsed time
$\tau$ seconds is $\theta+\omega\tau$. The exact x displacement is

$$
d_{x,\mathrm{exact}} = \int_0^{\Delta t} v\cos(\theta+\omega\tau)\,d\tau.
$$

The midpoint approximation replaces the integrand by its value halfway
through the interval. Apply the same rule to y.

$$
\begin{aligned}
a &= \theta + \omega\frac{\Delta t}{2} \\[5pt]
d &= v\,\Delta t \\[5pt]
d_x &= d\cos a \\[5pt]
d_y &= d\sin a
\end{aligned}
$$

$$
\boxed{
\begin{aligned}
x^- &= x + d_x \\
y^- &= y + d_y \\
\theta^- &= \operatorname{wrap}(\theta+\omega\Delta t)
\end{aligned}
}
$$

| Symbol | Meaning | Unit |
| --- | --- | --- |
| $x,y,\theta$ | Entries of the previous corrected pose | m, m, rad |
| $v,\omega$ | Entries of the fused control $\mathbf u_c$ | m/s, rad/s |
| $a$ | Estimated heading halfway through the move | rad |
| $d$ | Signed distance along the direction of travel | m |
| $d_x,d_y$ | Approximate world-axis displacements | m |
| $x^-,y^-,\theta^-$ | Entries of the predicted pose $\widehat{\mathbf{X}}_k^-$ | m, m, rad |

For an angle $\beta$ in radians, the wrapping function is

$$
\operatorname{wrap}(\beta) = \big((\beta+\pi)\bmod 2\pi\big)-\pi.
$$

The result lies in $[-\pi,\pi)$. A straight move at 0.6 m/s for 0.05 s
covers 0.03 m. At heading 0 it increases x. At $\pi/2$ it increases y.

## 5. Predict uncertainty with the Jacobians

A Jacobian describes how much an output changes when one input changes
slightly. Each row is an output. Each column is the quantity being varied.
The entries have units of output divided by input.

### Differentiate with respect to the previous pose

Starting from $x^-=x+v\Delta t\cos a$, hold the inputs fixed.
Since $\partial a/\partial\theta=1$,

$$
\begin{aligned}
\frac{\partial x^-}{\partial\theta} &= -v\Delta t\sin a = -d_y \\[5pt]
\frac{\partial y^-}{\partial\theta} &= v\Delta t\cos a = d_x
\end{aligned}
$$

The first two columns track errors passed directly from the old position.

$$
F=\frac{\partial f}{\partial\mathbf{X}}
=\begin{bmatrix}1&0&-d_y\\0&1&d_x\\0&0&1\end{bmatrix}.
$$

$F$ is $3\times3$. Its top two heading derivatives are in m/rad.
For a 0.03 m move along x, an initial heading error of 0.1 rad produces
about $0.03\times0.1=0.003$ m of lateral error.

### Differentiate with respect to the control

The midpoint depends on yaw rate through $\partial a/\partial\omega=\Delta t/2$.
The chain rule explains the factor of one half.

$$
\begin{aligned}
\frac{\partial x^-}{\partial v} &= \Delta t\cos a \\[5pt]
\frac{\partial x^-}{\partial\omega} &= -v\Delta t\sin a\cdot\frac{\Delta t}{2} \\[5pt]
&= -d_y\,\frac{\Delta t}{2}
\end{aligned}
$$

Applying the same operation to $y^-$ and $\theta^-$ gives

$$
G=\frac{\partial f}{\partial\mathbf u}
=\Delta t\begin{bmatrix}\cos a & -\dfrac{d_y}{2}\\[7pt]\sin a & \dfrac{d_x}{2}\\[7pt]0 & 1\end{bmatrix}.
$$

$G$ is $3\times2$. The first column converts speed error to pose error.
The position entries have units s. In the second column the position
entries have units m·s/rad and the heading entry has units s.
These are local derivatives using a continuous angle near the estimate.

### Combine the two error sources

The first-order Taylor approximation gives
$\delta\mathbf{X}^-\approx F\delta\mathbf{X}+G\delta\mathbf u$.
Form the expected outer product. The two mixed terms vanish because
the previous pose error and current input error are assumed independent
and centered.

$$
\boxed{P_k^- \approx F P_{k-1}^+ F^\top + \underbrace{G M_c G^\top}_{Q_k}}
$$

$P_{k-1}^+$ is the previous corrected covariance. $Q_k$ is the motion
uncertainty added during this interval. Both terms are $3\times3$ pose
covariances. The implementation already accounts for wheel and gyro
uncertainty in $Q_k$. Adding it again would double-count the same noise.

## 6. Correct the pose with a beacon

### Predict the reading and measure the disagreement

The beacon observes world position. Taking each component's derivatives
with respect to $x,y,\theta$ gives the two rows of $H_b$.

$$
h_b(\mathbf{X}) = \begin{bmatrix}x\\y\end{bmatrix},\qquad R_b = \sigma_b^2 I_2
$$

$$
H_b = \frac{\partial h_b}{\partial\mathbf{X}} = \begin{bmatrix}1&0&0\\0&1&0\end{bmatrix}
$$

Here $I_j$ is the $j\times j$ identity matrix and $\sigma_b=0.15$ m.
Independent axes give zero off-diagonal entries in $R_b$.
Subtract the predicted measurement from the actual measurement.

$$
\begin{aligned}
\boldsymbol{\nu} &= \mathbf z_b - H_b\widehat{\mathbf{X}}_k^- \\[5pt]
&= \begin{bmatrix}z_x-x^-\\z_y-y^-\end{bmatrix} \\[5pt]
S &= H_b P_k^- H_b^\top + R_b
\end{aligned}
$$

$z_x,z_y$ are the measured coordinates in meters. The innovation
$\boldsymbol\nu$ has two entries in meters. Its covariance $S$ is
$2\times2$ in m². Independent prediction and measurement errors add
in variance even though their values are subtracted.

### Apply the matrix gain

The scalar ratio from section 3 generalizes to cross-covariance multiplied
by inverse innovation covariance.

$$
\begin{aligned}
K &= P_k^- H_b^\top S^{-1} \\[5pt]
\widehat{\mathbf{X}}_k^+ &= \widehat{\mathbf{X}}_k^- + K\boldsymbol{\nu}
\end{aligned}
$$

The implementation solves $S^\top K^\top=(P_k^-H_b^\top)^\top$
without forming an inverse. $K$ has three rows and two columns.
The first two rows are dimensionless. The third has units rad/m.

$$
\theta^+=\operatorname{wrap}(\theta^-+K_{31}\nu_x+K_{32}\nu_y).
$$

Each $K_{ij}$ uses one-based row and column indices.
If both position–heading covariances vanish, both gains in the last
row are zero. Otherwise a position measurement can change heading.

### Update the covariance

Subtracting the corrected estimate from the true state gives the new
error $\mathbf e^+=(I_3-KH_b)\mathbf e^--K\mathbf n_b$.
The prior error $\mathbf e^-$ and beacon noise $\mathbf n_b$ are independent.
Taking the expected outer product yields the Joseph form.

$$
\begin{aligned}
A &= I_3-KH_b \\[5pt]
P_k^+ &= A P_k^- A^\top + K R_b K^\top
\end{aligned}
$$

$A$ maps old pose errors to remaining errors. The second term accounts
for measurement noise introduced by the correction. Even a zero innovation
can reduce uncertainty. Without a beacon the predicted pose and covariance
pass through unchanged.

The shared `correct` function uses $I_2$ when a scalar gyroscope reading
updates the two control components and $I_3$ when a position reading
updates the three pose components. It restores numerical symmetry
with $(P+P^\top)/2$. Consistent exact readings of deterministic quantities
are redundant. Contradictions and other singular systems raise errors.

## 7. Interpret the results

### Actual errors against ground truth

Let $(x_k^*,y_k^*,\theta_k^*)$ denote the simulated truth and hats denote
either odometry or EKF estimates. For $N$ recorded poses including the start,

$$
\begin{aligned}
e_k &= \sqrt{(\hat x_k-x_k^*)^2+(\hat y_k-y_k^*)^2} \\[5pt]
e_{\theta,k} &= \operatorname{wrap}(\hat\theta_k-\theta_k^*)
\end{aligned}
$$

$$
\boxed{\mathrm{RMSE} = \sqrt{\frac{1}{N}\sum_{k=0}^{N-1} e_k^2}}
$$

$e_k$ is the position error at one instant in m. $e_{\theta,k}$ is the
signed shortest heading error in rad. Root mean square error (RMSE)
summarizes position errors in m over the run. Errors of 0 m and 2 m give
$\sqrt{(0^2+2^2)/2}\approx1.414$ m. Ground truth enters this evaluation
after estimation.

### Predicted position uncertainty

Let $C$ be the upper-left $2\times2$ position block of $P_k^+$.
Its eigenvectors point along the principal axes. Its eigenvalues
$\lambda_1\geq\lambda_2$ are variances in m². Taking square roots converts
them to standard deviations in m. Multiplying by a dimensionless scale $c$
gives the ellipse **radii**, not diameters.

$$
r_1=c\sqrt{\lambda_1},\qquad r_2=c\sqrt{\lambda_2}.
$$

For a calibrated, full-rank planar Gaussian, the squared normalized
distance has a chi-square distribution with two degrees of freedom.
The probability $p$ inside the ellipse satisfies

$$
\begin{aligned}
p &= 1-\exp\!\left(-\frac{c^2}{2}\right) \\[5pt]
c &= \sqrt{-2\ln(1-p)}
\end{aligned}
$$

For $c=2$, coverage is approximately 86.5%. For $p=0.95$, the code uses
$c=\sqrt{5.991}\approx2.448$. With variances 0.04 and 0.01 m²,
the 95% radii are approximately 0.490 and 0.245 m.
This describes modeled uncertainty. Actual error is checked separately.

## References

- Thrun, Burgard and Fox. *Probabilistic Robotics*. MIT Press, 2005, Chapter 3.
- Siegwart, Nourbakhsh and Scaramuzza. *Introduction to Autonomous Mobile Robots*. MIT Press, 2011.
- [NIST chi-square critical values](https://www.itl.nist.gov/div898/handbook/eda/section3/eda3674.htm), two degrees of freedom.
