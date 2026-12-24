#!/usr/bin/env python3
"""For information only: each scenario with both, one or none of the two yaw terms, one run each."""
import os
import tempfile

from evaluate import compare, occupied_cells
from run_demo import ROOT, run
from scenarios import ABLATION, SCENARIOS


def main():
    out = os.environ.get("OUT_DIR") or tempfile.mkdtemp(prefix="mars_")
    cells = occupied_cells(os.path.join(ROOT, "ws/src/plan_manager/pcds/map_MARS.pcd"))
    for pair in ("3x2-S1", "4x1-S1", "3x2-S2"):
        for kind in ("base", "front", "back", "ours"):
            name = pair + "-" + kind
            scenario = {**SCENARIOS, **ABLATION}[name]
            prefix = os.path.join(out, "ablation_" + name)
            good, duration, cost, _ = run("ws", name, prefix)
            if not good:
                print("%s: planner failed" % name, flush=True)
                continue
            m = compare(prefix + ".csv", os.path.join(ROOT, scenario.reference), cells, scenario)
            print("%s: front %.1f back %.1f | T %.2f s, L %.2f m, yaw variation %.2f rad, clearance %.2f m, cost %.2f"
                  % (name, scenario.front, scenario.back, duration, m["L"], m["TV"], m["clear"], cost), flush=True)


if __name__ == "__main__":
    main()
