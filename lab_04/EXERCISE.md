# Lab 4 Exercise: Localization, Obstacles and Patrols

In this exercise you watch AMCL recover from a wrong start pose, make Nav2 drive around an obstacle that
is not on the map, change the patrol, and navigate on a map of your own.

As in the lab, the robot navigates on a known map, its odometry comes from Gazebo, and its start pose
is given by hand in RViz or by your node. An obstacle that is not on the map is seen only by the
lidar.

## Before you start

Run Lab 4 on your computer as its [README](README.md) describes: navigation with RViz goals and the
patrol node.

## Your repository

Do the exercise in a GitHub repository of your own. Create it on GitHub, clone it into the `src`
folder of your workspace, copy `robot_navigation` into it and make the lab's copy invisible to colcon:

```bash
cd ~/ros2_ws/src
git clone <your repository URL>
cp -r aau-bsc-robotics-labs/lab_04/robot_navigation <your repository>/
touch aau-bsc-robotics-labs/lab_04/COLCON_IGNORE
cd ~/ros2_ws
colcon build --symlink-install --packages-up-to robot_navigation
```

## Question 1: Recover from a wrong start pose

Start `navigation.launch.py`. With **2D Pose Estimate**, set the start pose half a metre away from the
robot and turned by about 45 degrees. Watch the particle cloud and the laser scan in RViz, then send a
goal with **Nav2 Goal**.

**Check.** At first the scan does not line up with the walls of the map. After the robot has driven
about a metre, the particles gather around the robot and the scan lines up with the map.

## Question 2: An obstacle that is not on the map

Start the patrol. In Gazebo, add a box from the Shapes toolbar on the robot's path between two
waypoints.

**Check.** The box appears in the local costmap in RViz, and the robot drives around it and reaches the
next waypoint.

## Question 3: Change the patrol

1. Write a patrol of your own that goes around the outer ring of the world, between the outer pillars
   and the wall, and run it with the `waypoints` parameter, without changing the code.
2. Add a parameter, `wait`, the number of seconds the robot stands still at each waypoint before it
   drives on. Instead of `followWaypoints`, send one waypoint at a time with `goToPose` and wait in
   between.

**Check.** The robot drives your ring, stops at each waypoint for the time you set, and the log shows
each waypoint as it is reached.

## Question 4: Navigate on your own map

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

## Hand in

Push your work to your repository, with a README that says how to run each question, and submit the
repository's link on Google Classroom.
