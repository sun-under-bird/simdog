# Go2 机器狗 D435i 仿真

本项目面向 Ubuntu 22.04 + ROS 2 Humble，提供 Unitree Go2 机器狗在 Gazebo 中使用 D435i 深度相机进行 RTAB-Map 建图，并配合 Navigation2 进行导航测试的仿真流程。

默认启动链路已经从原来的 Velodyne/LIO-SAM/NDT 流程切换为：

```text
Gazebo Go2 + D435i -> RTAB-Map RGB-D 建图 -> Nav2 路径规划/避障
```

## 主要改动

- 新增 D435i 专用模型：`go2_description/xacro/robot_d435i.xacro`
- D435i 话题统一为 `/d435/...`，包含 RGB、Depth、IR、点云和 IMU
- 新增 RTAB-Map 启动：`go2_config/launch/rtabmap_d435i.launch.py`
- 新增 Gazebo + RTAB-Map + Nav2 一体启动：`go2_config/launch/rtabmap_nav2.launch.py`
- 新增 Nav2 参数：`go2_config/config/autonomy/navigation_rtabmap.yaml`
- 优化步态、关节 PID、脚底接触和 TF，减小前进时机身/相机晃动
- `start.sh` 默认启动 D435i + RTAB-Map + Nav2 测试环境

## 环境安装

安装 ROS 2 Humble 后，建议安装以下依赖：

```bash
sudo apt update
sudo apt install \
  ros-humble-navigation2 \
  ros-humble-nav2-bringup \
  ros-humble-rtabmap-ros \
  ros-humble-rtabmap-launch \
  ros-humble-gazebo-ros2-control \
  ros-humble-gazebo-plugins \
  ros-humble-robot-localization \
  ros-humble-ros2-control \
  ros-humble-ros2-controllers \
  ros-humble-xacro \
  ros-humble-teleop-twist-keyboard
```

如果使用 `rosdep`：

```bash
sudo rosdep init
rosdep update
rosdep install --from-paths src --ignore-src -r -y
```

## 编译

```bash
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
```

## 一键启动

```bash
bash start.sh
```

脚本会打开两个终端：

- 第一个终端启动 Gazebo、D435i、RTAB-Map 和 Nav2
- 第二个终端启动 `teleop_twist_keyboard`，用于建图时慢速遥控机器狗

建议建图时使用小速度前进，避免 RGB-D 图像模糊：

```text
线速度建议 0.05 到 0.15 m/s
角速度建议 0.1 到 0.25 rad/s
```

## 手动启动

完整仿真：

```bash
source install/setup.bash
ros2 launch go2_config rtabmap_nav2.launch.py
```

虚拟机性能不足时，可以关闭 Gazebo 图形界面、RViz 和 RTAB-Map 可视化：

```bash
ros2 launch go2_config rtabmap_nav2.launch.py \
  gui:=false headless:=true rviz:=false rtabmap_viz:=false
```

只启动 Gazebo + D435i：

```bash
ros2 launch go2_config gazebo_d435i.launch.py
```

只启动 RTAB-Map：

```bash
ros2 launch go2_config rtabmap_d435i.launch.py
```

## D435i 话题

常用话题如下：

```text
/d435/color/image_raw
/d435/color/camera_info
/d435/depth/image_raw
/d435/depth/camera_info
/d435/depth/color/points
/d435/imu/data
```

RTAB-Map 默认使用 RGB-D 图像和机器人里程计：

```text
RGB:   /d435/color/image_raw
Depth: /d435/depth/image_raw
Info:  /d435/color/camera_info
Odom:  odom -> base_footprint
Map:   map -> odom
```

## 保存地图

RTAB-Map 数据库默认保存到：

```bash
~/.ros/go2_d435i_rtabmap.db
```

保存 Nav2 使用的 2D 栅格地图：

```bash
bash save_Map.sh my_go2_map
```

会生成：

```text
my_go2_map.yaml
my_go2_map.pgm
```

## 使用已有 RTAB-Map 数据库导航

如果已经完成建图，并希望基于已有数据库定位导航：

```bash
ros2 launch go2_config rtabmap_nav2.launch.py \
  localization:=true \
  delete_db_on_start:=false \
  database_path:=~/.ros/go2_d435i_rtabmap.db
```

## 晃动优化说明

本项目对前进晃动作了几类处理：

- 降低步态速度、摆腿高度和落脚深度，减小机身周期性起伏
- 增加关节阻尼和控制器 D 项，降低前进时的弹跳
- 关闭腿部自碰撞，避免 Gazebo 内部碰撞导致抖动
- 调整脚底接触参数，减少脚底粘滑切换
- 启用 `odom -> base_footprint` EKF，并将建图/导航基准放在 `base_footprint`
- 将 `base_footprint -> base_link` 姿态约束为二维，减少相机跟随机身俯仰导致的建图抖动

如果还觉得晃动明显，可以继续把 `go2_config/config/gait/gait.yaml` 中的速度调低，尤其是：

```yaml
max_linear_velocity_x
max_angular_velocity_z
swing_height
stance_duration
```
