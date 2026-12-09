#!/usr/bin/env python3
"""Drives the robot to a goal pose (x, y, theta) with P or PID control.

First the robot drives to the goal point, steering toward it. Then it turns on the spot to the
goal heading.
"""

import math

import rclpy
from geometry_msgs.msg import PoseStamped

from motion_control.common import wrap_angle, write_csv
from motion_control.controllers import pid_from_parameters
from motion_control.display import LATCHED, pose_stamped
from motion_control.robot_node import RobotNode, check_choice, run

CONTROL_PERIOD = 0.02
# Close to the goal the direction to it changes too fast to steer by
FINAL_APPROACH = 0.1


class GoToGoal(RobotNode):

    def __init__(self):
        super().__init__("go_to_goal")
        self.declare_parameter("goal_x", 1.5)
        self.declare_parameter("goal_y", 1.0)
        self.declare_parameter("goal_theta", 0.0)
        self.declare_parameter("feedback", "ground_truth")
        self.declare_parameter("controller", "p")
        self.declare_parameter("kp_distance", 0.8)
        self.declare_parameter("ki_distance", 0.0)
        self.declare_parameter("kd_distance", 0.0)
        self.declare_parameter("kp_heading", 2.0)
        self.declare_parameter("ki_heading", 0.0)
        self.declare_parameter("kd_heading", 0.0)
        self.declare_parameter("max_speed", 0.4)
        self.declare_parameter("max_turn_rate", 1.0)
        self.declare_parameter("position_tolerance", 0.03)
        self.declare_parameter("heading_tolerance", 0.03)
        self.declare_parameter("output", "")

        self.goal = (self.get_parameter("goal_x").value, self.get_parameter("goal_y").value,
                     self.get_parameter("goal_theta").value)
        self.feedback = check_choice("feedback", self.get_parameter("feedback").value,
                                     ("ground_truth", "odom"))
        self.kind = check_choice("controller", self.get_parameter("controller").value, ("p", "pid"))
        self.distance_pid = pid_from_parameters(self, "distance", self.kind,
                                                self.get_parameter("max_speed").value)
        self.heading_pid = pid_from_parameters(self, "heading", self.kind,
                                               self.get_parameter("max_turn_rate").value)
        self.position_tolerance = self.get_parameter("position_tolerance").value
        self.heading_tolerance = self.get_parameter("heading_tolerance").value
        goal_name = "_".join(str(v) for v in self.goal)
        self.output = self.get_parameter("output").value or (
            f"results/goal_{self.kind}_{self.feedback}_{goal_name}.csv")

        self.phase = "drive"
        self.rows = []
        self.last_time = None

        self.goal_pose = self.create_publisher(PoseStamped, "goal_pose", LATCHED)
        self.create_timer(CONTROL_PERIOD, self.step)
        self.create_timer(2.0, self.report)

    def step(self):
        if not self.has_pose() or self.done:
            return
        now = self.now()
        if self.last_time is None:
            self.goal_pose.publish(pose_stamped(*self.goal, self.get_clock().now().to_msg()))
        dt = 0.0 if self.last_time is None else now - self.last_time
        self.last_time = now
        self.rows.append([now, *self.odom_pose, *self.truth.pose])

        if self.phase == "drive":
            self.drive_to_point(dt)
        else:
            self.turn_to_heading(dt)

    def drive_to_point(self, dt):
        x, y, theta = self.pose(self.feedback)
        gx, gy, _ = self.goal
        distance = math.hypot(gx - x, gy - y)
        if distance < self.position_tolerance:
            self.stop()
            self.heading_pid.reset()
            self.phase = "align"
            return
        if distance < FINAL_APPROACH:
            self.drive(self.distance_pid.update(distance, dt))
            return
        heading_error = wrap_angle(math.atan2(gy - y, gx - x) - theta)
        # Slow down while the robot points away from the goal
        v = self.distance_pid.update(distance, dt) * max(0.0, math.cos(heading_error))
        self.drive(v, self.heading_pid.update(heading_error, dt))

    def turn_to_heading(self, dt):
        heading_error = wrap_angle(self.goal[2] - self.pose(self.feedback)[2])
        if abs(heading_error) < self.heading_tolerance:
            self.finish()
            return
        self.drive(0.0, self.heading_pid.update(heading_error, dt))

    def report(self):
        if self.done or not self.rows:
            return
        x, y, theta = self.pose(self.feedback)
        gx, gy, gtheta = self.goal
        self.get_logger().info(
            f"{self.phase}: {math.hypot(gx - x, gy - y):.3f} m from the goal, "
            f"heading error {wrap_angle(gtheta - theta):.3f} rad")

    def finish(self):
        self.done = True
        self.stop()
        write_csv(self.output, ["t", "x", "y", "theta", "x_true", "y_true", "theta_true"], self.rows)
        gx, gy, gtheta = self.goal
        x, y, theta = self.truth.pose
        ox, oy, otheta = self.odom_pose
        self.get_logger().info(
            f"{self.kind} with {self.feedback} feedback, goal ({gx}, {gy}, {gtheta}): "
            f"truly at ({x:.3f}, {y:.3f}, {theta:.3f}), {math.hypot(gx - x, gy - y):.3f} m and "
            f"{wrap_angle(gtheta - theta):.3f} rad from the goal; /odom says "
            f"{math.hypot(gx - ox, gy - oy):.3f} m and {wrap_angle(gtheta - otheta):.3f} rad. "
            f"Took {self.rows[-1][0] - self.rows[0][0]:.1f} s. "
            f"Saved {len(self.rows)} rows to {self.output}")


def main():
    rclpy.init()
    node = GoToGoal()
    run(node, on_exit=node.stop)


if __name__ == "__main__":
    main()
