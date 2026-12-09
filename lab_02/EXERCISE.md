# Lab 2 Exercise: Motion Control, Colours, Sizes, Tables and Baskets

The exercise has two parts. In part 1 you work out the wheel speeds of a circle, tune a PID
controller that holds a distance from a wall, and drive a robot through three goal poses. In part 2
you change the pick-and-place task three times: the arm picks only the cubes of one colour, carries
the cubes from one table to a basket on a second table, and sorts the cubes by colour into three
baskets.

In part 1 the robot is `diffdrive_bot` in the wall world of `motion_control`. The simulation has no
sensor noise, and the true pose of the robot is available on `/ground_truth`, next to its odometry.

In part 2, as in the lab, no camera is used: the position, colour and size of every table, basket and
cube are known, and you give them in your code or as parameters, in the arm's base frame, `fr3_link0`.

## Before you start

Run each part of Lab 2 on your computer as its [README](README.md) describes: the motion control tasks
of part 1 in the Gazebo simulation, and the pick-and-place task of part 2 on mock hardware.

## Your repository

Do the exercise in a GitHub repository of your own. Create it on GitHub, clone it into the `src`
folder of your workspace, copy the packages into it and make the lab's copies invisible to colcon:

```bash
cd ~/ros2_ws/src
git clone <your repository URL>
cp -r aau-bsc-robotics-labs/lab_02/motion_control <your repository>/
cp -r aau-bsc-robotics-labs/lab_02/fr3_pick_place <your repository>/
touch aau-bsc-robotics-labs/lab_02/COLCON_IGNORE
cd ~/ros2_ws
colcon build --symlink-install --packages-up-to motion_control
colcon build --symlink-install --packages-up-to fr3_pick_place
```

Every question of part 1 runs in Gazebo after `ros2 launch motion_control sim.launch.py`. Every
question of part 2 runs on mock hardware: `ros2 launch fr3_pick_place sim.launch.py`.

## Part 1: Mobile robot motion control

### Question 1: Wheel speeds on a circle

The robot drives a circle of radius 0.8 m at a forward speed of 0.2 m/s. Compute by hand the speed of
each wheel in rad/s, and check your numbers against `twist_to_wheels` in
`motion_control/kinematics.py` and against the `wheel_left_cmd` and `wheel_right_cmd` columns of the
file the `kinematics` node saves. Then drive one lap, with the `kinematics` node running and the
commands on `/cmd_vel` that give this circle, and measure the radius of the path: from `/odom`, from
the pose integrated from the wheel speeds, and from the true path.

**Check.** The three radii are written down next to the radius you commanded, with a few lines on
why they do or do not agree, and the figure from `plot_results kinematics` shows the three paths.

### Question 2: Tune the PID controller

Tune `kp`, `ki` and `kd` of the PID controller that holds the distance from the wall, for the step
from 2 m to 1 m: the robot should be within 2 cm of the set point as soon as possible, with no more
than 2 cm of overshoot. Compare it with the best P controller you can find and with the bang-bang
controller.

**Check.** One figure from `plot_results distance` shows at least three PID gain sets, the best P
controller and the bang-bang controller. Beside it, the overshoot and the time to reach 2 cm of the
set point are written down for each of them, and the gains you chose are named.

### Question 3: Three goal poses in a row

Change `go_to_goal` so that it drives the robot through three goal poses in a row with a P
controller: (1.5 m, 0.0 m, 0 rad), then (1.5 m, 1.0 m, 1.57 rad), then (0.5 m, 1.0 m, 3.14 rad). Each
pose is reached before the next one starts.

**Check.** The figure from `plot_results goal` shows the true path through the three poses, and the
log states for each pose how far the robot ended from it by the true pose: within 0.1 m and 0.1 rad.

## Part 2: Pick-and-place with the Franka FR3

### Question 1: Pick one colour

Put six cubes on the table: two red, two green and two blue, one of each colour 4 cm and the other
3 cm. Add a parameter, `color`, that takes `red`, `green` or `blue`. The arm picks only the cubes of
that colour and drops them into the basket; the other cubes stay on the table. The gripper closes to
the size of each cube it picks. The node accepts at most three cubes and colours them in order;
change both.

**Check.**

```bash
ros2 run fr3_pick_place pick_place --ros-args -p color:=green
```

RViz shows both green cubes in the basket and the four other cubes where they were. Run it again
with `red` and with `blue`.

### Question 2: Two tables

Add a second table beside the first, within the arm's reach, and move the basket onto it. The cubes
stay on the first table. The arm picks each cube from the first table and drops it into the basket on
the second, planning around both tables.

**Check.** RViz shows the two tables, the basket on the second one, and every cube in the basket at
the end, with no collision reported in the log.

### Question 3: A basket for each colour

Put three baskets on the table, one for each colour, and the six cubes of Part 2, Question 1 in front of
them. The arm picks every cube and drops it into the basket of its colour.

**Check.** RViz shows each basket holding the two cubes of its colour, and the table empty of cubes.

## Hand in

Push your work to your repository, with a README that says how to run each question of both parts and
holds the figures and the written answers of part 1, and submit the repository's link on Google
Classroom.
