import argparse
import csv
from math import acos, pi
from random import Random
from statistics import median
from time import perf_counter
from pathlib import Path
import platform

from models import (
    CartesianPoint2D, CartesianPoint3D, PolarPoint, SphericalPoint,
    cartesian_distance_2d, cartesian_distance_3d, polar_distance,
    spherical_arc, spherical_chord,
)

METHODS = [
    ('2D', 'polar', polar_distance),
    ('2D', 'cartesian', cartesian_distance_2d),
    ('3D', 'chord', spherical_chord),
    ('3D', 'arc', spherical_arc),
    ('3D', 'cartesian', cartesian_distance_3d),
]


def data_2d(n, rng):
    pairs = [(PolarPoint(rng.uniform(1, 1000), rng.uniform(-pi, pi)),
              PolarPoint(rng.uniform(1, 1000), rng.uniform(-pi, pi))) for _ in range(n)]
    cartesian = [(CartesianPoint2D.fromPolar(a), CartesianPoint2D.fromPolar(b)) for a,b in pairs]
    return [pairs, cartesian]


def data_3d(n, rng):
    pairs = []
    for _ in range(n):
        r = rng.uniform(1, 1000)
        pairs.append(tuple(SphericalPoint(r, rng.uniform(-pi, pi), acos(rng.uniform(-1, 1)))
                           for _ in range(2)))
    cartesian = [(CartesianPoint3D.fromSpherical(a), CartesianPoint3D.fromSpherical(b)) for a,b in pairs]
    return [pairs, pairs, cartesian]


def evaluate(method, pairs):
    checksum = 0.0
    for a, b in pairs:
        checksum += method(a, b)
    return checksum


def measure(methods, datasets, repeats):
    times = [[] for _ in methods]
    checksums = [evaluate(method[2], pairs) for method, pairs in zip(methods, datasets)]
    for lap in range(repeats):
        # Rotate the first method to reduce fixed-order bias.
        for j in range(len(methods)):
            i = (lap + j) % len(methods)
            method = methods[i][2]
            pairs = datasets[i]
            start = perf_counter()
            check = evaluate(method, pairs)
            elapsed_ms = (perf_counter() - start) * 1000
            if check != checksums[i]:
                raise RuntimeError(f'Unexpected checksum: {methods[i][:2]}')
            times[i].append(elapsed_ms)
    return [
        (dimension, label, vals, median(vals), check)
        for (dimension, label, _), vals, check in zip(methods, times, checksums)
    ]


def main():
    parser = argparse.ArgumentParser(description='Coordinate-distance microbenchmark')
    parser.add_argument('--pairs', type=int, default=100_000)
    parser.add_argument('--repeats', type=int, default=7)
    parser.add_argument('--seed', type=int, default=20261205)
    parser.add_argument('--csv', type=Path, help='Optionally write all measured trials')
    args = parser.parse_args()
    if args.pairs < 1 or args.repeats < 5:
        parser.error('Require at least one pair and at least five measured repeats.')
    rng = Random(args.seed)
    # For each dimension, data building and conversion finish before timing.
    results = measure(METHODS[:2], data_2d(args.pairs, rng), args.repeats)
    results += measure(METHODS[2:], data_3d(args.pairs, rng), args.repeats)
    print(f'{platform.python_implementation()} {platform.python_version()}, {platform.platform()}')
    print(f'Pairs/dimension: {args.pairs:,}; repeats: {args.repeats}; seed: {args.seed}')
    print(f'{"Space":<6} {"Method":<12} {"Median, ms":>12} {"Checksum":>20}')
    for dimension, method, _, med, checksum in results:
        print(f'{dimension:<6} {method:<12} {med:12.3f} {checksum:20.6f}')
    if args.csv:
        with args.csv.open('w', encoding='utf-8', newline='') as fp:
            writer = csv.writer(fp)
            writer.writerow(['space', 'method', *(f'run_{i+1}_ms' for i in range(args.repeats)),
                             'median_ms', 'checksum'])
            for dim, meth, vals, med, checksum in results:
                writer.writerow([dim, meth, *(f'{x:.6f}' for x in vals), f'{med:.6f}', f'{checksum:.9f}'])


if __name__ == '__main__':
    main()
