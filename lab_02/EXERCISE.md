# Lab 2 Exercise: Colours, Sizes, Tables and Baskets

In this exercise you change the pick-and-place task three times: the arm picks only the cubes of one
colour, carries the cubes from one table to a basket on a second table, and sorts the cubes by colour
into three baskets.

As in the lab, no camera is used: the position, colour and size of every table, basket and cube are
known, and you give them in your code or as parameters, in the arm's base frame, `fr3_link0`.

## Before you start

Run Lab 2 on your computer as its [README](README.md) describes: the pick-and-place task on mock
hardware.

## Your repository

Do the exercise in a GitHub repository of your own. Create it on GitHub, clone it into the `src`
folder of your workspace, copy `fr3_pick_place` into it and make the lab's copy invisible to colcon:

```bash
cd ~/ros2_ws/src
git clone <your repository URL>
cp -r aau-bsc-robotics-labs/lab_02/fr3_pick_place <your repository>/
touch aau-bsc-robotics-labs/lab_02/COLCON_IGNORE
cd ~/ros2_ws
colcon build --symlink-install --packages-up-to fr3_pick_place
```

Every question runs on mock hardware: `ros2 launch fr3_pick_place sim.launch.py`.

## Question 1: Pick one colour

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

## Question 2: Two tables

Add a second table beside the first, within the arm's reach, and move the basket onto it. The cubes
stay on the first table. The arm picks each cube from the first table and drops it into the basket on
the second, planning around both tables.

**Check.** RViz shows the two tables, the basket on the second one, and every cube in the basket at
the end, with no collision reported in the log.

## Question 3: A basket for each colour

Put three baskets on the table, one for each colour, and the six cubes of Question 1 in front of
them. The arm picks every cube and drops it into the basket of its colour.

**Check.** RViz shows each basket holding the two cubes of its colour, and the table empty of cubes.

## Hand in

Push your work to your repository, with a README that says how to run each question, and submit the
repository's link on Google Classroom.
