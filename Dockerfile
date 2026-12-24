# MARS-FTCP (Huang et al., IROS 2025): the trajectory planner (Dynamical_Trajectory), headless, ROS 1 Noetic, CPU only.
# The flight simulations (Simulation/*.ttt) need CoppeliaSim and are not covered.
#
# Build: docker build -t mars-ftcp:demo .
# Run:   docker run --rm mars-ftcp:demo
#        RUNS=1 shortens it (-e RUNS=1); -v <folder>:/results -e OUT_DIR=/results keeps the trajectories and logs.
#
# Two builds of the workspace:
#   /mars/ws_stock  the released code, built with the steps of build.sh (2 jobs), linked with the bundled lib/*.a
#   /mars/ws        docker/planner_params.patch applied: yaw target and weights from the environment (defaults as
#                   released), the trajectory written to a file, and the used part of libigl compiled from the bundled sources
FROM osrf/ros:noetic-desktop-full AS stock

# Only Ubuntu packages are needed; the ROS source of the image (snapshots.ros.org) can answer 403.
RUN rm -f /etc/apt/sources.list.d/ros1-snapshots.list \
    && apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends gfortran curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Authors' recordings for the released start and goal, only in the branch self-SVSDF (fixed commit).
WORKDIR /mars/reference_branch
RUN base=https://raw.githubusercontent.com/RuiHuangNUS/MARS-FTCP/d90ebf2/Implicit-SVSDF-Planner/Data/yaw_trans_data45%E5%BA%A6 \
    && curl -fsSL --retry 5 -o data_3x2_traj2.csv "${base}%E6%97%A0cost_traj2.csv" \
    && curl -fsSL --retry 5 -o data_3x2_traj2_ours.csv "${base}_90%20target%20cost_traj2.csv" \
    && echo "e9a332fb117db471e06f59e52a09af643bd64c106729013510d13d2cd352c0b9  data_3x2_traj2.csv" > SHA256SUMS \
    && echo "29b7a11a31209856957d5128ddcf081e663625565739b8923e750677ad9cb727  data_3x2_traj2_ours.csv" >> SHA256SUMS \
    && sha256sum -c SHA256SUMS

COPY Dynamical_Trajectory /mars/ws_stock
WORKDIR /mars/ws_stock
RUN rm -f src/utils/include/utils/lmbm.so \
    && make -C src/utils/include/utils && make -C src/utils/include/utils clean \
    && . /opt/ros/noetic/setup.sh \
    && catkin_make -j2 -DPYTHON_EXECUTABLE=/usr/bin/python3

FROM stock
COPY Dynamical_Trajectory /mars/ws
COPY docker/build_libigl.sh docker/planner_params.patch docker/demo/sdRectangleLong0.obj /tmp/
WORKDIR /mars/ws
RUN patch -p1 < /tmp/planner_params.patch \
    && rm -f src/utils/include/utils/lmbm.so \
    && /tmp/build_libigl.sh /mars/ws \
    && cp /tmp/sdRectangleLong0.obj src/plan_manager/shapes/ \
    && make -C src/utils/include/utils && make -C src/utils/include/utils clean \
    && . /opt/ros/noetic/setup.sh \
    && catkin_make -j2 -DPYTHON_EXECUTABLE=/usr/bin/python3 plan_manager globalmap_gene_node

COPY ["Simulation/trajectory_planning/3X2 trajectory data", "/mars/Simulation/trajectory_planning/3X2 trajectory data/"]
COPY ["Simulation/trajectory_planning/4X1 trajectory data", "/mars/Simulation/trajectory_planning/4X1 trajectory data/"]
COPY docker/demo /mars/demo
RUN useradd -m -u 1000 mars
USER mars
WORKDIR /home/mars
ENV PYTHONUNBUFFERED=1
ENTRYPOINT ["/mars/demo/entrypoint.sh"]
CMD ["python3", "/mars/demo/run_demo.py"]
