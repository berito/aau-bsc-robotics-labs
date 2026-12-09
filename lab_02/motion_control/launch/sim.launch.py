"""
Run diffdrive_bot in Gazebo in an empty world with a wall 3 m in front of the robot, with its
topics bridged to ROS 2 and its true pose on /ground_truth, and show it in RViz with the planned
path and the paths it has driven. The task nodes of this package are started separately.

Usage:
    ros2 launch motion_control sim.launch.py
    ros2 launch motion_control sim.launch.py gui:=false
    ros2 launch motion_control sim.launch.py rviz:=false
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, RegisterEventHandler, Shutdown, TimerAction
from launch.conditions import IfCondition, UnlessCondition
from launch.event_handlers import OnProcessExit
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

# Time the Gazebo server needs to load the world before it answers a spawn request
SPAWN_DELAY_S = 2.0


def generate_launch_description():
    pkg_share = get_package_share_directory("motion_control")
    robot_share = get_package_share_directory("diffdrive_bot")

    robot_description = ParameterValue(
        Command(["xacro ", os.path.join(robot_share, "urdf", "diffdrive_bot.urdf.xacro")]),
        value_type=str,
    )
    world = os.path.join(pkg_share, "worlds", "wall.sdf")

    # gz itself, not through a shell, so that stopping the launch reaches the server
    gazebo_server = ExecuteProcess(
        cmd=["gz", "sim", "-s", "-r", world],
        name="gazebo_server",
        output="screen",
        on_exit=Shutdown(),
        condition=IfCondition(LaunchConfiguration("gui")),
    )

    # Without a window the server renders the lidar off screen
    gazebo_server_headless = ExecuteProcess(
        cmd=["gz", "sim", "-s", "-r", "--headless-rendering", world],
        name="gazebo_server",
        output="screen",
        on_exit=Shutdown(),
        condition=UnlessCondition(LaunchConfiguration("gui")),
    )

    gazebo_gui = ExecuteProcess(
        cmd=["gz", "sim", "-g"],
        name="gazebo_gui",
        output="screen",
        on_exit=Shutdown(),
        condition=IfCondition(LaunchConfiguration("gui")),
    )

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        parameters=[{"robot_description": robot_description, "use_sim_time": True}],
        output="screen",
    )

    spawn = Node(
        package="ros_gz_sim",
        executable="create",
        arguments=["-world", "wall", "-topic", "robot_description", "-name", "diffdrive_bot", "-z", "0.05"],
        output="screen",
    )

    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        parameters=[{"config_file": os.path.join(robot_share, "config", "bridge.yaml")}],
        output="screen",
    )

    # The robot's pose in the world as Gazebo simulates it, which the nodes compare with /odom
    ground_truth = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        arguments=["/world/wall/dynamic_pose/info@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V"],
        remappings=[("/world/wall/dynamic_pose/info", "/ground_truth")],
        output="screen",
    )

    # The robot's true place in the world frame and the driven paths, for RViz
    path_trace = Node(
        package="motion_control",
        executable="path_trace",
        output="screen",
    )

    rviz = Node(
        package="rviz2",
        executable="rviz2",
        arguments=["-d", os.path.join(pkg_share, "rviz", "motion_control.rviz")],
        parameters=[{"use_sim_time": True}],
        output="screen",
        condition=IfCondition(LaunchConfiguration("rviz")),
    )

    return LaunchDescription([
        DeclareLaunchArgument("gui", default_value="true", description="Open the Gazebo window"),
        DeclareLaunchArgument("rviz", default_value="true", description="Open RViz"),
        gazebo_server,
        gazebo_server_headless,
        robot_state_publisher,
        TimerAction(period=SPAWN_DELAY_S, actions=[spawn]),
        RegisterEventHandler(OnProcessExit(target_action=spawn, on_exit=[gazebo_gui])),
        bridge,
        ground_truth,
        path_trace,
        rviz,
    ])
