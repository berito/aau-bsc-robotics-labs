#!/usr/bin/env python3
"""
One node that drives all the robots: centralized control. It reads every robot's pose on
/<name>/pose and sends every robot's command on /<name>/cmd_vel, with the same proportional
controller as robot_controller.py.

Parameters: robots (names), goals (x and y of each robot's goal, one flat list in the order of
robots), tolerance (m), k_v, k_w (gains), v_max (m/s), w_max (rad/s).
"""

import math

import rclpy
from geometry_msgs.msg import PoseStamped, Twist
from rclpy.node import Node

from multi_robot.common import drive_toward, yaw_from_quaternion


class CentralController(Node):
    def __init__(self):
        super().__init__("central_controller")
        self.names = list(self.declare_parameter("robots", ["robot1"]).value)
        flat = list(self.declare_parameter("goals", [0.0, 0.0]).value)
        self.goals = {name: (flat[2 * i], flat[2 * i + 1]) for i, name in enumerate(self.names)
                      if 2 * i + 1 < len(flat)}
        self.tolerance = self.declare_parameter("tolerance", 0.1).value
        self.k_v = self.declare_parameter("k_v", 0.5).value
        self.k_w = self.declare_parameter("k_w", 1.5).value
        self.v_max = self.declare_parameter("v_max", 0.5).value
        self.w_max = self.declare_parameter("w_max", 1.5).value

        self.poses = {}
        self.reached = set()
        self.pubs = {}
        for name in self.names:
            self.pubs[name] = self.create_publisher(Twist, f"/{name}/cmd_vel", 10)
            self.create_subscription(PoseStamped, f"/{name}/pose",
                                     lambda msg, n=name: self.poses.__setitem__(n, msg.pose), 10)
        self.create_timer(0.05, self.control)

    def control(self):
        for name, goal in self.goals.items():
            if name not in self.poses:
                continue
            p = self.poses[name].position
            cmd = Twist()
            if math.hypot(goal[0] - p.x, goal[1] - p.y) > self.tolerance:
                cmd.linear.x, cmd.angular.z = drive_toward(
                    p.x, p.y, yaw_from_quaternion(self.poses[name].orientation), goal[0], goal[1],
                    self.k_v, self.k_w, self.v_max, self.w_max)
            elif name not in self.reached:
                self.reached.add(name)
                self.get_logger().info(f"{name}: goal ({goal[0]:.2f}, {goal[1]:.2f}) reached")
            self.pubs[name].publish(cmd)


def main():
    rclpy.init()
    rclpy.spin(CentralController())
    rclpy.shutdown()


if __name__ == "__main__":
    main()
