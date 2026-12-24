#!/usr/bin/env python3
"""Own code, for information only: Eqs. (7), (8) and (1) of the paper evaluated without a simulator.

Eq. (7): net control output against the yaw angle, compared with the values noted in the comments of the authors'
script Best_yaw_angle_HR/Approximate_optimization_virtual_quadcopter_casadi.py (branch self-SVSDF).
Eq. (1): thrust of the healthy units after unit failures (smallest variance, zero moment, total thrust kept).
"""
import numpy as np

ROTORS = np.array([[0.22, 0.22], [-0.22, -0.22], [0.22, -0.22], [-0.22, 0.22]])
F_MAX = 10.0
# name: unit positions (x up, y right, unit width 1), objective and angle in the authors' comments
AUTHORS = {
    "1 unit": ([(0, 0)], -17.6, 0.0),
    "2x1": ([(1, 0), (1, 1)], -57.6, 0.0),
    "L of 3": ([(1, 0), (1, 1), (0, 0)], -106.75746, 20.698),
    "2x2": ([(1, -1), (1, 0), (0, -1), (0, 0)], -160.0, 0.0),
    "L of 4": ([(1, 0), (1, 1), (1, 2), (0, 0)], -187.83929, 71.565),
    "T of 4": ([(1, 0), (1, 1), (1, 2), (0, 1)], -175.07964, 45.0),
    "4x1": ([(1, 0), (1, 1), (1, 2), (1, 3)], -226.27417, 45.0),
    "V of 5": ([(1, 0), (1, 1), (1, 2), (0, 0), (-1, 0)], -288.0, 0.0),
    "5 of 3x2": ([(1, 0), (1, 1), (1, 2), (0, 0), (0, 1)], -231.83994, 69.814),
    "3x2": ([(1, -1), (1, 0), (1, 1), (0, -1), (0, 0), (0, 1)], -297.6, 0.0),
}


def objective(units, degrees):
    """Eqs. (7) and (8) for a yaw rotation: sum of the negative minus sum of the positive lever arms, times thrust."""
    units = np.array(units, float)
    rotors = (units - units.mean(0))[:, None, :] + ROTORS[None]
    angle = np.radians(degrees)
    rotation = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
    return -F_MAX * np.abs(rotors.reshape(-1, 2) @ rotation.T).sum()


def reallocate(units, failed):
    """Eq. (1a)-(1c): thrust of each healthy unit in units of the weight of one unit; failed units are a load."""
    units = np.array(units, float)
    positions = units - units.mean(0)
    healthy = [i for i in range(len(units)) if i + 1 not in failed]
    matrix = np.vstack([np.ones(len(healthy)), positions[healthy].T])
    target = np.array([len(units), 0.0, 0.0])
    # the sum is fixed, so the smallest variance is the least-norm solution
    thrust, *_ = np.linalg.lstsq(matrix, target, rcond=None)
    return [i + 1 for i in healthy], thrust, np.abs(matrix @ thrust - target).max()


def main():
    grid = np.arange(0.0, 90.0, 0.01)
    print("Eq. (7): formation, authors' value and angle | value at that angle | smallest value over 0..90 deg and angle")
    for name, (units, value, angle) in AUTHORS.items():
        curve = np.array([objective(units, g) for g in grid])
        best = curve.argmin()
        print("  %-9s %10.4f %7.2f | %10.4f | %10.4f %6.2f"
              % (name, value, angle, objective(units, angle), curve[best], grid[best]))
    print("Eq. (1): thrust of the healthy units, 1 = weight of one unit")
    three_two = [(0.5, -1), (0.5, 0), (0.5, 1), (-0.5, -1), (-0.5, 0), (-0.5, 1)]
    four_one = [(0, i) for i in range(4)]
    cases = [("3x2", three_two, f) for f in ((2,), (3,), (2, 4), (2, 5), (3, 4))]
    cases += [("4x1", four_one, f) for f in ((3,), (4,))] + [("3x1", four_one[:3], (3,))]
    for name, units, failed in cases:
        healthy, thrust, residual = reallocate(units, failed)
        print("  %s failed %-7s %s  max %.2f  min %.2f  residual %.1e" % (
            name, ",".join(map(str, failed)), " ".join("%d:%.2f" % pair for pair in zip(healthy, thrust)),
            thrust.max(), thrust.min(), residual))


if __name__ == "__main__":
    main()
