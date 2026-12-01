# Lab 1: ROS 2 and Custom Robot Simulation

This lab takes you from the basic ideas of ROS 2 to a simulated robot that you program yourself.

## What the lab covers

1. **ROS 2 concepts on turtlesim.** You work through the official ROS 2 beginner tutorials, on the
   command line tools and on the client libraries, using turtlesim as the tutorials do. This part
   introduces nodes, topics, services, parameters, actions, launch files, workspaces and packages.
   Use the Python version of each tutorial. The tutorials are listed on the ROS 2 documentation site
   for [Humble](https://docs.ros.org/en/humble/Tutorials.html).
2. **A robot of your own in Gazebo.** You build the packages in this folder and follow the
   [diffdrive_bot README](diffdrive_bot/README.md). It shows the same ideas on a robot model: a URDF
   description, simulation in Gazebo, the TF tree, and Python nodes that talk to each other with a
   custom message, a service and an action.
3. **Exercise.** In a project folder of your own, with your copy of the lab packages, you add a
   depth camera and an IMU to the robot's URDF, then write your own packages for the robot, from a
   simple node up to an action client. You hand in this folder as a GitHub repository. The tasks are
   in [EXERCISE.md](EXERCISE.md).

By the end of the lab you should be able to create a ROS 2 workspace and packages, describe a robot
in URDF and simulate it in Gazebo, inspect a running system with the `ros2` tools, RViz and the TF
tools, and write Python nodes that use topics, parameters, services and actions with interface types
of your own.

## What is in this folder

| Package | What it is |
|---------|------------|
| [diffdrive_bot](diffdrive_bot) | A two-wheeled differential-drive robot with a lidar and a camera, the Gazebo world it drives in, launch files for RViz and Gazebo, and the Python nodes that drive it |
| [lab_interfaces](lab_interfaces) | The message, service and action types the nodes use: `ObstacleInfo.msg`, `SetSpeed.srv` and `DriveDistance.action` |

The interface types have a package of their own, as is usual in ROS 2, so that any package, including
the ones you write in the exercise, can use them.

## Requirements

The [course requirements](../README.md#requirements), and:

```bash
sudo apt install ros-humble-xacro ros-humble-joint-state-publisher-gui ros-humble-teleop-twist-keyboard
```

## Getting started

Do the turtlesim tutorials first. Then follow the [diffdrive_bot README](diffdrive_bot/README.md),
which starts by building this lab's packages.
