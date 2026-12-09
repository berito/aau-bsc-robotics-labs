# Lab 2: Motion Planning and Control

The lab has two parts. In part 1 a differential-drive robot is controlled in Gazebo: its wheel
speeds are turned into a pose, it drives a square open loop and closed loop, and it holds a distance
from a wall and drives to a goal pose with bang-bang, P and PID control. In part 2 a Franka FR3 arm
and its Franka Hand pick three cubes from a table and drop them into a basket, with MoveIt 2 planning
every motion. Part 2 runs on mock hardware in RViz or in Gazebo.

In part 1 the robot is `diffdrive_bot` from Lab 1, alone in an empty world with one wall; the
simulation has no sensor noise. In part 2 no camera is used: the positions of the table, the basket
and the cubes are given as parameters in the arm's base frame, `fr3_link0`, and added to MoveIt's
planning scene. In Gazebo the world places the objects at the same positions.

## Contents

- [motion_control](motion_control): the part 1 package: the simulation, the four tasks and the
  plotting tool, with its usage in its [README](motion_control/README.md)
- [fr3_pick_place](fr3_pick_place): the part 2 pick-and-place node, its launch files, the Gazebo world
  and the controller configuration, with its usage in its [README](fr3_pick_place/README.md)
- [EXERCISE.md](EXERCISE.md): the exercise, handed in as a GitHub repository

## Part 1: Mobile robot motion control

### Requirements

The [course requirements](../README.md#requirements), the Lab 1 packages, and the plotting library:

```bash
sudo apt install python3-matplotlib
```

### Build

```bash
source /opt/ros/humble/setup.bash
cd ~/ros2_ws/src/aau-bsc-robotics-labs
git pull
cd ~/ros2_ws
colcon build --symlink-install --packages-up-to motion_control
source install/setup.bash
```

Before running anything, in each terminal:

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
```

### Usage

Part 1 has one simulation, started first in its own terminal, and four tasks, each run in a second
terminal while the simulation is up:

```bash
ros2 launch motion_control sim.launch.py
```

| Task | Command | What it shows |
|------|---------|---------------|
| Kinematics | `ros2 run motion_control kinematics` | Wheel speeds turned into a pose |
| Square | `ros2 run motion_control square` | A square driven open loop and closed loop |
| Distance from a wall | `ros2 run motion_control distance_hold` | Bang-bang, P and PID control of a distance |
| Go to a goal pose | `ros2 run motion_control go_to_goal` | P and PID control to a goal pose |

The steps of each task, what you see in RViz, the parameters and troubleshooting are in the
[motion_control README](motion_control/README.md#usage).

## Part 2: Pick-and-place with the Franka FR3

### Requirements

The [course requirements](../README.md#requirements), and:

```bash
sudo apt install ros-humble-moveit ros-dev-tools
```

### Installation

The FR3 model, its MoveIt configuration and its controllers come from Franka Robotics'
[franka_ros2](https://github.com/frankarobotics/franka_ros2). They are built once in their own
workspace, next to the course workspace from the [course installation](../README.md#installation):

```
~/
  franka_ros2_ws/                 Franka workspace, created in the steps below
    src/                          franka_ros2, its dependencies and gz_ros2_control
  ros2_ws/                        course workspace
    src/aau-bsc-robotics-labs/    this repository
      lab_02/fr3_pick_place/      the lab package
```

#### Franka workspace

Set the Gazebo version:

```bash
echo 'export GZ_VERSION=harmonic' >> ~/.bashrc
source ~/.bashrc
```

Get the sources of `franka_ros2`, the packages it depends on, and `gz_ros2_control`:

```bash
source /opt/ros/humble/setup.bash
mkdir -p ~/franka_ros2_ws/src
cd ~/franka_ros2_ws
git clone -b humble https://github.com/frankarobotics/franka_ros2.git src
vcs import src < src/dependency.repos --recursive --skip-existing
git clone -b humble https://github.com/ros-controls/gz_ros2_control.git src/gz_ros2_control
```

Skip the packages the lab does not use, and install the dependencies:

```bash
cd ~/franka_ros2_ws
touch src/franka_gazebo/franka_gazebo_hardware/COLCON_IGNORE
touch src/franka_mobile/COLCON_IGNORE src/franka_mobile_sensors/COLCON_IGNORE
rosdep install --from-paths src --ignore-src --rosdistro humble -y \
  --skip-keys "ros_gz sdformat_urdf franka_gazebo_hardware franka_mobile franka_mobile_sensors"
```

Build it. This takes several minutes:

```bash
cd ~/franka_ros2_ws
PATH=/usr/bin:$PATH colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release -DBUILD_TESTS=OFF
source install/setup.bash
```

Test it:

```bash
ros2 launch franka_fr3_moveit_config moveit.launch.py robot_ip:=dont-care use_fake_hardware:=true
```

RViz opens with the FR3. To plan a motion, tick **MotionPlanning** in the Displays panel, drag the
marker at the gripper and click **Plan & Execute**: the arm moves to the new pose.

#### Build

```bash
source /opt/ros/humble/setup.bash
source ~/franka_ros2_ws/install/setup.bash
cd ~/ros2_ws/src/aau-bsc-robotics-labs
git pull
cd ~/ros2_ws
colcon build --symlink-install --packages-up-to fr3_pick_place
```

Before running anything, in each terminal:

```bash
source /opt/ros/humble/setup.bash
source ~/franka_ros2_ws/install/setup.bash
source ~/ros2_ws/install/setup.bash
```

### Usage

On mock hardware, start the arm, MoveIt and RViz:

```bash
ros2 launch fr3_pick_place sim.launch.py
```

then run the task in a second terminal:

```bash
ros2 run fr3_pick_place pick_place
```

The Gazebo run, the parameters, the task steps and troubleshooting are in the
[fr3_pick_place README](fr3_pick_place/README.md#usage).
