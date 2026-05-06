import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    config_pkg_share = FindPackageShare(package="go2_config").find("go2_config")
    descr_pkg_share = FindPackageShare(package="go2_description").find("go2_description")

    joints_config = os.path.join(config_pkg_share, "config", "joints", "joints.yaml")
    gait_config = os.path.join(config_pkg_share, "config", "gait", "gait.yaml")
    links_config = os.path.join(config_pkg_share, "config", "links", "links.yaml")
    default_model_path = os.path.join(descr_pkg_share, "xacro", "robot_d435i.xacro")
    default_world_path = os.path.join(config_pkg_share, "worlds", "my.world")

    bringup_ld = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("champ_bringup"),
                "launch",
                "bringup.launch.py",
            )
        ),
        launch_arguments={
            "description_path": LaunchConfiguration("description_path"),
            "joints_map_path": joints_config,
            "links_map_path": links_config,
            "gait_config_path": gait_config,
            "use_sim_time": LaunchConfiguration("use_sim_time"),
            "robot_name": LaunchConfiguration("robot_name"),
            "gazebo": "true",
            "lite": LaunchConfiguration("lite"),
            "rviz": LaunchConfiguration("rviz"),
            "joint_controller_topic": "joint_group_effort_controller/joint_trajectory",
            "hardware_connected": "false",
            "publish_foot_contacts": "false",
            "publish_odom_tf": "true",
            "orientation_from_imu": "true",
        }.items(),
    )

    gazebo_ld = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("champ_gazebo"),
                "launch",
                "gazebo.launch.py",
            )
        ),
        launch_arguments={
            "use_sim_time": LaunchConfiguration("use_sim_time"),
            "robot_name": LaunchConfiguration("robot_name"),
            "description_path": LaunchConfiguration("description_path"),
            "world": LaunchConfiguration("world"),
            "lite": LaunchConfiguration("lite"),
            "world_init_x": LaunchConfiguration("world_init_x"),
            "world_init_y": LaunchConfiguration("world_init_y"),
            "world_init_z": LaunchConfiguration("world_init_z"),
            "world_init_heading": LaunchConfiguration("world_init_heading"),
            "gui": LaunchConfiguration("gui"),
            "headless": LaunchConfiguration("headless"),
        }.items(),
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "use_sim_time",
                default_value="true",
                description="Use simulation clock",
            ),
            DeclareLaunchArgument(
                "rviz",
                default_value="false",
                description="Launch robot description RViz",
            ),
            DeclareLaunchArgument(
                "robot_name",
                default_value="go2",
                description="Gazebo entity name",
            ),
            DeclareLaunchArgument("lite", default_value="false"),
            DeclareLaunchArgument(
                "description_path",
                default_value=default_model_path,
                description="Go2 D435i xacro model",
            ),
            DeclareLaunchArgument(
                "world",
                default_value=default_world_path,
                description="Gazebo world",
            ),
            DeclareLaunchArgument("gui", default_value="true"),
            DeclareLaunchArgument("headless", default_value="false"),
            DeclareLaunchArgument("world_init_x", default_value="3.0"),
            DeclareLaunchArgument("world_init_y", default_value="0.0"),
            DeclareLaunchArgument("world_init_z", default_value="0.28"),
            DeclareLaunchArgument("world_init_heading", default_value="0.0"),
            bringup_ld,
            gazebo_ld,
        ]
    )
