from __future__ import annotations

from dataclasses import dataclass
from math import asin, atan2, cos, hypot, isfinite, pi, sin, sqrt


def _finite(*values: float) -> None:
    if not all(isfinite(v) for v in values):
        raise ValueError("Coordinates and angles must be finite.")


@dataclass(frozen=True, slots=True)
class CartesianPoint2D:
    x: float
    y: float

    def __post_init__(self) -> None:
        _finite(self.x, self.y)

    @staticmethod
    def fromPolar(p: PolarPoint) -> CartesianPoint2D:
        return CartesianPoint2D(p.radius * cos(p.angle), p.radius * sin(p.angle))


@dataclass(frozen=True, slots=True)
class PolarPoint:
    radius: float
    angle: float

    def __post_init__(self) -> None:
        _finite(self.radius, self.angle)
        if self.radius < 0:
            raise ValueError("Radius must be nonnegative.")

    @staticmethod
    def fromCartesian(p: CartesianPoint2D) -> PolarPoint:
        radius = hypot(p.x, p.y)
        return PolarPoint(radius, atan2(p.y, p.x) if radius else 0.0)


@dataclass(frozen=True, slots=True)
class CartesianPoint3D:
    x: float
    y: float
    z: float

    def __post_init__(self) -> None:
        _finite(self.x, self.y, self.z)

    @staticmethod
    def fromSpherical(p: SphericalPoint) -> CartesianPoint3D:
        if p.polarAngle == 0.0:
            return CartesianPoint3D(0.0, 0.0, p.radius)
        if p.polarAngle == pi:
            return CartesianPoint3D(0.0, 0.0, -p.radius)
        plane = p.radius * sin(p.polarAngle)
        return CartesianPoint3D(
            plane * cos(p.azimuth), plane * sin(p.azimuth),
            p.radius * cos(p.polarAngle),
        )


@dataclass(frozen=True, slots=True)
class SphericalPoint:
    radius: float
    azimuth: float
    polarAngle: float

    def __post_init__(self) -> None:
        _finite(self.radius, self.azimuth, self.polarAngle)
        if self.radius < 0 or not 0.0 <= self.polarAngle <= pi:
            raise ValueError("Radius must be nonnegative; polar angle in [0, pi].")

    @staticmethod
    def fromCartesian(p: CartesianPoint3D) -> SphericalPoint:
        plane = hypot(p.x, p.y)
        radius = hypot(plane, p.z)
        if not radius:
            return SphericalPoint(0.0, 0.0, 0.0)
        return SphericalPoint(
            radius, atan2(p.y, p.x) if plane else 0.0, atan2(plane, p.z),
        )


def cartesian_distance_2d(a: CartesianPoint2D, b: CartesianPoint2D) -> float:
    return hypot(b.x - a.x, b.y - a.y)


def polar_distance(a: PolarPoint, b: PolarPoint) -> float:
    # Equivalent to the cosine rule, stable when the two points are very close.
    transverse = (sqrt(a.radius) * sqrt(b.radius)) * (2 * sin((b.angle - a.angle) / 2))
    return hypot(b.radius - a.radius, transverse)


def cartesian_distance_3d(a: CartesianPoint3D, b: CartesianPoint3D) -> float:
    return hypot(b.x - a.x, b.y - a.y, b.z - a.z)


def _half_angle_sine(a: SphericalPoint, b: SphericalPoint) -> float:
    d_polar = sin((b.polarAngle - a.polarAngle) / 2)
    d_azimuth = sin((b.azimuth - a.azimuth) / 2)
    # Force exact zero for a pole: azimuth at a pole is arbitrary.
    a_sin = 0.0 if a.polarAngle in (0.0, pi) else sin(a.polarAngle)
    b_sin = 0.0 if b.polarAngle in (0.0, pi) else sin(b.polarAngle)
    squared = d_polar * d_polar + a_sin * b_sin * d_azimuth * d_azimuth
    return sqrt(max(0.0, min(1.0, squared)))


def spherical_chord(a: SphericalPoint, b: SphericalPoint) -> float:
    transverse = (sqrt(a.radius) * sqrt(b.radius)) * (2 * _half_angle_sine(a, b))
    return hypot(b.radius - a.radius, transverse)


def spherical_arc(a: SphericalPoint, b: SphericalPoint) -> float:
    if a.radius != b.radius:
        raise ValueError("A great-circle arc requires the same radius for both points.")
    return a.radius * (2 * asin(_half_angle_sine(a, b)))
