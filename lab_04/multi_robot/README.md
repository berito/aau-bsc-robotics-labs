# multi_robot

Several differential-drive robots in one Gazebo world, each in its own namespace. The package drives
the robots to goals with one central node and with a node on each robot, builds their communication
graph from a communication radius and draws it in RViz, and runs the consensus algorithm on each robot
so that the robots gather in one place (rendezvous) when the graph is connected.

The robots are the `diffdrive_bot` of [Lab 1](../../lab_01/diffdrive_bot) without its camera and
lidar, in an empty arena. Every robot publishes its pose in a common frame, `world`, and the nodes
read each other's poses from topics with no loss and no delay. The robots do not detect each other
with sensors, but they collide in Gazebo like real robots.

Build and requirements: [Lab 4 README](../README.md#part-2-multi-robot-systems).

## Usage

The package has four demos. Each one is a separate launch file that starts its own Gazebo world,
RViz and the three robots, so the demos do not depend on each other: run any of them on its own,
and stop it with Ctrl+C before starting another. Only one simulation can run at a time.

| Demo | Command | What it shows |
|------|---------|---------------|
| 1 | `ros2 launch multi_robot robots.launch.py` | Three robots in one world, each driven with velocity commands |
| 2 | `ros2 launch multi_robot goals.launch.py` | Robots driven to goals by one central node, or by a node on each robot |
| 3 | `ros2 launch multi_robot graph.launch.py` | Which robots can communicate, for a communication radius |
| 4 | `ros2 launch multi_robot consensus.launch.py` | Robots gathering in one place with the consensus algorithm |

In every terminal you use, first:

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
```

In every demo RViz opens first and the Gazebo window a few seconds later, once the robots are
spawned. The robots are `robot1` (red), `robot2` (green) and `robot3` (blue). In demos 2 and 4
they start moving 15 s after the launch; `start_delay:=5.0` shortens the wait.

### Demo 1: Several robots in one world

The robots stand still until you drive them. Each robot has its own topics (`/robot1/cmd_vel`,
`/robot1/odom`, `/robot1/pose`, ...) and its own frames (`robot1/odom`, `robot1/base_footprint`,
...), so a command reaches only the robot it names.

1. Start the robots:

   ```bash
   ros2 launch multi_robot robots.launch.py
   ```

2. In a second terminal, drive `robot1` forward:

   ```bash
   ros2 topic pub -r 10 /robot1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.3}}"
   ```

   Only the red robot moves. Press Ctrl+C to stop sending the command: the robot keeps driving,
   because it keeps the last command it received.

3. Stop the robot with a command of zero:

   ```bash
   ros2 topic pub --once /robot1/cmd_vel geometry_msgs/msg/Twist "{}"
   ```

4. Drive `robot2` with the keyboard:

   ```bash
   ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r cmd_vel:=/robot2/cmd_vel
   ```

### Demo 2: Centralized and decentralized control

Each robot drives to its own goal from [config/robots.yaml](config/robots.yaml). The demo runs in
two modes that reach the same goals in different ways.

1. Centralized: one node, `central_controller`, reads the poses of all robots and sends every
   robot its command.

   ```bash
   ros2 launch multi_robot goals.launch.py
   ```

   The robots drive to their goals, and the log prints a line as each one arrives.

2. Stop it with Ctrl+C. Decentralized: a `robot_controller` node runs on each robot and reads only
   that robot's pose.

   ```bash
   ros2 launch multi_robot goals.launch.py mode:=onboard
   ```

   The robots reach the same goals.

The controllers drive each robot straight to its goal and do not avoid the other robots.

### Demo 3: The communication graph

Two robots can communicate when they are at most `radius` m apart (the disc communication model).
RViz draws a white line between each pair that can communicate, and the log lists the groups of
robots that are connected. The robots stand still until you drive them.

1. Start the robots with a radius of 3 m:

   ```bash
   ros2 launch multi_robot graph.launch.py radius:=3.0
   ```

   `robot1` and `robot2` are joined by a line; `robot3` is alone. The log shows two groups.

2. In a second terminal, make the radius larger:

   ```bash
   ros2 param set /comm_graph radius 5.0
   ```

   A line now joins `robot2` and `robot3`, and the log shows one group: the graph is connected.

3. Drive `robot1` backward, away from the others:

   ```bash
   ros2 topic pub -r 10 /robot1/cmd_vel geometry_msgs/msg/Twist "{linear: {x: -0.3}}"
   ```

   When it is more than 5 m from `robot2`, their line disappears and the log shows two groups again.
   Press Ctrl+C and stop the robot with `ros2 topic pub --once /robot1/cmd_vel geometry_msgs/msg/Twist "{}"`.

`/graph/connected` is true while all robots form one group.

### Demo 4: Consensus and rendezvous

Each robot moves toward the robots it can communicate with, using only their positions. When the
graph is connected the robots gather in one place. A neighbour pulls a robot while the two are
more than `spacing` apart (1.2 m by default) and pushes it back when they are closer.

1. Start with a radius at which the graph is connected:

   ```bash
   ros2 launch multi_robot consensus.launch.py radius:=5.0
   ```

   The three robots drive toward each other and stop about 1.2 m apart.

2. Stop it with Ctrl+C. Start again with a smaller radius:

   ```bash
   ros2 launch multi_robot consensus.launch.py radius:=4.0
   ```

   `robot3` cannot reach the others and stays where it is; `robot1` and `robot2` gather on their own.

3. Plot the distances between the robots. Each run writes them to `distances.csv` in the folder the
   launch command ran from:

   ```bash
   ros2 run multi_robot plot_distances.py distances.csv
   ```

   With `--save distances.png` the plot is written to a file instead of a window.

With `spacing:=0.0` the robots run plain consensus: they head for one point and push into each
other.

### Change the robots

[config/robots.yaml](config/robots.yaml) lists the robots, each with a name, a start pose and a goal
for demo 2. Edit it and rebuild, or copy it and pass `robots_file:=<path>` to any demo.

`gui:=false` runs any demo without the Gazebo window, and `rviz:=false` without RViz.

## Package layout

| Path | Contents |
|------|----------|
| `launch/robots.launch.py` | Gazebo with the arena, the robots of `robots.yaml`, their bridges and RViz |
| `launch/goals.launch.py` | The robots, and the central controller or a controller on each robot |
| `launch/graph.launch.py` | The robots and the communication graph |
| `launch/consensus.launch.py` | The robots, the communication graph, the consensus node on each robot and the distance logger |
| `config/robots.yaml` | The robots: name, start pose and goal |
| `urdf/robot.urdf.xacro` | The robot, with the topics and frames of its namespace |
| `worlds/arena.sdf` | An empty arena: a ground plane and a light |
| `rviz/multi_robot.rviz` | RViz configuration: the TF frames and the graph markers, in the `world` frame; the launch file adds a robot model for each robot |
| `scripts/robot_pose.py` | Publishes a robot's pose in the `world` frame from its odometry |
| `scripts/robot_controller.py` | Drives one robot to its goal |
| `scripts/central_controller.py` | Drives all robots to their goals |
| `scripts/comm_graph.py` | Builds the communication graph and publishes the RViz markers |
| `scripts/consensus.py` | The consensus algorithm of one robot |
| `scripts/distance_logger.py` | Writes the distance of every pair of robots to a CSV file |
| `scripts/plot_distances.py` | Plots that file |
| `multi_robot/common.py` | Angles, driving toward a point or along a velocity, the consensus velocity, neighbours, edges and groups |
| `multi_robot/launch_utils.py` | Reads `robots.yaml` for the launch files |

## Launch arguments

| Argument | Default | Meaning |
|----------|---------|---------|
| `robots_file` | `config/robots.yaml` | YAML file with the robots |
| `gui` | `true` | Open the Gazebo window |
| `rviz` | `true` | Open RViz |
| `mode` | `central` | `goals.launch.py`: `central` or `onboard` |
| `radius` | `3.0` (`graph`), `5.0` (`consensus`) | Communication radius in m |
| `spacing` | `1.2` | `consensus.launch.py`: distance in m the robots keep from each other |
| `start_delay` | `15.0` | `goals.launch.py`, `consensus.launch.py`: seconds before the robots move |
| `distances_file` | `distances.csv` | `consensus.launch.py`: file for the distances |

## Parameters

All nodes use simulation time.

### robots.yaml

| Key | Meaning |
|-----|---------|
| `name` | Namespace of the robot: its topics and frames start with it |
| `x`, `y`, `yaw` | Start pose in the world frame, in m and rad (default 0) |
| `goal` | Goal `[x, y]` in m; a robot without one stays where it is under `goals.launch.py` |

### Controllers

`central_controller` and `robot_controller`:

| Parameter | Default | Meaning |
|-----------|---------|---------|
| `goal_x`, `goal_y` | `0.0`, `0.0` | Goal in m (`robot_controller`) |
| `robots`, `goals` | | Names, and the x and y of each goal as one list (`central_controller`) |
| `tolerance` | `0.1` | Distance to the goal at which the robot stops, in m |
| `k_v`, `k_w` | `0.5`, `1.5` | Gains on the distance and on the heading error |
| `v_max`, `w_max` | `0.5`, `1.5` | Limits in m/s and rad/s |

### consensus

| Parameter | Default | Meaning |
|-----------|---------|---------|
| `robots` | | Names of all robots |
| `radius` | `3.0` | Communication radius in m |
| `spacing` | `1.2` | Distance in m below which a neighbour pushes the robot away |
| `gain` | `0.5` | Gain on the sum of the differences to the neighbours |
| `v_max`, `w_max` | `0.5`, `1.5` | Limits in m/s and rad/s; the robot drives backward when its neighbours are behind it |
| `k_w` | `1.5` | Gain on the heading error |
| `stop_below` | `0.02` | Speed in m/s below which the robot stands still |

## Topics

| Topic | Type | Direction |
|-------|------|-----------|
| `/<name>/cmd_vel` | `geometry_msgs/msg/Twist` | the nodes to the robot |
| `/<name>/odom` | `nav_msgs/msg/Odometry` | the robot to its pose node: odometry from where the robot was spawned |
| `/<name>/pose` | `geometry_msgs/msg/PoseStamped` | the robot's pose in the `world` frame, to every node |
| `/<name>/joint_states` | `sensor_msgs/msg/JointState` | the robot's wheel joints |
| `/graph_markers` | `visualization_msgs/msg/MarkerArray` | `comm_graph` to RViz |
| `/graph/connected` | `std_msgs/msg/Bool` | `comm_graph`: true when the graph is connected |
| `/tf` | `tf2_msgs/msg/TFMessage` | the frames of all robots, joined to `world` |
| `/clock` | `rosgraph_msgs/msg/Clock` | Gazebo to the nodes |

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `Package 'multi_robot' not found` | The terminal has not been sourced. Run the two `source` lines of [Usage](#usage). |
| The robots do not appear | Another Gazebo simulation is running. Stop it with Ctrl+C in its terminal. |
| The robots stand still after `goals.launch.py` or `consensus.launch.py` | They start 15 s after the launch. Wait, or start with `start_delay:=5.0`. |
| A robot does not move | Check that its topic has the robot's name, for example `/robot1/cmd_vel`. |
| Two robots push each other | Their paths cross. Choose goals or start poses whose paths do not cross. |
| The robots do not start from the poses of `robots.yaml` | Restart the launch file; the robots keep their pose until Gazebo is closed. |
| A robot keeps driving | It keeps the last command it received. Publish a command of zero, as in demo 1. |
| `ModuleNotFoundError: No module named 'matplotlib'` | `sudo apt install python3-matplotlib` |
| The Gazebo window does not open | Start the launch file with `gui:=false` and use RViz and the plots without it. |
