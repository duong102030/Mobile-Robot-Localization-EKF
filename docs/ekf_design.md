# Extended Kalman Filter Design

## Input fusion

The pose state is X = [x, y, θ]ᵀ and the control is u = [v, ω]ᵀ.
A gyroscope observes angular velocity. Conditioning the encoder control on
that reading avoids interpreting a rate as an angle.

Let b contain the measured wheel speeds in m/s and L denote track width.
The two rows of B are [1/2, 1/2] and [−1/L, 1/L]. The encoder control is
u = Bb. Approximate its covariance by M = B diag((σ b)²) Bᵀ using the
measured speeds and fractional slip standard deviation σ. This preserves
correlation between forward and angular velocity. Condition u and M with
H = [0, 1] and gyroscope variance R in (rad/s)².

## Prediction

For interval h seconds, define a = θ + ωh/2, dx = vh cos(a) and dy = vh sin(a).
Add [dx, dy, ωh]ᵀ to the pose and wrap yaw to [-π, π).

```text
F = [1  0  -dy]       G = h [cos(a)  -dy/2]
    [0  1   dx]             [sin(a)   dx/2]
    [0  0    1]             [     0      1]
```

The predicted covariance is F P Fᵀ + G M Gᵀ using the conditioned M.
The known start has P = 0. Pose covariance entries have units m², m·rad
and rad². Control covariance has corresponding units divided by s².
Process and measurement errors are assumed independent across steps.

## Correction

When available, the position beacon observes the first two pose components
with H = [I₂ 0] and R = σ² I₂ in m². Without a beacon the prediction is
retained. For both linear observations, use prior mean m and covariance C.

```text
S = H C Hᵀ + R
K S = C Hᵀ
m' = m + K (z − H m)
A = I − K H
C' = A C Aᵀ + K R Kᵀ
```

The implementation solves a linear system and symmetrizes the Joseph update.
Consistent exact measurements of deterministic quantities are redundant.
Contradictory exact measurements raise an error. Other singular innovation
systems raise a linear algebra error without diagonal regularization.

## Evaluation

Position error is Euclidean distance in meters. Heading error is estimated
yaw minus true yaw wrapped to [-π, π). The position covariance eigenvectors
define ellipse directions. Radii equal the square roots of the eigenvalues
times a scale. For a full-rank planar Gaussian, scale 2 gives 86.5% coverage
and √5.991 gives 95%. The latter follows the [NIST chi-square table](https://www.itl.nist.gov/div898/handbook/eda/section3/eda3674.htm)
with two degrees of freedom. These probabilities assume calibrated covariance.

## References

- Thrun, Burgard and Fox. *Probabilistic Robotics*. MIT Press, 2005, Chapter 3.
- Siegwart, Nourbakhsh and Scaramuzza. *Introduction to Autonomous Mobile Robots*. MIT Press, 2011.
