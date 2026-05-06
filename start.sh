#!/bin/bash

set -e

WORKSPACE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WAIT_TIME=10

source_if_exists() {
  if [ -f "$1" ]; then
    source "$1"
  fi
}

ROS_SETUP='source_if_exists /opt/ros/humble/setup.bash; source_if_exists "$WORKSPACE_DIR/install/setup.bash"; cd "$WORKSPACE_DIR"'

# 启动 Gazebo + D435i + RTAB-Map + Navigation2。
gnome-terminal -- bash -lc "
source_if_exists() { if [ -f \"\$1\" ]; then source \"\$1\"; fi; }
WORKSPACE_DIR=\"$WORKSPACE_DIR\"
$ROS_SETUP
ros2 launch go2_config rtabmap_nav2.launch.py
exec bash
"

sleep "$WAIT_TIME"

# 单独打开键盘遥控终端，便于 RTAB-Map 建图时慢速移动机器狗。
gnome-terminal -- bash -lc "
source_if_exists() { if [ -f \"\$1\" ]; then source \"\$1\"; fi; }
WORKSPACE_DIR=\"$WORKSPACE_DIR\"
$ROS_SETUP
ros2 run teleop_twist_keyboard teleop_twist_keyboard
exec bash
"
