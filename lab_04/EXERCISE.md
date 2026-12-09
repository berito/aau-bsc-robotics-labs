# Lab 4 Exercise: Localization, Obstacles, Patrols and Multi-Robot Systems

The exercise has two parts. In part 1 you watch AMCL recover from a wrong start pose, make Nav2 drive
around an obstacle that is not on the map, change the patrol, and navigate on a map of your own. In
part 2 you add a fourth robot to the multi-robot system, find the communication radius at which the
robots still gather, and explain the order in which robots that start in a line gather.

In part 1, as in the lab, the robot navigates on a known map, its odometry comes from Gazebo, and its
start pose is given by hand in RViz or by your node. An obstacle that is not on the map is seen only by
the lidar.

In part 2, as in the lab, the robots share their poses over ROS 2 topics with no loss and no delay,
and do not detect each other with sensors. They gather with a spacing between them, so they do not
drive into each other.

## Before you start

Run Lab 4 on your computer as its [README](README.md) describes: navigation with RViz goals and the
patrol node in part 1, and the launch files of `multi_robot` in part 2.

## Your repository

Do the exercise in a GitHub repository of your own. Create it on GitHub, clone it into the `src`
folder of your workspace, copy `robot_navigation` and `multi_robot` into it and make the lab's copy
invisible to colcon:

```bash
cd ~/ros2_ws/src
git clone <your repository URL>
cp -r aau-bsc-robotics-labs/lab_04/robot_navigation aau-bsc-robotics-labs/lab_04/multi_robot <your repository>/
touch aau-bsc-robotics-labs/lab_04/COLCON_IGNORE
cd ~/ros2_ws
colcon build --symlink-install --packages-up-to robot_navigation multi_robot
```

## Part 1: Localization and navigation

### Question 1: Recover from a wrong start pose

Start `navigation.launch.py`. With **2D Pose Estimate**, set the start pose half a metre away from the
robot and turned by about 45 degrees. Watch the particle cloud and the laser scan in RViz, then send a
goal with **Nav2 Goal**.

**Check.** At first the scan does not line up with the walls of the map. After the robot has driven
about a metre, the particles gather around the robot and the scan lines up with the map.

### Question 2: An obstacle that is not on the map

Start the patrol. In Gazebo, add a box from the Shapes toolbar on the robot's path between two
waypoints.

**Check.** The box appears in the local costmap in RViz, and the robot drives around it and reaches the
next waypoint.

### Question 3: Change the patrol

1. Write a patrol of your own that goes around the outer ring of the world, between the outer pillars
   and the wall, and run it with the `waypoints` parameter, without changing the code.
2. Add a parameter, `wait`, the number of seconds the robot stands still at each waypoint before it
   drives on. Instead of `followWaypoints`, send one waypoint at a time with `goToPose` and wait in
   between.

**Check.** The robot drives your ring, stops at each waypoint for the time you set, and the log shows
each waypoint as it is reached.

### Question 4: Navigate on your own map

Copy one of the maps from your Lab 3 exercise into your repository as `my_map`, or map the world
again as in Lab 3 and save it there:

```bash
cd ~/ros2_ws/src/<your repository>
ros2 run nav2_map_server map_saver_cli -f my_map
```

Start navigation on it and run your patrol:

```bash
ros2 launch turtlebot3_sim navigation.launch.py map:=$HOME/ros2_ws/src/<your repository>/my_map.yaml
```

**Check.** RViz shows your map, and the patrol from Question 3 runs on it.

## Part 2: Multi-robot systems

### Question 1: A fourth robot

Add a fourth robot, `robot4`, to the system, with a start pose and a goal of your choice, without
changing any node. Drive the four robots to their goals in both modes of `goals.launch.py`, then run
`consensus.launch.py` with the four robots. Choose the goals so that no two robots drive across
each other's path: the goal controllers drive straight to the goal and do not avoid other robots.

**Check.** RViz shows four robots and their graph, the log of `goals.launch.py` reports all four goals
reached in `central` and in `onboard` mode, and the consensus run ends with the four robots
gathered, each about the spacing from its neighbours.

### Question 2: The smallest radius at which the robots gather

For the four robots of Question 1, find the smallest communication radius `r` at which they still gather,
to within 0.1 m. First work out from the start poses what it should be, then find it by running
`consensus.launch.py` with different values of `radius`.

**Check.** The value you worked out and the value you found are written down with a few lines on why
they do or do not agree. One figure from `plot_distances.py` shows a run just above that radius, where
all the distances settle near the spacing, and one just below it, where they do not, and the log of `comm_graph`
shows the groups of the run below it.

### Question 3: Robots that start in a line

Give four robots start poses on a straight line, 2 m apart, and run the consensus algorithm with a
radius of 2.5 m. Explain the order in which the robots gather.

**Check.** The figure from `plot_distances.py` shows the distances of the run, and your explanation
states which robots move first and why, and where the robots gather.

## Hand in

Push your work to your repository, with a README that says how to run each question, and submit the
repository's link on Google Classroom.
