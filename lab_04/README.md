# Lab 4: Localization, Navigation and Multi-Robot Systems

The lab has two parts. In part 1 the TurtleBot3 Burger from Lab 3 localizes itself on the map of
`turtlebot3_world` with AMCL and drives to goals with Nav2, first from RViz and then from a patrol
node. In part 2 three differential-drive robots share one Gazebo world: they are driven to goals by one
central node and by a node on each robot, their communication graph is drawn from a communication
radius, and they gather in one place with the consensus algorithm.

In part 1 the map is known: it is the map of `turtlebot3_world` made with SLAM as in Lab 3, and the
world has not changed since. The robot's odometry comes from Gazebo, and its start pose is given, by
hand in RViz or by the patrol node. In part 2 the robots share their poses over ROS 2 topics with no
loss, and do not detect each other with sensors.

## Contents

- [turtlebot3_sim](../lab_03/turtlebot3_sim) from Lab 3: the robot, the world, the saved map and the
  launch files (part 1)
- [robot_navigation](robot_navigation): `patrol.py`, a node that drives the robot through a list of
  waypoints with Nav2 Simple Commander (part 1)
- [multi_robot](multi_robot): the part 2 package: the robots, the arena, the goal controllers, the
  communication graph, the consensus node and the plotting tool, with its usage in its
  [README](multi_robot/README.md)
- [EXERCISE.md](EXERCISE.md): the exercise, handed in as a GitHub repository

## Part 1: Localization and navigation

### Requirements

- The [course requirements](../README.md#requirements)
- `turtlebot3_sim` from Lab 3, installed and built as in the [Lab 3 README](../lab_03/README.md#installation)

### Build

```bash
source /opt/ros/humble/setup.bash
cd ~/ros2_ws/src/aau-bsc-robotics-labs
git pull
cd ~/ros2_ws
colcon build --symlink-install --packages-up-to robot_navigation
```

Before running anything, in each terminal:

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
```

### Usage

#### Navigation from RViz

```bash
ros2 launch turtlebot3_sim navigation.launch.py
```

Starts the simulation, Nav2 with the map in `turtlebot3_sim/maps/`, and RViz. To use the map you
saved in Lab 3, add `map:=$HOME/maps/turtlebot3_world.yaml`.

1. Click **2D Pose Estimate**, then click on the robot's position in the map and drag in the direction
   it faces. The robot starts at the map origin, facing along x.
2. Click **Nav2 Goal**, then click a point in the map and drag to set the final heading.

#### Patrol

With `navigation.launch.py` running, in a second terminal:

```bash
ros2 run robot_navigation patrol.py
```

The node sets the start pose itself, then drives the robot in a square around the centre pillar until
stopped with Ctrl+C. For one round:

```bash
ros2 run robot_navigation patrol.py --ros-args -p rounds:=1
```

For other waypoints, as x, y pairs in the map frame:

```bash
ros2 run robot_navigation patrol.py --ros-args -p waypoints:="[1.45, -0.05, 2.55, -0.05, 2.55, 1.05]"
```

### Parameters

| Parameter | Default | Meaning |
|-----------|---------|---------|
| `initial_pose` | `[0.0, 0.0, 0.0]` | x, y, yaw of the robot at start, in the map frame |
| `waypoints` | square around the centre pillar | x, y of each waypoint in the map frame, as one list |
| `rounds` | `0` | Rounds to drive; `0` patrols until stopped |

### Troubleshooting

| Problem | Fix |
|---------|-----|
| `No module named 'nav2_simple_commander'` | `sudo apt install ros-humble-navigation2` |
| The robot does not move to the goal | Set the start pose with **2D Pose Estimate** first |
| The patrol waits and the robot does not move | Start `navigation.launch.py` first |
| `Patrol stopped` in the log | A waypoint is inside an obstacle or outside the map; choose another |

## Part 2: Multi-robot systems

### Requirements

The [course requirements](../README.md#requirements), and:

```bash
sudo apt install python3-matplotlib ros-humble-xacro ros-humble-teleop-twist-keyboard
```

### Build

```bash
source /opt/ros/humble/setup.bash
cd ~/ros2_ws/src/aau-bsc-robotics-labs
git pull
cd ~/ros2_ws
colcon build --symlink-install --packages-up-to multi_robot
source install/setup.bash
```

Before running anything, in each terminal:

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
```

### Usage

Part 2 has four demos. Each one starts its own simulation, so run one at a time and stop it with
Ctrl+C before starting the next:

| Demo | Command | What it shows |
|------|---------|---------------|
| 1 | `ros2 launch multi_robot robots.launch.py` | Three robots in one world, each driven with velocity commands |
| 2 | `ros2 launch multi_robot goals.launch.py` | Centralized and decentralized control to goals |
| 3 | `ros2 launch multi_robot graph.launch.py` | The communication graph for a communication radius |
| 4 | `ros2 launch multi_robot consensus.launch.py` | Rendezvous with the consensus algorithm |

The steps of each demo, what you see in it, and troubleshooting are in the
[multi_robot README](multi_robot/README.md#usage).
