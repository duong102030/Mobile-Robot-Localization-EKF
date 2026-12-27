# Topic 08 — Mobile Robot Localization with Wheel Encoders and an IMU

## Objective

Estimate the planar position and heading of an indoor automated guided
vehicle (AGV). Compare wheel odometry with an Extended Kalman Filter (EKF)
that incorporates an inertial measurement unit (IMU) and simulated absolute
position measurements.

## Assignment requirements

1. Define the discrete nonlinear model $X_k=f(X_{k-1},u_k)+w_k$ with
   pose $X=[x,y,\theta]^\top$ and control $u=[v,\omega]^\top$.
2. Specify sensor equations for angular velocity and simulated Global
   Positioning System (GPS) or visual beacon coordinates. Use
   $z_k=h(X_k)+v_k$ for state observations.
3. Derive the motion and observation Jacobians $F=\partial f/\partial X$
   and $H=\partial h/\partial X$ at the previous and predicted estimates,
   respectively.
4. Implement prediction and correction, including covariance propagation.
5. Use Python or MATLAB to simulate a 60 s figure eight with 5% random
   wheel slip. Plot ground truth, odometry, EKF estimates, uncertainty
   ellipses and position error over time.

## Implementation decisions

| Requirement | Python implementation |
| --- | --- |
| IMU | The gyroscope measures yaw rate in the control vector. Accelerometer integration is outside the model. |
| Absolute position | A simulated beacon observes world x and y every second. |
| Random slip | Each encoder has independent Gaussian fractional error with 0.05 standard deviation per step. |
| Ellipse labeled “2σ (95%)” in the brief | The report distinguishes 2σ (about 86.5% planar coverage) from 95% (about 2.448σ) under a full-rank Gaussian model. |

See the [algorithm specification](../algorithm/algorithms.md) and
[validation plan](../docs/test_plan.md).

## References

1. S. Thrun, W. Burgard and D. Fox. *Probabilistic Robotics*. MIT Press,
   2005, Chapter 3.
2. R. Siegwart, I. R. Nourbakhsh and D. Scaramuzza. *Introduction to
   Autonomous Mobile Robots*. 2nd edition, MIT Press, 2011.
