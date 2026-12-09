"""
Run the robots and send each one to the goal in config/robots.yaml.

mode:=central   one node drives all the robots
mode:=onboard   each robot runs its own node

Usage:
    ros2 launch multi_robot goals.launch.py
    ros2 launch multi_robot goals.launch.py mode:=onboard
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction,
                            TimerAction)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

from multi_robot.launch_utils import default_robots_file, load_robots


def launch_setup(context):
    robots = [r for r in load_robots(LaunchConfiguration("robots_file").perform(context))
              if r["goal"] is not None]
    mode = LaunchConfiguration("mode").perform(context)
    if mode not in ("central", "onboard"):
        raise RuntimeError(f"mode must be central or onboard, not '{mode}'")

    if mode == "central":
        controllers = [Node(
            package="multi_robot",
            executable="central_controller.py",
            parameters=[{
                "robots": [r["name"] for r in robots],
                "goals": [value for r in robots for value in r["goal"]],
                "use_sim_time": True,
            }],
            output="screen",
        )]
    else:
        controllers = [Node(
            package="multi_robot",
            executable="robot_controller.py",
            namespace=r["name"],
            parameters=[{"goal_x": r["goal"][0], "goal_y": r["goal"][1], "use_sim_time": True}],
            output="screen",
        ) for r in robots]

    # The robots move once the Gazebo and RViz windows have had time to open
    return [TimerAction(period=LaunchConfiguration("start_delay"), actions=controllers)]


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
                              description="YAML file with the robots, their start poses and goals"),
        DeclareLaunchArgument("gui", default_value="true", description="Open the Gazebo window"),
        DeclareLaunchArgument("rviz", default_value="true", description="Open RViz"),
        DeclareLaunchArgument("mode", default_value="central",
                              description="central: one node for all robots; onboard: a node on each"),
        DeclareLaunchArgument("start_delay", default_value="15.0",
                              description="Seconds before the robots start to move, for Gazebo "
                                          "and RViz to open"),
        simulation,
        OpaqueFunction(function=launch_setup),
    ])
