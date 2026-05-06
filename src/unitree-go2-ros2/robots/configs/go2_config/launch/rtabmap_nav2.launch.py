import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, TimerAction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    go2_config_share = get_package_share_directory("go2_config")

    gazebo_launch = os.path.join(go2_config_share, "launch", "gazebo_d435i.launch.py")
    rtabmap_launch = os.path.join(go2_config_share, "launch", "rtabmap_d435i.launch.py")
    nav2_launch = os.path.join(
        get_package_share_directory("nav2_bringup"),
        "launch",
        "navigation_launch.py",
    )
    nav2_params = os.path.join(
        go2_config_share,
        "config",
        "autonomy",
        "navigation_rtabmap.yaml",
    )
    rviz_config = os.path.join(
        get_package_share_directory("champ_navigation"),
        "rviz",
        "navigation.rviz",
    )

    use_sim_time = LaunchConfiguration("use_sim_time")
    delayed_start = LaunchConfiguration("delayed_start")

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gazebo_launch),
        condition=IfCondition(LaunchConfiguration("start_gazebo")),
        launch_arguments={
            "use_sim_time": use_sim_time,
            "gui": LaunchConfiguration("gui"),
            "headless": LaunchConfiguration("headless"),
            "world": LaunchConfiguration("world"),
            "rviz": "false",
        }.items(),
    )

    rtabmap = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(rtabmap_launch),
        condition=IfCondition(LaunchConfiguration("start_rtabmap")),
        launch_arguments={
            "use_sim_time": use_sim_time,
            "rviz": "false",
            "rtabmap_viz": LaunchConfiguration("rtabmap_viz"),
            "localization": LaunchConfiguration("localization"),
            "delete_db_on_start": LaunchConfiguration("delete_db_on_start"),
            "database_path": LaunchConfiguration("database_path"),
        }.items(),
    )

    nav2 = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(nav2_launch),
        condition=IfCondition(LaunchConfiguration("start_nav2")),
        launch_arguments={
            "use_sim_time": use_sim_time,
            "params_file": nav2_params,
            "autostart": "true",
        }.items(),
    )

    rviz = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="screen",
        condition=IfCondition(LaunchConfiguration("rviz")),
        arguments=["-d", rviz_config],
        parameters=[{"use_sim_time": use_sim_time}],
    )

    return LaunchDescription(
        [
            DeclareLaunchArgument("use_sim_time", default_value="true"),
            DeclareLaunchArgument("start_gazebo", default_value="true"),
            DeclareLaunchArgument("start_rtabmap", default_value="true"),
            DeclareLaunchArgument("start_nav2", default_value="true"),
            DeclareLaunchArgument("gui", default_value="true"),
            DeclareLaunchArgument("headless", default_value="false"),
            DeclareLaunchArgument(
                "world",
                default_value=os.path.join(go2_config_share, "worlds", "my.world"),
            ),
            DeclareLaunchArgument("rviz", default_value="true"),
            DeclareLaunchArgument("rtabmap_viz", default_value="false"),
            DeclareLaunchArgument("localization", default_value="false"),
            DeclareLaunchArgument("delete_db_on_start", default_value="true"),
            DeclareLaunchArgument(
                "database_path",
                default_value="~/.ros/go2_d435i_rtabmap.db",
            ),
            DeclareLaunchArgument(
                "delayed_start",
                default_value="8.0",
                description="Seconds to wait for Gazebo sensors and TF before RTAB-Map/Nav2",
            ),
            gazebo,
            TimerAction(period=delayed_start, actions=[rtabmap, nav2, rviz]),
        ]
    )
