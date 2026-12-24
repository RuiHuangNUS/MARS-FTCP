#!/usr/bin/env python3
"""Plan the authors' six scenarios headless and compare with their recordings. Ends with [demo] RESULT."""
import os
import re
import statistics
import subprocess
import sys
import tempfile
import time

from evaluate import compare, occupied_cells
from scenarios import SCENARIOS

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("MARS_ROOT", "/mars")
RUNS = int(os.environ.get("RUNS", "3"))
OUT = os.environ.get("OUT_DIR") or tempfile.mkdtemp(prefix="mars_")


def run(workspace, name, prefix, *flags):
    """One planner run; returns (ok, duration, final cost, wall seconds)."""
    start = time.time()
    code = subprocess.call([sys.executable, os.path.join(HERE, "plan_once.py"),
                            os.path.join(ROOT, workspace), name, prefix, *flags],
                           env=dict(os.environ, ROS_PACKAGE_PATH="%s/%s/src:/opt/ros/noetic/share" % (ROOT, workspace)))
    with open(prefix + ".log", errors="replace") as log:
        text = log.read()
    duration = re.search(r"tmax for traj: ([-\d.e+]+)", text)
    cost = re.search(r"Final value:\s+([-\d.e+]+)", text)
    return (code == 0, float(duration.group(1)) if duration else float("nan"),
            float(cost.group(1)) if cost else float("nan"), time.time() - start)


def main():
    cells = occupied_cells(os.path.join(ROOT, "ws/src/plan_manager/pcds/map_MARS.pcd"))
    print("[demo] outputs in", OUT, flush=True)
    reference = 19.75
    part_a = True
    for i in range(RUNS):
        good, duration, cost, wall = run("ws_stock", "3x2-S2-ours", os.path.join(OUT, "stock_%d" % (i + 1)), "--stock")
        fine = good and abs(duration - reference) <= 0.05 * reference
        part_a = part_a and fine
        print("[A] stock build, released files, run %d: success %s, duration %.3f s (authors %.2f), cost %.2f, wall %.0f s -> %s"
              % (i + 1, good, duration, reference, cost, wall, "ok" if fine else "FAIL"), flush=True)
    part_b = True
    variation = {}
    for name, scenario in SCENARIOS.items():
        results = []
        for i in range(RUNS):
            prefix = os.path.join(OUT, "%s_%d" % (name, i + 1))
            good, _, cost, wall = run("ws", name, prefix)
            if not good:
                print("[B] %s run %d: planner failed" % (name, i + 1), flush=True)
                continue
            m = compare(prefix + ".csv", os.path.join(ROOT, scenario.reference), cells, scenario)
            results.append(m)
            print("[B] %s run %d: T %.2f (%.2f) s, L %.2f (%.2f) m, yaw variation %.2f (%.2f) rad, RMS pos %.3f m, "
                  "yaw %.3f rad, clearance %.2f (%.2f) m, as rectangle %.2f (%.2f) m, cost %.2f, wall %.0f s"
                  % (name, i + 1, m["T"], m["T_ref"], m["L"], m["L_ref"], m["TV"], m["TV_ref"], m["pos_rms"],
                     m["yaw_rms"], m["clear"], m["clear_ref"], m["rect"], m["rect_ref"], cost, wall), flush=True)
        if len(results) < RUNS:
            part_b = False
            continue
        med = {key: statistics.median(m[key] for m in results) for key in results[0]}
        variation[name] = med["TV"]
        checks = [abs(med["T"] / med["T_ref"] - 1) <= 0.05, abs(med["L"] / med["L_ref"] - 1) <= 0.05,
                  med["pos_rms"] <= 1.0, med["yaw_rms"] <= 0.35, med["clear"] >= 0.60]
        part_b = part_b and all(checks)
        print("[B] %s median: %s" % (name, ", ".join("B%d %s" % (k + 1, "ok" if c else "FAIL")
                                                      for k, c in enumerate(checks))), flush=True)
    part_c = True
    for pair in ("3x2-S1", "4x1-S1", "3x2-S2"):
        base, ours = variation.get(pair + "-base"), variation.get(pair + "-ours")
        fine = base is not None and ours is not None and ours <= 0.6 * base
        part_c = part_c and fine
        if base is not None and ours is not None:
            print("[C] %s yaw variation: ours %.2f / baseline %.2f = %.2f -> %s"
                  % (pair, ours, base, ours / base, "ok" if fine else "FAIL"))
    print("[demo] A %s, B %s, C %s" % tuple("ok" if part else "FAIL" for part in (part_a, part_b, part_c)))
    passed = part_a and part_b and part_c
    print("[demo] RESULT: %s" % ("PASS" if passed else "FAIL"))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
