"""Compare planned trajectories with the authors' recordings (own code)."""
import csv
import math

import numpy as np


def load(path):
    """Time, x, y, yaw of a recording (columns: Time, Yaw [rad], MyYaw [deg], TransX, TransY, TransZ)."""
    with open(path, newline="") as file:
        rows = [[float(value) for value in row] for row in list(csv.reader(file))[1:] if len(row) == 6]
    data = np.array(rows)
    return data[:, 0], data[:, [3, 4, 1]]


def occupied_cells(path):
    """Centres of the occupied 1 m cells, on the same grid as GridMap3D."""
    with open(path, errors="replace") as file:
        lines = file.read().split("\n")
    first = next(i for i, line in enumerate(lines) if line.startswith("DATA")) + 1
    points = np.array([[float(v) for v in line.split()[:3]] for line in lines[first:] if len(line.split()) >= 3])
    low, high = points.min(0), points.max(0)
    index = np.minimum(np.floor(points - low).astype(int), np.ceil(high - low).astype(int) - 1)
    return np.unique(index[:, :2], axis=0) + 0.5 + low[:2]


def shape_sdf(points, width, height):
    """The analytic shape of MARS3x2 and sdRectangleLong* in Shape.hpp."""
    x, y = np.abs(points[:, 0]), -points[:, 1]
    qx, qy = x - width, y - height
    d1 = np.maximum(qx, 0) ** 2 + qy ** 2
    qx = np.where(y > 0, qx, np.hypot(x, y) - width)
    d2 = qx ** 2 + np.maximum(qy, 0) ** 2
    distance = np.sqrt(np.minimum(d1, d2))
    return np.where(np.maximum(qx, qy) < 0, -distance, distance)


def rectangle_sdf(points, width, height):
    """A plain rectangle with the same half sizes."""
    q = np.abs(points) - [width, height]
    return np.hypot(np.maximum(q[:, 0], 0), np.maximum(q[:, 1], 0)) + np.minimum(q.max(1), 0)


def clearance(states, cells, scenario, sdf=shape_sdf):
    """Smallest distance between the shape and an occupied cell centre."""
    smallest = math.inf
    for x, y, yaw in states:
        angle = yaw + math.radians(scenario.angle_deg)
        cos, sin = math.cos(angle), math.sin(angle)
        relative = (cells - [x, y]) @ np.array([[cos, -sin], [sin, cos]])
        smallest = min(smallest, sdf(relative, scenario.half_width, scenario.half_height).min())
    return smallest


def length(states):
    return np.hypot(np.diff(states[:, 0]), np.diff(states[:, 1])).sum()


def yaw_variation(states):
    return np.abs(np.diff(states[:, 2])).sum()


def compare(path, reference_path, cells, scenario):
    """Metrics of one planned trajectory and of the authors' recording, at the same fractions of the duration."""
    time, states = load(path)
    ref_time, reference = load(reference_path)
    fraction = ref_time / ref_time[-1]
    ours = np.column_stack([np.interp(fraction, time / time[-1], states[:, k]) for k in range(3)])
    difference = ours - reference
    return {
        "T": time[-1], "T_ref": ref_time[-1], "L": length(ours), "L_ref": length(reference),
        "TV": yaw_variation(ours), "TV_ref": yaw_variation(reference),
        "pos_rms": math.sqrt((difference[:, :2] ** 2).sum(1).mean()),
        "yaw_rms": math.sqrt((difference[:, 2] ** 2).mean()),
        "clear": clearance(states[::2], cells, scenario), "clear_ref": clearance(reference[::2], cells, scenario),
        "rect": clearance(states[::2], cells, scenario, rectangle_sdf),
        "rect_ref": clearance(reference[::2], cells, scenario, rectangle_sdf),
    }
