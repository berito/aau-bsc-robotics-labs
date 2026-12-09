# motion_control

Kinematics and feedback control of the differential-drive robot of Lab 1, in Gazebo. The package
turns the robot's wheel speeds into its pose, drives a square open loop and closed loop, holds a
distance from a wall, and drives to a goal pose, with bang-bang, P and PID control. RViz shows
what each task asks for next to where the robot really goes.

The robot is `diffdrive_bot` from [Lab 1](../../lab_01/diffdrive_bot), alone in an empty world with
one wall 3 m in front of it. The simulation has no sensor noise, and the robot's true pose is
available next to its odometry.

Build and requirements: [Lab 2 README](../README.md#part-1-mobile-robot-motion-control).

## Usage

The package has one simulation and four tasks. The simulation runs in one terminal for the whole
session; each task runs in a second terminal while it is up.

| Task | Command | What it shows |
|------|---------|---------------|
| Kinematics | `ros2 run motion_control kinematics` | Wheel speeds turned into a pose, against `/odom` and the true pose |
| Square | `ros2 run motion_control square` | A square driven open loop and closed loop |
| Distance from a wall | `ros2 run motion_control distance_hold` | Bang-bang, P and PID control of the distance to a wall |
| Go to a goal pose | `ros2 run motion_control go_to_goal` | P and PID control to a goal pose |

In every terminal you use, first:

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
```

Each task saves its result to a `results` folder in the folder the command runs from, and
`plot_results` draws it.

### Start the simulation

In the first terminal:

```bash
ros2 launch motion_control sim.launch.py
```

Gazebo and RViz open, with the robot at the origin facing the wall. RViz looks down on the robot and
shows:

| In RViz | Colour | Meaning |
|---------|--------|---------|
| Planned path | green line | The square the robot is asked to drive |
| Goal | green arrow | The goal pose of `go_to_goal` |
| Set point | green line across the path | Where the robot should stop in `distance_hold` |
| Robot | robot model | Where the robot is, from Gazebo |
| True path | blue line | Where the robot has been, from Gazebo |
| Odometry path | yellow line | Where the wheel odometry says the robot has been |
| Lidar | red points | The wall, as the lidar measures it |

A task worked when the blue line lies on the green one.

The robot stays where a task leaves it. To put it back at the origin, restart the simulation: press
Ctrl+C in the first terminal and start `sim.launch.py` again.

`gui:=false` runs the simulation without the Gazebo window, and `rviz:=false` without RViz.

### Set the parameters

Every task reads its parameters, the controller gains among them, from the command line or from a
file. The [Parameters](#parameters) section lists them.

On the command line, one `-p` for each parameter:

```bash
ros2 run motion_control square --ros-args -p controller:=pid -p ki_heading:=0.2 -p kd_heading:=0.1
```

From [config/params.yaml](config/params.yaml), which holds the parameters of `square`,
`distance_hold` and `go_to_goal`. Edit the values, save the file, and pass it to the task:

```bash
cd ~/ros2_ws
ros2 run motion_control square --ros-args --params-file src/aau-bsc-robotics-labs/lab_02/motion_control/config/params.yaml
```

A `-p` after the file replaces the value in the file.

### Task: Kinematics

The node turns the wheel speeds in `/joint_states` into the robot's forward and turning speed and
integrates them into a pose. It also works out the wheel speeds that each command on `/cmd_vel`
asks for.

1. In the second terminal, start the node:

   ```bash
   ros2 run motion_control kinematics
   ```

2. In a third terminal, drive the robot on a circle, with a forward speed of 0.2 m/s and a turning
   speed of 0.25 rad/s:

   ```bash
   ros2 topic pub -r 20 /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.2}, angular: {z: 0.25}}"
   ```

   or with the keyboard:

   ```bash
   ros2 run teleop_twist_keyboard teleop_twist_keyboard
   ```

   Every two seconds the node logs the integrated pose and how far it is from `/odom` and from the
   true pose.

3. Stop the command with Ctrl+C, then stop the node with Ctrl+C. It saves `results/kinematics.csv`.

4. Plot the true path, the `/odom` path and the integrated path:

   ```bash
   ros2 run motion_control plot_results kinematics results/kinematics.csv
   ```

### Task: Square, open loop and closed loop

The robot drives four sides of 1 m and four turns of 90 degrees. Restart the simulation before each
run.

1. Open loop: each side and each turn runs for a set time at a set speed, and no pose is read.

   ```bash
   ros2 run motion_control square --ros-args -p mode:=open
   ```

   The blue line leaves the green square at the first corner, and the robot ends about 0.5 m from
   its start.

2. Closed loop with a P controller: each side ends when the robot has driven 1 m, each turn when
   it faces the next side. The controller reads Gazebo's true pose.

   ```bash
   ros2 run motion_control square --ros-args -p mode:=closed -p controller:=p
   ```

   The blue line stays on the green square, and the robot ends within 1 cm of its start.

3. Closed loop with a PID controller, with gains of your own:

   ```bash
   ros2 run motion_control square --ros-args -p mode:=closed -p controller:=pid -p ki_distance:=0.1 -p ki_heading:=0.2 -p kd_heading:=0.1
   ```

   Change `kp_distance`, `ki_distance`, `kd_distance`, `kp_heading`, `ki_heading` and `kd_heading`,
   and watch how the corners and the sides of the blue line change.

4. Closed loop on the wheel odometry instead of the true pose:

   ```bash
   ros2 run motion_control square --ros-args -p mode:=closed -p feedback:=odom
   ```

   The yellow line stays on the green square and the blue one does not: the controller follows the
   pose it reads, and the odometry drifts from the truth.

5. Each run prints how far from its start the robot ended and saves
   `results/square_open.csv` or `results/square_closed_<controller>_<feedback>.csv`. Plot all runs
   against the true square:

   ```bash
   ros2 run motion_control plot_results square results/square_*.csv
   ```

### Task: Distance from a wall

The robot first drives to 2 m from the wall. Then the set point steps to 1 m, and the controller
sets the forward speed from the distance the lidar measures, for 12 s. The runs follow each other
without a restart.

1. Run each controller in turn:

   ```bash
   ros2 run motion_control distance_hold --ros-args -p controller:=bang_bang
   ros2 run motion_control distance_hold --ros-args -p controller:=p -p kp:=1.5
   ros2 run motion_control distance_hold --ros-args -p controller:=pid -p kp:=1.5 -p ki:=0.3 -p kd:=0.4
   ```

   In RViz the green line jumps toward the wall at the step, and the robot stops on it, short of it
   or past it. Each run prints the final distance and the overshoot, and saves
   `results/distance_<controller>_kp<kp>_ki<ki>_kd<kd>.csv`.

2. Plot the runs in one figure:

   ```bash
   ros2 run motion_control plot_results distance results/distance_*.csv
   ```

### Task: Go to a goal pose

The robot drives to the goal (1.5 m, 1.0 m), then turns to face along the x axis. The forward speed
comes from the distance to the goal and the turning speed from the heading error. Restart the
simulation before each run.

1. P controller:

   ```bash
   ros2 run motion_control go_to_goal --ros-args -p controller:=p
   ```

   The robot ends on the green arrow. The node prints how far it ended from the goal, by the true
   pose and by `/odom`.

2. PID controller, with gains of your own:

   ```bash
   ros2 run motion_control go_to_goal --ros-args -p controller:=pid -p ki_distance:=0.05 -p kd_heading:=0.1
   ```

3. Another goal: add `-p goal_x:=<x> -p goal_y:=<y> -p goal_theta:=<theta>`.

4. Each run saves `results/goal_<controller>_<feedback>_<x>_<y>_<theta>.csv`. Plot the paths with
   the goal marked:

   ```bash
   ros2 run motion_control plot_results goal results/goal_*.csv --goal 1.5 1.0
   ```

## Package layout

| Path | Contents |
|------|----------|
| `launch/sim.launch.py` | Gazebo with the wall world, `diffdrive_bot`, the bridge, `/ground_truth` and RViz |
| `rviz/motion_control.rviz` | RViz configuration: the robot, the lidar, the planned, true and odometry paths, the goal and the set point, in the `world` frame |
| `worlds/wall.sdf` | The empty world with a wall 3 m from the robot's start |
| `config/params.yaml` | The parameters of `square`, `distance_hold` and `go_to_goal` |
| `motion_control/kinematics.py` | Wheel speeds to forward and turning speed and back, and the integration of a pose |
| `motion_control/controllers.py` | The bang-bang and PID controllers |
| `motion_control/kinematics_node.py` | The `kinematics` node |
| `motion_control/square.py` | The `square` node |
| `motion_control/distance_hold.py` | The `distance_hold` node |
| `motion_control/go_to_goal.py` | The `go_to_goal` node |
| `motion_control/path_trace.py` | The `path_trace` node: the robot's true place and the true and odometry paths for RViz, started by the launch file |
| `motion_control/display.py` | The path and pose messages for RViz |
| `motion_control/plot_results.py` | The `plot_results` tool |
| `motion_control/robot_node.py` | The base node of the tasks, the true pose and the run loop |
| `motion_control/common.py` | Angles, poses, limits and result files |
| `test/` | Tests of the kinematics and the controllers |

## Parameters

All nodes use simulation time.

### square

| Parameter | Default | Meaning |
|-----------|---------|---------|
| `mode` | `closed` | `open` or `closed` |
| `feedback` | `ground_truth` | The pose a closed-loop run reads: `ground_truth` or `odom` |
| `side` | `1.0` | Side length in m |
| `speed` | `0.2` | Forward speed in m/s |
| `turn_rate` | `0.5` | Turning speed in rad/s |
| `controller` | `p` | Closed loop: `p` or `pid` |
| `kp_distance`, `ki_distance`, `kd_distance` | `1.0`, `0.0`, `0.0` | Gains on the distance left to drive |
| `kp_heading`, `ki_heading`, `kd_heading` | `1.5`, `0.0`, `0.0` | Gains on the heading error |
| `output` | `results/square_<run>.csv` | Result file |

### distance_hold

| Parameter | Default | Meaning |
|-----------|---------|---------|
| `controller` | `p` | `bang_bang`, `p` or `pid` |
| `kp`, `ki`, `kd` | `1.0`, `0.0`, `0.0` | Gains |
| `setpoint` | `1.0` | Distance to hold, in m |
| `start_distance` | `2.0` | Distance to start the step from, in m |
| `duration` | `12.0` | Length of the run after the step, in s |
| `max_speed` | `0.3` | Speed limit in m/s; the speed of `bang_bang` |
| `output` | `results/distance_<controller>_<gains>.csv` | Result file |

### go_to_goal

| Parameter | Default | Meaning |
|-----------|---------|---------|
| `goal_x`, `goal_y`, `goal_theta` | `1.5`, `1.0`, `0.0` | Goal pose in m and rad |
| `controller` | `p` | `p` or `pid` |
| `feedback` | `ground_truth` | The pose the controller reads: `ground_truth` or `odom` |
| `kp_distance`, `ki_distance`, `kd_distance` | `0.8`, `0.0`, `0.0` | Gains on the distance to the goal |
| `kp_heading`, `ki_heading`, `kd_heading` | `2.0`, `0.0`, `0.0` | Gains on the heading error |
| `max_speed`, `max_turn_rate` | `0.4`, `1.0` | Limits in m/s and rad/s |
| `position_tolerance`, `heading_tolerance` | `0.03`, `0.03` | Tolerances in m and rad |
| `output` | `results/goal_<controller>_<feedback>_<goal>.csv` | Result file |

In `square` and `go_to_goal`, `controller:=p` ignores the `ki` and `kd` gains.

### kinematics

| Parameter | Default | Meaning |
|-----------|---------|---------|
| `wheel_radius` | `0.08` | Wheel radius of `diffdrive_bot` in m |
| `wheel_separation` | `0.34` | Distance between its wheels in m |
| `sample_period` | `0.05` | Seconds between two rows of the result file |
| `output` | `results/kinematics.csv` | Result file |

## Topics

| Topic | Type | Direction |
|-------|------|-----------|
| `/cmd_vel` | `geometry_msgs/msg/Twist` | the nodes to the robot |
| `/odom` | `nav_msgs/msg/Odometry` | the robot to the nodes: the pose from the wheel odometry |
| `/joint_states` | `sensor_msgs/msg/JointState` | the robot to `kinematics`: the wheel speeds |
| `/scan` | `sensor_msgs/msg/LaserScan` | the robot to `distance_hold` |
| `/ground_truth` | `tf2_msgs/msg/TFMessage` | Gazebo to the nodes: the robot's true pose, the first transform of each message |
| `/planned_path` | `nav_msgs/msg/Path` | `square` to RViz: the square to drive |
| `/goal_pose` | `geometry_msgs/msg/PoseStamped` | `go_to_goal` to RViz: the goal |
| `/setpoint_marker` | `visualization_msgs/msg/Marker` | `distance_hold` to RViz: the set point |
| `/true_path`, `/odom_path` | `nav_msgs/msg/Path` | `path_trace` to RViz: the paths driven |
| `/tf` | `tf2_msgs/msg/TFMessage` | `path_trace` to RViz: `world` to `odom`, which places the robot model at its true pose |

RViz draws everything in the `world` frame, whose origin is where the robot starts. The yellow line
is the pose of `/odom` drawn in that frame.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `Package 'motion_control' not found` | The terminal has not been sourced. Run the two `source` lines of [Usage](#usage). |
| A task waits and does nothing | The simulation is not running, or the robot has not been spawned yet. Start `sim.launch.py` and wait for the robot to appear. |
| `ModuleNotFoundError: No module named 'matplotlib'` | `sudo apt install python3-matplotlib` |
| The robot starts a run away from the origin | The robot stays where the last task left it. Restart the simulation. |
| The Gazebo window does not open | Start the launch file with `gui:=false` and use RViz and the plots without it. |
| The yellow line leaves the blue one | The wheel odometry has drifted from the true pose. Restart the simulation to bring them together. |
| RViz shows no green line | The line appears when `square`, `go_to_goal` or `distance_hold` starts. |
