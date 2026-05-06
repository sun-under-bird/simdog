import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration


def generate_launch_description():
    rtabmap_launch = os.path.join(
        get_package_share_directory("rtabmap_launch"),
        "launch",
        "rtabmap.launch.py",
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument("use_sim_time", default_value="true"),
            DeclareLaunchArgument("rviz", default_value="false"),
            DeclareLaunchArgument("rtabmap_viz", default_value="true"),
            DeclareLaunchArgument("localization", default_value="false"),
            DeclareLaunchArgument("delete_db_on_start", default_value="true"),
            DeclareLaunchArgument(
                "database_path",
                default_value="~/.ros/go2_d435i_rtabmap.db",
                description="RTAB-Map database path",
            ),
            DeclareLaunchArgument("rgb_topic", default_value="/d435/color/image_raw"),
            DeclareLaunchArgument("depth_topic", default_value="/d435/depth/image_raw"),
            DeclareLaunchArgument("camera_info_topic", default_value="/d435/color/camera_info"),
            IncludeLaunchDescription(
                PythonLaunchDescriptionSource(rtabmap_launch),
                launch_arguments={
                    "use_sim_time": LaunchConfiguration("use_sim_time"),
                    "rviz": LaunchConfiguration("rviz"),
                    "rtabmap_viz": LaunchConfiguration("rtabmap_viz"),
                    "localization": LaunchConfiguration("localization"),
                    "delete_db_on_start": LaunchConfiguration("delete_db_on_start"),
                    "database_path": LaunchConfiguration("database_path"),
                    "frame_id": "base_footprint",
                    "odom_frame_id": "odom",
                    "map_frame_id": "map",
                    "rgb_topic": LaunchConfiguration("rgb_topic"),
                    "depth_topic": LaunchConfiguration("depth_topic"),
                    "camera_info_topic": LaunchConfiguration("camera_info_topic"),
                    "approx_sync": "true",
                    "visual_odometry": "false",
                    "subscribe_rgbd": "false",
                    "subscribe_scan": "false",
                    "subscribe_scan_cloud": "false",
                    "queue_size": "30",
                    "qos": "2",
                    "rtabmap_args": "--RGBD/NeighborLinkRefining true --Grid/FromDepth true --Grid/RangeMax 4.0 --Grid/MaxGroundHeight 0.12 --Grid/MaxObstacleHeight 1.6",
                }.items(),
            ),
        ]
    )
