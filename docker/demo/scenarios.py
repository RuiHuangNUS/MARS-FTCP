"""Scenarios of the authors' recordings: shape, start, goal, yaw weights and reference file."""
import collections

Scenario = collections.namedtuple(
    "Scenario", "shape angle_deg half_width half_height start goal target_deg front back reference")

S1 = ((2.5, 5.508), (24.5, 59.508))
S2 = ((2.7598, 6.90188), (25.4209, 41.7174))  # trajectory_MARS3x2.txt of the released launch
BASE, OURS = (0.0, 0.0), (1.0, 0.5)  # weights of the yaw terms: front end, back end
SIM = "Simulation/trajectory_planning/"


def _scenario(shape, line, target, weights, reference):
    angle, width, height = {"MARS3x2": (45.0, 2.8, 1.4), "sdRectangleLong0": (90.0, 2.4, 0.6)}[shape]
    return Scenario(shape, angle, width, height, line[0], line[1], target, weights[0], weights[1], reference)


SCENARIOS = {
    "3x2-S1-base": _scenario("MARS3x2", S1, 90.0, BASE, SIM + "3X2 trajectory data/data_3x2.csv"),
    "3x2-S1-ours": _scenario("MARS3x2", S1, 90.0, OURS, SIM + "3X2 trajectory data/data_3x2_ours.csv"),
    "4x1-S1-base": _scenario("sdRectangleLong0", S1, 45.0, BASE, SIM + "4X1 trajectory data/data_4x1.csv"),
    "4x1-S1-ours": _scenario("sdRectangleLong0", S1, 45.0, OURS, SIM + "4X1 trajectory data/data_4x1_ours.csv"),
    "3x2-S2-base": _scenario("MARS3x2", S2, 90.0, BASE, "reference_branch/data_3x2_traj2.csv"),
    "3x2-S2-ours": _scenario("MARS3x2", S2, 90.0, OURS, "reference_branch/data_3x2_traj2_ours.csv"),
}

# For information (ablation.py): only one of the two yaw terms. Compared with the recording of "ours".
ABLATION = {}
for _pair in ("3x2-S1", "4x1-S1", "3x2-S2"):
    _ours = SCENARIOS[_pair + "-ours"]
    ABLATION[_pair + "-front"] = _ours._replace(back=0.0)
    ABLATION[_pair + "-back"] = _ours._replace(front=0.0)
