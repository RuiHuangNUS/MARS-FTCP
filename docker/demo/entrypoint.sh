#!/bin/bash
# Sources ROS and runs the given command.
set -e
source /opt/ros/noetic/setup.bash
exec "$@"
