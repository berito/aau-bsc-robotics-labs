"""
Run the robots and draw their communication graph in RViz. Two robots are connected when they
are at most `radius` apart. Drive the robots with their /<name>/cmd_vel topics or with
teleop_twist_keyboard, and change the radius while it runs:

    ros2 param set /comm_graph radius 4.0

Usage:
    ros2 launch multi_robot graph.launch.py radius:=3.0
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

from multi_robot.launch_utils import default_robots_file, load_robots


def launch_setup(context):
    names = [r["name"] for r in load_robots(LaunchConfiguration("robots_file").perform(context))]
    return [Node(
        package="multi_robot",
        executable="comm_graph.py",
        name="comm_graph",
        parameters=[{
            "robots": names,
            "radius": ParameterValue(LaunchConfiguration("radius"), value_type=float),
            "use_sim_time": True,
        }],
        output="screen",
    )]


def generate_launch_description():
    pkg_share = get_package_share_directory("multi_robot")

    simulation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(pkg_share, "launch", "robots.launch.py")),
        launch_arguments={
            "robots_file": LaunchConfiguration("robots_file"),
            "gui": LaunchConfiguration("gui"),
            "rviz": LaunchConfiguration("rviz"),
        }.items(),
    )

    return LaunchDescription([
        DeclareLaunchArgument("robots_file", default_value=default_robots_file(),
                              description="YAML file with the robots and their start poses"),
        DeclareLaunchArgument("gui", default_value="true", description="Open the Gazebo window"),
        DeclareLaunchArgument("rviz", default_value="true", description="Open RViz"),
        DeclareLaunchArgument("radius", default_value="3.0",
                              description="Communication radius in m"),
        simulation,
        OpaqueFunction(function=launch_setup),
    ])
