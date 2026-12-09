<img src="images/aau_banner.png" alt="Addis Ababa University"/>

# Introduction to Robotics and Intelligent Systems Labs

[![Addis Ababa University](https://img.shields.io/badge/Addis_Ababa_University-aau.edu.et-2A7CBD)](https://www.aau.edu.et)
![ROS 2 Humble](https://img.shields.io/badge/ROS_2-Humble-22314E?logo=ros)
![Gazebo Harmonic](https://img.shields.io/badge/Gazebo-Harmonic-F58113)
![License: MIT](https://img.shields.io/badge/License-MIT-blue)

ROS 2 and Gazebo labs for **Introduction to Robotics and Intelligent Systems**, a course in the BSc in
Software Engineering at the School of Information Technology and Engineering (SiTE), Addis Ababa
Institute of Technology, Addis Ababa University, academic year 2026. Part-time Lecturer: Mohammed Sraj
(MSc AI).

## Labs

1. [Lab 1: ROS 2 and custom robot simulation](lab_01)
   - ROS 2 concepts on turtlesim: nodes, topics, services, parameters, actions, launch files
   - A differential-drive robot with a lidar and a camera, described in URDF and simulated in Gazebo
   - Python nodes that use a custom message, service and action
2. [Lab 2: Motion planning and control](lab_02)
   - Kinematics of a differential-drive robot: wheel speeds to forward and turning speed and back
   - A square driven open loop and closed loop, with the planned and driven paths in RViz
   - Bang-bang, P and PID control: holding a distance from a wall and driving to a goal pose
   - Pick-and-place with a Franka FR3 arm and MoveIt 2, on mock hardware and in Gazebo
   - Joint-space goals, pose goals, Cartesian paths and attached collision objects
3. [Lab 3: Perception and SLAM](lab_03)
   - Object detection and segmentation with pretrained YOLOv8 models on the robot's camera
   - Detections and masks published as ROS 2 messages and shown in RViz
   - A safety stop that halts the robot when an object is in its path
   - A TurtleBot3 Burger mapping a world with slam_toolbox
4. [Lab 4: Localization, navigation and multi-robot systems](lab_04)
   - AMCL localization on the map from Lab 3
   - Navigation to goals with Nav2, from RViz and from a waypoint patrol node
   - Three robots in one world, driven to goals by a central node and by a node on each robot
   - The communication graph of the robots, and rendezvous with the consensus algorithm
5. [Lab 5: Reinforcement learning (optional)](lab_05)
   - MuJoCo Hopper and Walker2d robots trained to move forward with PPO from Stable-Baselines3
   - Other Stable-Baselines3 algorithms and parallel environments, chosen by option
   - Learning curves in TensorBoard and the trained policies in the MuJoCo viewer
6. [Lab 6: Human-robot interaction](lab_06)
   - `diffdrive_bot` in Gazebo driven by spoken commands, recognized offline with Vosk
   - The same commands as hand gestures on the webcam, recognized with MediaPipe

## Prerequisites

- Python programming basics
- Linux command line basics

## Requirements

- Ubuntu 22.04 with ROS 2 Humble (`ros-humble-desktop`)
- Gazebo Harmonic and its ROS 2 packages, from the Gazebo apt repository:

```bash
sudo curl https://packages.osrfoundation.org/gazebo.gpg --output /usr/share/keyrings/pkgs-osrf-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/pkgs-osrf-archive-keyring.gpg] http://packages.osrfoundation.org/gazebo/ubuntu-stable $(lsb_release -cs) main" | sudo tee /etc/apt/sources.list.d/gazebo-stable.list > /dev/null
sudo apt update
sudo apt install ros-humble-ros-gzharmonic
```

Install them with apt: `rosdep install` pulls in `ros-humble-ros-gz`, which conflicts with Harmonic.

Each lab's README lists the packages it adds.

## Installation

Clone the repository into the `src` folder of a ROS 2 workspace:

```bash
source /opt/ros/humble/setup.bash
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
git clone https://github.com/berito/aau-bsc-robotics-labs.git
```

A folder is added for each new lab. To get it:

```bash
cd ~/ros2_ws/src/aau-bsc-robotics-labs
git pull
```

## Usage

Each lab folder holds:

| File | What it is |
|------|------------|
| `README.md` | What the lab covers, what it needs, and where to start |
| `EXERCISE.md` | The exercise you hand in |
| ROS 2 packages | The code the lab walks through |

Build only the lab you are working on; its README names the package to build:

```bash
cd ~/ros2_ws
colcon build --symlink-install --packages-up-to <package>
```

In every new terminal:

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
```

## Getting help

Questions and problems with the labs go to [GitHub Issues](https://github.com/berito/aau-bsc-robotics-labs/issues).

## License

[MIT](LICENSE)
