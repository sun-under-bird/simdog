#!/bin/bash

set -e

MAP_NAME="${1:-go2_rtabmap}"

if [ -f /opt/ros/humble/setup.bash ]; then
  source /opt/ros/humble/setup.bash
fi

if [ -f install/setup.bash ]; then
  source install/setup.bash
fi

# 保存 RTAB-Map 发布的 2D /map，数据库默认保存在 ~/.ros/go2_d435i_rtabmap.db。
ros2 run nav2_map_server map_saver_cli -f "$MAP_NAME" --ros-args -p save_map_timeout:=10.0
