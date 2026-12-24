---
venue: IROS
year: 2025
repo: RuiHuangNUS__MARS-FTCP
url: https://github.com/RuiHuangNUS/MARS-FTCP
commit: 9c59c47
paper: "MARS-FTCP: Robust Fault-Tolerant Control and Agile Trajectory Planning for Modular Aerial Robot Systems"
languages: C++, Fortran, Python
ros: ROS 1 Noetic
upstream_docker: none
replication_files: Dockerfile, .dockerignore, docker/planner_params.patch, docker/build_libigl.sh, docker/demo/run_demo.py, docker/demo/plan_once.py, docker/demo/evaluate.py, docker/demo/scenarios.py, docker/demo/ablation.py, docker/demo/check_equations.py, docker/demo/entrypoint.sh, docker/demo/sdRectangleLong0.obj
base_image: osrf/ros:noetic-desktop-full
gpu_required: "no"
data: "bundled (map, start and goal, four recorded trajectories); two more recordings downloaded from the authors' branch self-SVSDF"
demo: "trajectory planner, headless: the released 3x2 configuration, then the 3x2 and 4x1 trajectories of Fig. 6 and one more 3x2 pair, with and without the yaw terms, compared with the authors' recordings"
run_command: "docker build -t osrr/ruihuangnus__mars-ftcp:demo . && docker run --rm osrr/ruihuangnus__mars-ftcp:demo"
result: partial
result_detail: "Planner reproduced: all four trajectories of Fig. 6 (3x2 and 4x1, SVSDF baseline and ours) and a second 3x2 pair agree with the authors' csv files within 0.01 m RMS in 30 of 36 runs (the other six differ by 0.05 to 0.98 m RMS); yaw variation falls to 0.26, 0.35 and 0.33 to 0.35 of the baseline (recordings 0.26, 0.35, 0.33). [demo] RESULT: PASS. Not covered: fault-tolerant control and tracking errors (Tables I and II, Figs. 3 to 5), which need CoppeliaSim, whose download asks to accept licence terms"
fixes: "gfortran added; expired ROS package source removed from the base image; yaw target and weights read from environment variables in a patched copy (released values as defaults), because only the 3x2 'ours' setting is released; trajectory written to csv; used part of libigl compiled from the bundled sources instead of the prebuilt lib/*.a; own box mesh for 4x1 (drawing only); no upstream file edited"
image_size: 4.89 GB
build_minutes: 8
work_minutes: 60
date: "2026-12-24"
---

## Summary

Partial. The repository has two parts: a trajectory planner in ROS 1, and CoppeliaSim scenes for the flights.

The planner builds and runs without a display. It reproduces all four trajectories of Fig. 6 and a second pair of
recordings from another branch of the authors. In 30 of 36 runs, the trajectory agrees with the authors' csv file
within 0.01 m RMS. The other six runs stop at a somewhat different solution (0.05 to 0.98 m RMS). The paper's claim for this part, less yaw motion with the
dynamics-aware terms, holds: the total yaw variation falls to about one third or less of the baseline.

The flights were not run. The CoppeliaSim download page asks to accept licence terms, and we do not
accept licences. The fault-tolerant control and all tracking errors of the paper (Tables I and II) are therefore not checked.

## Repository

- `Dynamical_Trajectory/`: catkin workspace based on Implicit-SVSDF-Planner (reference [6] of the paper, the baseline).
  A* over 1 m cells with 18 yaw steps, then L-BFGS, then LMBM (Fortran) on the swept-volume distance.
- `Simulation/`: CoppeliaSim 4.6 scenes (`.ttt`, binary) and four planned trajectories: 3x2 and 4x1, each with the
  baseline (`data_*.csv`) and with the authors' method (`data_*_ours.csv`).
- Only one configuration is released for the planner: `run_MARS3x2.launch`, 3x2, authors' method. There is no launch
  file for 4x1 or for the baseline. The shape class for 4x1 (`sdRectangleLong0`) is there, its mesh is not.
- Columns of the csv files: `Time` [s], `Yaw` [rad], `MyYaw` = yaw times 57.63 (nearly degrees; 180/pi is 57.30),
  `TransX`, `TransY` [m], `TransZ` always 0.
- The branch `self-SVSDF` has the same four files under names that give the settings: "no cost" for the baseline, target
  yaw 90 degrees for 3x2 and 45 degrees for 4x1. It has two more (`traj2`), for the released start and goal.
- Branches read: `main`, `orientation_test`, `self-SVSDF`. No releases. One open issue (#1, an invitation to publish on
  Hugging Face), no closed ones (24 December 2026).

## Steps

1. Read the paper (text and page images), the code, all branches and the issues.
2. Measured the recordings. Of the 10 versions of the map in the repository history, only the released one is free of
   collisions for all recordings. This confirmed shape, orientation and map.
3. Wrote the pass criterion before the first build (the recordings had been measured, no output of ours existed):
   - A: released code and configuration, 3 of 3 runs successful, duration within 5 % of the recording (19.75 s).
   - B: six scenarios, median of 3 runs against the recording: duration and path length within 5 %, RMS position
     difference at most 1.0 m (one map cell) and yaw at most 0.35 rad (one yaw step) at equal fraction of the
     duration, clearance of the planner's shape to the occupied cell centres at least 0.60 m.
   - C: yaw variation of "ours" at most 0.6 of the baseline in each of the three pairs.
   - PASS needs all three. Without the flights, the result can be `partial` at most.
4. Built the released workspace with the steps of `build.sh` (2 jobs instead of 4). Only `gfortran` was missing.
5. Built a second copy with a small patch, to set the yaw target and weights and to write the trajectory to a file.
6. Replaced the prebuilt libraries (next section). Two attempts failed first:
   - libigl used as headers only: `'all' is not a member of 'Eigen'`; that code needs Eigen 3.4, Ubuntu 20.04 has 3.3.7.
   - `catkin_make --only-pkg-with-deps plan_manager`: `traj_utils/PolyTraj.h: No such file or directory`. The two
     needed targets are now named instead.
7. Ran the demo twice (18 runs of the planner on the recordings each time, plus 3 of the released build). Both PASS.
8. Ran the authors' launch file as in the README, with RViz and the pygame monitor on a virtual display. The nodes start, the
   trajectory is drawn, and the final cost is 251.3594, as in the headless runs. RViz reports one missing plugin
   (`jsk_rviz_plugin/OverlayText`), which has no effect on the planner.
9. For information: ran the scenarios with only one of the two yaw terms, and evaluated Eqs. (1), (7) and (8) with own code.
10. Before the pull request: repeated step 9 to have four runs per setting, tested why runs differ, and tested a later sample in the
    back-end yaw term (scratch copy, not in the image).

### Prebuilt libraries

- `lib/` has 26 static libraries, all given to the linker. The linker map shows that only `libigl.a` is used, and of it
  44 object files. The planner node links them; the other libraries contribute nothing.
- The sources of these 44 files are in the workspace (`utils/include/igl`). `docker/build_libigl.sh` compiles them, and
  `/mars/ws` uses only the result. The released configuration gives the same cost, 251.36, with both builds.
- The Fortran library `lmbm.so` is compiled from source by `build.sh`, and also here.

## Result

Excerpt of the second demo run, with the command below (values of the authors' recordings in brackets):

```
[A] stock build, released files, run 3: success True, duration 19.750 s (authors 19.75), cost 251.36, wall 13 s -> ok
[B] 3x2-S1-base run 3: T 25.29 (25.29) s, L 74.25 (74.25) m, yaw variation 18.29 (18.29) rad, RMS pos 0.006 m, yaw 0.002 rad, clearance 0.63 (0.63) m, as rectangle 0.38 (0.38) m, cost 116.78, wall 17 s
[B] 3x2-S1-ours run 3: T 24.35 (24.35) s, L 74.39 (74.39) m, yaw variation 4.77 (4.77) rad, RMS pos 0.002 m, yaw 0.000 rad, clearance 0.69 (0.69) m, as rectangle 0.37 (0.37) m, cost 289.54, wall 15 s
[B] 4x1-S1-base run 3: T 21.92 (21.91) s, L 69.23 (69.23) m, yaw variation 6.64 (6.64) rad, RMS pos 0.007 m, yaw 0.001 rad, clearance 0.69 (0.69) m, as rectangle 0.66 (0.66) m, cost 99.03, wall 18 s
[B] 4x1-S1-ours run 3: T 24.08 (24.07) s, L 72.26 (72.26) m, yaw variation 2.30 (2.30) rad, RMS pos 0.004 m, yaw 0.000 rad, clearance 0.70 (0.70) m, as rectangle 0.70 (0.70) m, cost 160.43, wall 13 s
[C] 3x2-S1 yaw variation: ours 4.77 / baseline 18.29 = 0.26 -> ok
[C] 4x1-S1 yaw variation: ours 2.30 / baseline 6.64 = 0.35 -> ok
[C] 3x2-S2 yaw variation: ours 3.41 / baseline 9.82 = 0.35 -> ok
[demo] A ok, B ok, C ok
[demo] RESULT: PASS
```

S1 is the start and goal of Fig. 6; S2 is the start and goal of the released launch file. Both demo runs together, 6 runs
per scenario; a run counts as "same" when the RMS position difference is below 0.01 m:

| Scenario | Recorded duration | Ours, lowest to highest | Largest RMS position difference | Same as recording |
| --- | --- | --- | --- | --- |
| 3x2, S1, baseline (Fig. 6b) | 25.29 s | 25.29 s | 0.006 m | 6 of 6 |
| 3x2, S1, ours (Fig. 6a) | 24.35 s | 24.35 to 24.50 s | 0.248 m | 5 of 6 |
| 4x1, S1, baseline (Fig. 6c) | 21.91 s | 21.83 to 21.92 s | 0.046 m | 5 of 6 |
| 4x1, S1, ours (Fig. 6d) | 24.07 s | 24.08 s | 0.004 m | 6 of 6 |
| 3x2, S2, baseline | 19.61 s | 19.61 to 20.46 s | 0.978 m | 4 of 6 |
| 3x2, S2, ours | 19.75 s | 19.49 to 19.75 s | 0.515 m | 4 of 6 |

- The few millimetres left in the "same" runs come from comparing at equal fraction of the duration, as the recordings end
  up to 0.01 s earlier. At equal time, the 17 "same" runs of the first demo run differ from the recordings by at
  most 0.00004 m and 0.00002 rad. The csv files of the second demo run were not kept, so this was not checked there.
- The optimiser does not always stop at the same solution. The cause is the order of a parallel sum: the cost function adds up the
  points in the order in which the threads finish (6 threads, `threads_num` in `MARS3x2.yaml`), so the rounding differs. Tested with
  3x2, S2, baseline, 5 runs each: with 6 threads, 4 runs were equal to the recording and one was not (20.07 s); with 1 thread, all 5 csv files
  were identical; with 6 threads and the sum taken in the order of the points (scratch copy), all 5 were identical again, and equal to
  the files with 1 thread. This repeatable solution is not the recorded one: 19.77 s instead of 19.61 s, up to 0.65 m away.
- A third demo run, from a new build without cache of the pull request branch, also gives PASS: 15 of 18 runs agree with the recordings to better than
  0.1 mm at the sample times. The other three (3x2, S1, baseline: 25.01 s; 3x2, S2, baseline: 20.07 s; 3x2, S2, ours: 19.55 s) are other solutions.
- One of the six 3x2, S2, baseline runs has a yaw difference of 0.48 rad, above the limit; the criterion uses the median.
- Our plot of the four S1 trajectories shows the same paths and attitudes as Fig. 6.

### For information, not part of the criterion

Yaw variation [rad] with each yaw term alone, four runs per setting (`ablation.py`), median and range:

| Scenario | None (baseline) | Front end only | Back end only | Both (ours) |
| --- | --- | --- | --- | --- |
| 3x2, S1 | 18.29 (all runs) | 4.72 (all runs) | 21.43 (17.07 to 21.43) | 4.77 (4.57 to 4.97) |
| 4x1, S1 | 6.64 (6.64 to 6.67) | 2.09 (1.92 to 2.46) | 4.12 (all runs) | 2.30 (all runs) |
| 3x2, S2 | 9.42 (8.80 to 9.82) | 3.35 (3.35 to 3.42) | 11.17 (10.65 to 11.70) | 3.24 (all runs) |

The A* front end alone gives the reduction in all three pairs. The back-end term alone reduces the yaw variation for 4x1 (to 0.62 of the
baseline), but not clearly for 3x2 (0.93 to 1.17 of the baseline for S1, higher in all four runs for S2).

Equations, with own code from the paper (`check_equations.py`):

- Eqs. (7) and (8): the ten optimal values and angles noted in the authors' script are reproduced to all digits (for
  example 4x1: -226.2742 at 45 degrees; 3x2: -297.6 at 0 degrees).
- Eq. (1): reallocated thrust of the healthy units, where 1 is the weight of one unit. The highest value is 1.50 for 3x2
  with unit 2 failed, 1.80 with unit 3, 2.10 with units 2 and 4, 1.50 with 2 and 5 or 3 and 4; 1.57 for 4x1 with
  unit 3, 2.33 with unit 4. This is a static balance. It does not test the controller.

## How to reproduce

```bash
git clone -b osrr-replication https://github.com/OpenSourceRoboticsRepos/RuiHuangNUS__MARS-FTCP.git
cd RuiHuangNUS__MARS-FTCP
docker build -t osrr/ruihuangnus__mars-ftcp:demo .
docker run --rm osrr/ruihuangnus__mars-ftcp:demo
```

The demo takes about 6 minutes with 2 CPU cores; `-e RUNS=1` makes it shorter, but then one run that
stops at another solution can give FAIL. To keep the trajectories and logs, add
`--user "$(id -u):$(id -g)" -e HOME=/results -v "$PWD/results:/results" -e OUT_DIR=/results` with an existing folder `results`.
The two information checks:

```bash
docker run --rm osrr/ruihuangnus__mars-ftcp:demo python3 /mars/demo/ablation.py   # one run per setting, repeat for more
docker run --rm osrr/ruihuangnus__mars-ftcp:demo python3 /mars/demo/check_equations.py
```

## Limitations / notes

- Not covered: Table I (errors with rotor failures), Table II (tracking errors on the planned trajectories), Fig. 3
  (reallocation), Figs. 4 and 5 (self-reconfiguration), and the real flights. They need CoppeliaSim 4.6. It was neither
  downloaded nor replaced by another simulator.
- The settings of the baseline and of 4x1 are not in the released launch files. They were taken from the file names in the
  branch `self-SVSDF` and confirmed by the match with the recordings. "Baseline" means both yaw weights 0.
- Back-end yaw term (`back_end_optimizer.hpp`, lines 384 and 385): `delta_x` and `delta_y` subtract `getPos(i)` from itself,
  so they are always 0 and the flight direction does not enter. For the 90 degree target, the term is 0.5 times the
  absolute value of the summed yaw. It is added to the cost (line 433), but not to the gradient: `gradByPoints` and `gradByTimes` are
  computed without it. All commits with this term, in all branches, have the same two lines; the branch `self-SVSDF` has no yaw term in the
  back end. As the released code gives the recordings, this is a question to the authors and not a fault.
- For information: with the sample 0.1 s later in both lines (scratch copy, 3 identical runs per pair), "ours" flies longer and turns a little
  more: 26.96 s and 6.48 rad (3x2, S1), 26.36 s and 2.63 rad (4x1, S1), 21.19 s and 3.78 rad (3x2, S2), against 24.35 s and 4.77 rad, 24.08 s and
  2.30 rad, 19.75 s and 3.24 rad. The yaw variation is still 0.35 to 0.40 of the baseline.
- In the recordings with the method, the yaw relative to the flight direction does not stay at the target: the median is 122 and 136
  degrees for 3x2 (target 90) and 103 for 4x1 (target 45), in our reading of the angle convention. The terms mainly
  reduce yaw motion: the highest yaw rate is 0.33 to 0.39 rad/s, against 0.64 to 1.35 rad/s for the baseline.
- The distance function used for `MARS3x2` and `sdRectangleLong0` has a half disc on one side instead of a full rectangle.
  Measured as plain rectangles, the smallest clearance to a cell centre is 0.37 m for 3x2 and 0.66 m for 4x1. The cells are 1 m
  wide, so a corner of the drawn 3x2 rectangle can enter the edge of an occupied cell.
- Best angle and target: in Eqs. (7) and (8), 3x2 is best with its sides along the axes (0 or 90 degrees, -297.6) and nearly worst at 45 degrees
  (-282.8); 4x1 is best at 45 degrees. Rows and columns exchanged (2x3, 1x4) give the same values. In the planner, the target together with the turn in
  the shape class (45 degrees for `MARS3x2`, 90 for `sdRectangleLong0`) puts the long side 45 degrees from the flight direction in both
  cases. If the axes of Eq. (7) are along and across the flight, this agrees with the best angle for 4x1, but not for 3x2. A further recording in
  the branch `self-SVSDF`, for a shape turned by 90 degrees according to its name, would fit (long side across the flight). We may be missing a
  convention, so this is a question to the authors.
- `/mars/ws_stock` in the image is the released code with the prebuilt libraries; only check A uses it. B and C use the
  patched copy. With the default settings, the two give the same cost.
- Two CPU cores were used, on a shared machine, so times are only indicative. No GPU was used.

## Reviewer note (2026-12-24)

The 18 trajectories of the first demo run were compared with the authors' csv files again with a separate script. At the sample times of the recordings, 17 of 18 agree to
better than 0.1 mm and 0.0001 rad over the whole flight; the other one (3x2, S1, ours, run 1) is a different local solution (24.50 s instead of 24.35 s). Duration, path length and
yaw variation (18.29 / 4.77, 6.64 / 2.30, 9.82 / 3.24 rad) are the same as in the recordings. Lines 384 and 385 of `back_end_optimizer.hpp` read as described above.
The planner half of the paper is reproduced; the control half (Tables I and II, Figs. 3 to 5) was not run, so the result is **partial**.
