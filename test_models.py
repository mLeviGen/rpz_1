from dataclasses import FrozenInstanceError, fields
from math import isclose, pi, sqrt
from random import Random
import unittest

from models import (
    CartesianPoint2D, CartesianPoint3D, PolarPoint, SphericalPoint,
    cartesian_distance_2d, cartesian_distance_3d, polar_distance,
    spherical_arc, spherical_chord,
)


class CoordinateTests(unittest.TestCase):
    def assert_point_close(self, expected, actual):
        for f in fields(expected):
            self.assertTrue(isclose(getattr(expected, f.name), getattr(actual, f.name),
                                    rel_tol=1e-12, abs_tol=1e-10), f.name)

    def test_roundtrip_cartesian_2d_all_quadrants_and_origin(self):
        for xy in [(0, 0), (3, 4), (-3, 4), (-3, -4), (3, -4), (0, 4)]:
            p = CartesianPoint2D(*xy)
            self.assert_point_close(p, CartesianPoint2D.fromPolar(PolarPoint.fromCartesian(p)))

    def test_roundtrip_polar(self):
        for p in (PolarPoint(5, pi/4), PolarPoint(6, -2*pi/3)):
            self.assert_point_close(p, PolarPoint.fromCartesian(CartesianPoint2D.fromPolar(p)))

    def test_roundtrip_cartesian_3d_with_poles_and_origin(self):
        for xyz in [(0, 0, 0), (1, 2, 3), (-4, -5, -6), (0, 0, -3), (0, 0, 3)]:
            p = CartesianPoint3D(*xyz)
            self.assert_point_close(p, CartesianPoint3D.fromSpherical(SphericalPoint.fromCartesian(p)))

    def test_roundtrip_spherical(self):
        for p in (SphericalPoint(5, -pi/4, pi/6), SphericalPoint(9, 2*pi/3, 5*pi/6)):
            self.assert_point_close(p, SphericalPoint.fromCartesian(CartesianPoint3D.fromSpherical(p)))

    def test_canonical_angles_at_singularities(self):
        self.assertEqual(PolarPoint.fromCartesian(CartesianPoint2D(0, 0)), PolarPoint(0, 0))
        self.assertEqual(SphericalPoint.fromCartesian(CartesianPoint3D(0, 0, 0)), SphericalPoint(0, 0, 0))
        self.assertEqual(SphericalPoint.fromCartesian(CartesianPoint3D(0, 0, -4)), SphericalPoint(4, 0, pi))
        self.assertEqual(spherical_arc(SphericalPoint(4, 0, pi), SphericalPoint(4, 2, pi)), 0.0)

    def test_immutable_models(self):
        for p in [CartesianPoint2D(1, 2), PolarPoint(1, 2),
                  CartesianPoint3D(1, 2, 3), SphericalPoint(1, 2, 3)]:
            with self.assertRaises(FrozenInstanceError):
                setattr(p, fields(p)[0].name, 8)

    def test_invalid_inputs(self):
        for ctor, args in [(PolarPoint, (-1, 0)), (SphericalPoint, (1, 0, -1)),
                           (CartesianPoint2D, (float("inf"), 0))]:
            with self.assertRaises(ValueError):
                ctor(*args)

    def test_known_distances(self):
        a, b = CartesianPoint2D(0, 0), CartesianPoint2D(3, 4)
        self.assertEqual(cartesian_distance_2d(a, b), 5)
        self.assertAlmostEqual(polar_distance(PolarPoint(3, 0), PolarPoint(4, pi/2)), 5)
        a3, b3 = CartesianPoint3D(0, 0, 0), CartesianPoint3D(2, 3, 6)
        self.assertEqual(cartesian_distance_3d(a3, b3), 7)
        a, b = SphericalPoint(2, 0, pi/2), SphericalPoint(2, pi/2, pi/2)
        self.assertAlmostEqual(spherical_chord(a, b), 2*sqrt(2))
        self.assertAlmostEqual(spherical_arc(a, b), pi)
        self.assertAlmostEqual(spherical_arc(a, SphericalPoint(2, pi, pi/2)), 2*pi)

    def test_unequal_radii_chord_and_arc_contract(self):
        a, b = SphericalPoint(2, 0, pi/2), SphericalPoint(5, 0, pi/2)
        self.assertEqual(spherical_chord(a, b), 3)
        with self.assertRaises(ValueError):
            spherical_arc(a, b)

    def test_nearby_points_do_not_collapse_to_zero(self):
        a, b = SphericalPoint(3, 0, pi/2), SphericalPoint(3, 1e-9, pi/2)
        self.assertAlmostEqual(spherical_chord(a, b), 3e-9, delta=1e-18)
        self.assertAlmostEqual(spherical_arc(a, b), 3e-9, delta=1e-18)
        self.assertAlmostEqual(polar_distance(PolarPoint(3, 0), PolarPoint(3, 1e-9)),
                               3e-9, delta=1e-18)

    def test_random_distances_match_cartesian(self):
        rng = Random(93371)
        for _ in range(250):
            a, b = (PolarPoint(rng.uniform(1, 200), rng.uniform(-pi, pi)) for _ in range(2))
            self.assertAlmostEqual(polar_distance(a, b), cartesian_distance_2d(
                CartesianPoint2D.fromPolar(a), CartesianPoint2D.fromPolar(b)), delta=1e-10)
            a3, b3 = (SphericalPoint(rng.uniform(1, 200), rng.uniform(-pi, pi),
                                    rng.uniform(0, pi)) for _ in range(2))
            self.assertAlmostEqual(spherical_chord(a3, b3), cartesian_distance_3d(
                CartesianPoint3D.fromSpherical(a3), CartesianPoint3D.fromSpherical(b3)), delta=1e-10)


if __name__ == "__main__":
    unittest.main()
