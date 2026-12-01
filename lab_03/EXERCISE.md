# Lab 3 Exercise: Detection, Safety Stop and Mapping

In this exercise you add an object for the detector to find, make the safety stop react only to
people, and map `turtlebot3_world` twice to see what closing a loop does to the map.

As in the lab, the detectors are pretrained and know only the 80 COCO classes, the safety stop takes a
fixed area at the bottom centre of the image as the robot's path, and for mapping the robot is driven
by hand, its odometry comes from Gazebo, and nothing in the world moves.

## Before you start

Run Lab 3 on your computer as its [README](README.md) describes: detection, segmentation, the safety
stop, and mapping with the TurtleBot3.

## Your repository

Do the exercise in a GitHub repository of your own. Create it on GitHub, clone it into the `src`
folder of your workspace, copy `robot_perception` into it and make the lab's copy invisible to colcon:

```bash
cd ~/ros2_ws/src
git clone <your repository URL>
cp -r aau-bsc-robotics-labs/lab_03/robot_perception <your repository>/
echo "*.pt" >> <your repository>/.gitignore
touch aau-bsc-robotics-labs/lab_03/robot_perception/COLCON_IGNORE
cd ~/ros2_ws
colcon build --symlink-install --packages-up-to robot_perception
```

## Question 1: A new object

Add one more Gazebo Fuel model to `worlds/perception.sdf`, of a COCO class that is not yet in the
room, where the robot can drive past it. Run the detector so that it keeps only that class, with the
`classes` parameter.

**Check.** While you drive past it, the new object is detected and boxed in `/detections/overlay`,
and no other object is.

## Question 2: Stop only for people

Add a parameter, `stop_classes`, to the safety stop: the COCO class ids it stops for, with all
classes as its default, and add it as a launch argument of `safety_stop.launch.py`. Place a person
and one other object on the robot's way in the world.

**Check.**

```bash
ros2 launch robot_perception safety_stop.launch.py stop_on:=masks stop_classes:="[0]"
```

The robot drives past the other object and stops in front of the person.

## Question 3: Mapping with and without a loop

Map `turtlebot3_world` twice. The first time, drive through the world once and stop away from the
start, without coming back to any place you have seen. The second time, drive around the world and
back to the start, and then around it once more. Save both maps into your repository with
`map_saver_cli`.

**Check.** Both maps, `.pgm` and `.yaml`, are in your repository. Compare them in your README: say
where the walls and the pillars differ, and explain what changed in the second map when the robot
came back to the start.

## Hand in

Push your work to your repository, with a README that says how to run each question, and submit the
repository's link on Google Classroom.
