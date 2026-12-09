"""
Run the robots of config/robots.yaml in one Gazebo world, each in its own namespace.

Every robot gets its own topics (/robot1/cmd_vel, /robot1/odom, /robot1/pose, ...) and its own
TF frames (robot1/odom, robot1/base_footprint, ...), and a fixed transform from the common
frame `world` to its odom frame, taken from its start pose.

Usage:
    ros2 launch multi_robot robots.launch.py
    ros2 topic pub -r 10 /robot1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.3}}"
"""

import os
import tempfile

import yaml

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, ExecuteProcess, OpaqueFunction,
                            RegisterEventHandler, Shutdown, TimerAction)
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

from multi_robot.common import PALETTE
from multi_robot.launch_utils import default_robots_file, load_robots

# Time the Gazebo server needs to load the world before it answers a spawn request
SPAWN_DELAY_S = 2.0


def robot_actions(robot, pkg_share):
    """The nodes of one robot, and the process that spawns it into Gazebo."""
    name = robot["name"]
    color = " ".join(str(c) for c in PALETTE[robot["index"] % len(PALETTE)])

    robot_description = ParameterValue(
        Command([
            "xacro ", os.path.join(pkg_share, "urdf", "robot.urdf.xacro"),
            " ns:=", name, " color:='", color, "'",
        ]),
        value_type=str,
    )

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        namespace=name,
        parameters=[{"robot_description": robot_description, "frame_prefix": name + "/",
                     "use_sim_time": True}],
        output="screen",
    )

    spawn = Node(
        package="ros_gz_sim",
        executable="create",
        arguments=["-world", "arena", "-topic", f"/{name}/robot_description", "-name", name,
                   "-x", str(robot["x"]), "-y", str(robot["y"]), "-z", "0.05",
                   "-Y", str(robot["yaw"])],
        output="screen",
    )

    # The drive plugin publishes on /<name>/tf; every robot's transforms go to the one /tf
    bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        namespace=name,
        arguments=[
            f"/{name}/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist",
            f"/{name}/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry",
            f"/{name}/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V",
            f"/{name}/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model",
        ],
        remappings=[(f"/{name}/tf", "/tf")],
        output="screen",
    )

    # The odom frame starts at the start pose in the world frame
    world_to_odom = Node(
        package="tf2_ros",
        executable="static_transform_publisher",
        arguments=["--x", str(robot["x"]), "--y", str(robot["y"]), "--yaw", str(robot["yaw"]),
                   "--frame-id", "world", "--child-frame-id", f"{name}/odom"],
        parameters=[{"use_sim_time": True}],
        output="screen",
    )

    pose = Node(
        package="multi_robot",
        executable="robot_pose.py",
        namespace=name,
        parameters=[{"x0": robot["x"], "y0": robot["y"], "yaw0": robot["yaw"],
                     "use_sim_time": True}],
        output="screen",
    )

    return spawn, [robot_state_publisher, bridge, world_to_odom, pose]


def rviz_config(pkg_share, robots):
    """The RViz configuration of the package with a robot model added for each robot."""
    with open(os.path.join(pkg_share, "rviz", "multi_robot.rviz")) as f:
        config = yaml.safe_load(f)
    models = [{
        "Class": "rviz_default_plugins/RobotModel",
        "Name": robot["name"],
        "Enabled": True,
        "Visual Enabled": True,
        "Description Topic": {"Value": f"/{robot['name']}/robot_description"},
        "TF Prefix": robot["name"],
    } for robot in robots]
    displays = config["Visualization Manager"]["Displays"]
    displays[1:1] = models
    with tempfile.NamedTemporaryFile("w", suffix=".rviz", delete=False) as f:
        yaml.safe_dump(config, f)
    return f.name


def launch_setup(context):
    pkg_share = get_package_share_directory("multi_robot")
    robots = load_robots(LaunchConfiguration("robots_file").perform(context))

    # gz itself, not through a shell, so that stopping the launch reaches the server
    gazebo_server = ExecuteProcess(
        cmd=["gz", "sim", "-s", "-r", os.path.join(pkg_share, "worlds", "arena.sdf")],
        name="gazebo_server",
        output="screen",
        on_exit=Shutdown(),
    )

    # closing the window ends the launch
    gazebo_gui = ExecuteProcess(
        cmd=["gz", "sim", "-g"],
        name="gazebo_gui",
        output="screen",
        on_exit=Shutdown(),
        condition=IfCondition(LaunchConfiguration("gui")),
    )

    clock_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        name="clock_bridge",
        arguments=["/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock"],
        output="screen",
    )

    rviz = Node(
        package="rviz2",
        executable="rviz2",
        arguments=["-d", rviz_config(pkg_share, robots)],
        parameters=[{"use_sim_time": True}],
        output="screen",
        condition=IfCondition(LaunchConfiguration("rviz")),
    )

    actions = [gazebo_server, clock_bridge, rviz]

    # The robots are spawned one after the other; the Gazebo window opens after the last
    spawns = []
    for robot in robots:
        spawn, nodes = robot_actions(robot, pkg_share)
        spawns.append(spawn)
        actions.extend(nodes)

    actions.append(TimerAction(period=SPAWN_DELAY_S, actions=[spawns[0]]))
    for previous, following in zip(spawns, spawns[1:]):
        actions.append(RegisterEventHandler(
            OnProcessExit(target_action=previous, on_exit=[following])))
    actions.append(RegisterEventHandler(
        OnProcessExit(target_action=spawns[-1], on_exit=[gazebo_gui])))

    return actions


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument("robots_file", default_value=default_robots_file(),
                              description="YAML file with the robots and their start poses"),
        DeclareLaunchArgument("gui", default_value="true",
                              description="Open the Gazebo window"),
        DeclareLaunchArgument("rviz", default_value="true", description="Open RViz"),
        OpaqueFunction(function=launch_setup),
    ])
