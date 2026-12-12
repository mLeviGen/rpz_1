from dataclasses import fields
from math import isclose
from models import CartesianPoint2D, CartesianPoint3D, PolarPoint, SphericalPoint


def fmt(point):
    values = (getattr(point, f.name) for f in fields(point))
    return '(' + ', '.join(f'{v:.9g}' if abs(v) > 1e-12 else '0' for v in values) + ')'


def main():
    print('Coordinate models: round-trip demo (angles in radians)')
    print('Acceptance criterion: rel_tol=1e-12, abs_tol=1e-10')
    print()
    items = [
        ('2D', CartesianPoint2D(-3, 4), PolarPoint.fromCartesian, CartesianPoint2D.fromPolar),
        ('2D', CartesianPoint2D(-3, -4), PolarPoint.fromCartesian, CartesianPoint2D.fromPolar),
        ('2D', CartesianPoint2D(0, 0), PolarPoint.fromCartesian, CartesianPoint2D.fromPolar),
        ('3D', CartesianPoint3D(-4, 2, 7), SphericalPoint.fromCartesian, CartesianPoint3D.fromSpherical),
        ('3D', CartesianPoint3D(0, 0, -3), SphericalPoint.fromCartesian, CartesianPoint3D.fromSpherical),
        ('3D', CartesianPoint3D(0, 0, 0), SphericalPoint.fromCartesian, CartesianPoint3D.fromSpherical),
    ]
    failed = 0
    for label, p, convert, inverse in items:
        other = convert(p)
        actual = inverse(other)
        ok = all(isclose(getattr(p, f.name), getattr(actual, f.name), rel_tol=1e-12, abs_tol=1e-10)
                 for f in fields(p))
        failed += not ok
        print(f'{label}  {fmt(p)} -> {fmt(other)} -> {fmt(actual)}   [{"PASS" if ok else "FAIL"}]')
    print(f'\nRound trips passed: {len(items)-failed}/{len(items)}')
    return bool(failed)


if __name__ == '__main__':
    raise SystemExit(main())
