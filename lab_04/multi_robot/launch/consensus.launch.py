"""
Run the robots with the consensus algorithm on each robot, the communication graph in RViz, and
the distances between the robots written to a CSV file.

The robots gather when the graph is connected, and split into groups when it is not. Change the
radius while it runs with `ros2 param set /comm_graph radius 4.0` and, for the robots'
algorithm, `ros2 param set /robot1/consensus radius 4.0` (one command per robot); or start again
with another `radius:=`.

Usage:
    ros2 launch multi_robot consensus.launch.py radius:=5.0
    ros2 run multi_robot plot_distances.py distances.csv
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction,
                            TimerAction)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

from multi_robot.launch_utils import default_robots_file, load_robots


def launch_setup(context):
    names = [r["name"] for r in load_robots(LaunchConfiguration("robots_file").perform(context))]
    radius = ParameterValue(LaunchConfiguration("radius"), value_type=float)
    spacing = ParameterValue(LaunchConfiguration("spacing"), value_type=float)

    nodes = [
        Node(
            package="multi_robot",
            executable="comm_graph.py",
            name="comm_graph",
            parameters=[{"robots": names, "radius": radius, "use_sim_time": True}],
            output="screen",
        ),
        Node(
            package="multi_robot",
            executable="distance_logger.py",
            name="distance_logger",
            parameters=[{"robots": names, "output": LaunchConfiguration("distances_file"),
                         "use_sim_time": True}],
            output="screen",
        ),
    ]
    consensus = [Node(
        package="multi_robot",
        executable="consensus.py",
        name="consensus",
        namespace=name,
        parameters=[{"robots": names, "radius": radius, "spacing": spacing, "use_sim_time": True}],
        output="screen",
    ) for name in names]

    # The robots move once the Gazebo and RViz windows have had time to open
    nodes.append(TimerAction(period=LaunchConfiguration("start_delay"), actions=consensus))
    return nodes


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
        DeclareLaunchArgument("radius", default_value="5.0",
                              description="Communication radius in m"),
        DeclareLaunchArgument("spacing", default_value="1.2",
                              description="Distance in m the robots keep from each other"),
        DeclareLaunchArgument("start_delay", default_value="15.0",
                              description="Seconds before the robots start to move, for Gazebo "
                                          "and RViz to open"),
        DeclareLaunchArgument("distances_file", default_value="distances.csv",
                              description="CSV file for the distances between the robots"),
        simulation,
        OpaqueFunction(function=launch_setup),
    ])
