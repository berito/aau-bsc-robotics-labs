#!/usr/bin/env python3
"""
Runs on each robot. Drives the robot to its own goal with a proportional controller on its own
pose: decentralized control, one node per robot.

Parameters: goal_x, goal_y (m, world frame), tolerance (m), k_v, k_w (gains), v_max (m/s),
w_max (rad/s).
"""

import math

import rclpy
from geometry_msgs.msg import PoseStamped, Twist
from rclpy.node import Node

from multi_robot.common import drive_toward, yaw_from_quaternion


class RobotController(Node):
    def __init__(self):
        super().__init__("robot_controller")
        self.goal = (self.declare_parameter("goal_x", 0.0).value,
                     self.declare_parameter("goal_y", 0.0).value)
        self.tolerance = self.declare_parameter("tolerance", 0.1).value
        self.k_v = self.declare_parameter("k_v", 0.5).value
        self.k_w = self.declare_parameter("k_w", 1.5).value
        self.v_max = self.declare_parameter("v_max", 0.5).value
        self.w_max = self.declare_parameter("w_max", 1.5).value
        self.reached = False

        self.pub = self.create_publisher(Twist, "cmd_vel", 10)
        self.create_subscription(PoseStamped, "pose", self.on_pose, 10)

    def on_pose(self, msg):
        p = msg.pose.position
        cmd = Twist()
        if math.hypot(self.goal[0] - p.x, self.goal[1] - p.y) > self.tolerance:
            cmd.linear.x, cmd.angular.z = drive_toward(
                p.x, p.y, yaw_from_quaternion(msg.pose.orientation), self.goal[0], self.goal[1],
                self.k_v, self.k_w, self.v_max, self.w_max)
        elif not self.reached:
            self.reached = True
            self.get_logger().info(f"Goal ({self.goal[0]:.2f}, {self.goal[1]:.2f}) reached")
        self.pub.publish(cmd)


def main():
    rclpy.init()
    rclpy.spin(RobotController())
    rclpy.shutdown()


if __name__ == "__main__":
    main()
