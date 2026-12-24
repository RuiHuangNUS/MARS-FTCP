#!/usr/bin/env python3
"""Run the planner node once, headless, and store its log and the planned trajectory.

usage: plan_once.py <workspace> <scenario> <output prefix> [--stock]
--stock: the unmodified build with the released start and goal file; no trajectory file is written by it.
"""
import os
import subprocess
import sys
import time

import rospy
from geometry_msgs.msg import PoseStamped
from scenarios import ABLATION, SCENARIOS

TIMEOUT = float(os.environ.get("MARS_TIMEOUT", "1500"))


def wait_for(path, words, timeout, process):
    """Wait until one of the words is in the log; return it or None."""
    end = time.time() + timeout
    while time.time() < end:
        with open(path, errors="replace") as log:
            text = log.read()
        for word in words:
            if word in text:
                return word
        if process.poll() is not None:
            return None
        time.sleep(0.2)
    return None


def main():
    workspace, name, prefix = sys.argv[1:4]
    stock = "--stock" in sys.argv
    scenario = {**SCENARIOS, **ABLATION}[name]
    package = os.path.join(workspace, "src", "plan_manager")
    binaries = os.path.join(workspace, "devel", "lib")
    config = os.path.join(package, "config", "MARS3x2.yaml")
    env = dict(os.environ)
    if not stock:
        env.update(MARS_YAW_TARGET_DEG=str(scenario.target_deg), MARS_FRONT_WEIGHT=str(scenario.front),
                   MARS_BACK_WEIGHT=str(scenario.back), MARS_TRAJ_CSV=prefix + ".csv")
    children = []
    log_path = prefix + ".log"
    with open(log_path, "w") as log, open(prefix + "_map.log", "w") as map_log:
        try:
            children.append(subprocess.Popen(["roscore"], stdout=map_log, stderr=map_log))
            while subprocess.call(["rosparam", "list"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL):
                time.sleep(0.3)
            subprocess.check_call(["rosparam", "load", config, "/plaan_manager"])
            if not stock:
                rospy.set_param("/plaan_manager/inputdata", "shapes/%s.obj" % scenario.shape)
                rospy.set_param("/plaan_manager/loadStartEnd", False)
            planner = subprocess.Popen([os.path.join(binaries, "plan_manager", "plan_manager"),
                                        "__name:=plaan_manager"], stdout=log, stderr=log, env=env)
            children.append(planner)
            children.append(subprocess.Popen(
                [os.path.join(binaries, "map_manager", "globalmap_gene_node"), "__name:=globalmap_gaene_node",
                 "_cloud_resolution:=0.6", "_map_id:=5", "_noiseScale:=0.75", "_noiseThreshold:=0.5",
                 "_read_from_pcd:=true", "_pcd_file_name:=map_MARS.pcd", "~globalmap:=/globalmap"],
                stdout=map_log, stderr=map_log, env=env))
            if not wait_for(log_path, ["init map A* --"], 120, planner):
                print("planner did not receive the map")
                return 1
            rospy.init_node("goal_sender", anonymous=True, disable_signals=True)
            publisher = rospy.Publisher("/goal", PoseStamped, queue_size=2)
            while publisher.get_num_connections() < 1:
                time.sleep(0.1)
            for point, word in ((scenario.start, "Get start position!"), (scenario.goal, "Get target position!")):
                message = PoseStamped()
                message.header.frame_id = "map"
                message.pose.position.x, message.pose.position.y = point
                message.pose.orientation.w = 1.0
                publisher.publish(message)
                if not wait_for(log_path, [word], 30, planner):
                    print("planner did not receive a goal")
                    return 1
            result = wait_for(log_path, ["tmax for traj:", "Trajectory optimization is failed", "search failed"],
                              TIMEOUT, planner)
            time.sleep(1.0)
            return 0 if result == "tmax for traj:" else 1
        finally:
            for child in reversed(children):
                child.terminate()
            for child in reversed(children):
                try:
                    child.wait(15)
                except subprocess.TimeoutExpired:
                    child.kill()


if __name__ == "__main__":
    sys.exit(main())
