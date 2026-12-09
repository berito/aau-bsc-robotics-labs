#!/usr/bin/env python3
"""
Runs on each robot: the consensus algorithm with a spacing between the robots
(multi_robot.common.consensus_velocity), on the poses of the robots within `radius`.
"""

import math

import rclpy
from geometry_msgs.msg import PoseStamped, Twist
from rclpy.node import Node

from multi_robot.common import consensus_velocity, follow_velocity, yaw_from_quaternion


class Consensus(Node):
    def __init__(self):
        super().__init__("consensus")
        self.names = list(self.declare_parameter("robots", ["robot1"]).value)
        self.declare_parameter("radius", 3.0)
        self.spacing = self.declare_parameter("spacing", 1.2).value
        self.gain = self.declare_parameter("gain", 0.5).value
        self.v_max = self.declare_parameter("v_max", 0.5).value
        self.w_max = self.declare_parameter("w_max", 1.5).value
        self.k_w = self.declare_parameter("k_w", 1.5).value
        self.stop_below = self.declare_parameter("stop_below", 0.02).value

        # The robot's own name is the namespace of this node
        self.me = self.get_namespace().strip("/")
        self.positions = {}
        self.yaw = 0.0
        for name in self.names:
            self.create_subscription(PoseStamped, f"/{name}/pose",
                                     lambda msg, n=name: self.on_pose(n, msg), 10)
        self.pub = self.create_publisher(Twist, "cmd_vel", 10)
        self.create_timer(0.05, self.control)

    def on_pose(self, name, msg):
        self.positions[name] = (msg.pose.position.x, msg.pose.position.y)
        if name == self.me:
            self.yaw = yaw_from_quaternion(msg.pose.orientation)

    def control(self):
        # The robots start together, once every robot has been spawned
        if len(self.positions) < len(self.names):
            return
        ux, uy = consensus_velocity(self.me, self.positions, self.get_parameter("radius").value,
                                    self.spacing, self.gain)
        cmd = Twist()
        if math.hypot(ux, uy) > self.stop_below:
            cmd.linear.x, cmd.angular.z = follow_velocity(ux, uy, self.yaw,
                                                          self.k_w, self.v_max, self.w_max)
        self.pub.publish(cmd)


def main():
    rclpy.init()
    rclpy.spin(Consensus())
    rclpy.shutdown()


if __name__ == "__main__":
    main()
