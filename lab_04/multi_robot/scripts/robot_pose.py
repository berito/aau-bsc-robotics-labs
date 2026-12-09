#!/usr/bin/env python3
"""
Runs on each robot. Publishes the robot's pose in the shared `world` frame on `pose`: its
odometry, which starts at zero where it was spawned, moved to its start pose (x0, y0, yaw0).
"""

import math

import rclpy
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry
from rclpy.node import Node

from multi_robot.common import quaternion_from_yaw, yaw_from_quaternion


class RobotPose(Node):
    def __init__(self):
        super().__init__("robot_pose")
        self.x0 = self.declare_parameter("x0", 0.0).value
        self.y0 = self.declare_parameter("y0", 0.0).value
        self.yaw0 = self.declare_parameter("yaw0", 0.0).value

        self.pub = self.create_publisher(PoseStamped, "pose", 10)
        self.create_subscription(Odometry, "odom", self.on_odom, 10)

    def on_odom(self, msg):
        p = msg.pose.pose.position
        c, s = math.cos(self.yaw0), math.sin(self.yaw0)

        out = PoseStamped()
        out.header.stamp = msg.header.stamp
        out.header.frame_id = "world"
        out.pose.position.x = self.x0 + c * p.x - s * p.y
        out.pose.position.y = self.y0 + s * p.x + c * p.y
        qx, qy, qz, qw = quaternion_from_yaw(self.yaw0 + yaw_from_quaternion(msg.pose.pose.orientation))
        out.pose.orientation.x, out.pose.orientation.y = qx, qy
        out.pose.orientation.z, out.pose.orientation.w = qz, qw
        self.pub.publish(out)


def main():
    rclpy.init()
    rclpy.spin(RobotPose())
    rclpy.shutdown()


if __name__ == "__main__":
    main()
