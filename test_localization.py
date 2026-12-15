import unittest
import numpy as np
from localization import motion, simulate


class LocalizationTests(unittest.TestCase):
    def test_jacobians(self):
        q = np.array([1., -2., .7, .62, -.43])
        def step(a):
            return motion(a[:3], a[3:])[0]
        _, F, G = motion(q[:3], q[3:])
        eps = 1e-6
        numerical = np.column_stack([(step(q+d) - step(q-d))/(2*eps)
                                     for d in np.eye(5)*eps])
        np.testing.assert_allclose(np.column_stack([F, G]), numerical, atol=1e-8)

    def test_zero_slip(self):
        r = simulate(slip=0)
        np.testing.assert_allclose(r.odom, r.truth, atol=1e-10)
        np.testing.assert_allclose(r.ekf, r.truth, atol=1e-10)

    def test_experiment(self):
        r = simulate()
        self.assertEqual(r.time[-1], 60)
        np.testing.assert_allclose(r.truth[::600, :2], 0, atol=1e-4)
        self.assertEqual(np.isfinite(r.sensors[:, 3]).sum(), 60)
        self.assertLess(r.rmse(r.ekf), r.rmse(r.odom))
        np.testing.assert_allclose(r.covariance, r.covariance.transpose(0, 2, 1), atol=1e-12)
        self.assertGreaterEqual(np.linalg.eigvalsh(r.covariance).min(), -1e-12)

    def test_same_inputs(self):
        r = simulate(use_gyro=False, use_beacon=False)
        np.testing.assert_allclose(r.sensors, simulate().sensors)
        np.testing.assert_allclose(r.ekf, r.odom, atol=1e-12)
