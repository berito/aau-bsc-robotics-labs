#!/usr/bin/env python3
"""Wheel kinematics on the running robot.

Forward: the wheel speeds in /joint_states are integrated into a pose. Inverse: the wheel speeds
that each command on /cmd_vel asks for. Both are saved with /odom and the true pose on Ctrl+C.
"""

import math

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.parameter import Parameter
from sensor_msgs.msg import JointState

from motion_control.common import pose_from_odometry, wrap_angle, write_csv
from motion_control.kinematics import integrate_pose, twist_to_wheels, wheels_to_twist
from motion_control.robot_node import GroundTruth, run

LEFT_JOINT = "left_wheel_joint"
RIGHT_JOINT = "right_wheel_joint"
HEADER = ["t", "x", "y", "theta", "x_odom", "y_odom", "theta_odom", "x_true", "y_true", "theta_true",
          "wheel_left", "wheel_right", "wheel_left_cmd", "wheel_right_cmd"]


class KinematicsNode(Node):

    def __init__(self):
        super().__init__("kinematics", parameter_overrides=[Parameter("use_sim_time", value=True)])
        # Wheel radius and separation of diffdrive_bot, from its URDF
        self.declare_parameter("wheel_radius", 0.08)
        self.declare_parameter("wheel_separation", 0.34)
        self.declare_parameter("sample_period", 0.05)
        self.declare_parameter("output", "results/kinematics.csv")

        self.radius = self.get_parameter("wheel_radius").value
        self.separation = self.get_parameter("wheel_separation").value
        self.output = self.get_parameter("output").value
        self.sample_period = self.get_parameter("sample_period").value

        self.pose = None
        self.last_time = None
        self.last_sample = -1.0
        self.odom = None
        self.command_wheels = (0.0, 0.0)
        self.rows = []

        self.truth = GroundTruth(self)
        self.create_subscription(JointState, "joint_states", self.on_joints, 10)
        self.create_subscription(Odometry, "odom", self.on_odom, 10)
        self.create_subscription(Twist, "cmd_vel", self.on_command, 10)
        self.create_timer(2.0, self.report)

    def on_odom(self, msg):
        self.odom = pose_from_odometry(msg)
        if self.pose is None:
            self.pose = self.odom

    def on_command(self, msg):
        self.command_wheels = twist_to_wheels(msg.linear.x, msg.angular.z, self.radius, self.separation)

    def on_joints(self, msg):
        if self.pose is None or self.truth.pose is None:
            return
        if LEFT_JOINT not in msg.name or RIGHT_JOINT not in msg.name:
            return
        now = msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9
        if self.last_time is None:
            self.last_time = now
            return
        dt = now - self.last_time
        self.last_time = now

        wheel_left = msg.velocity[msg.name.index(LEFT_JOINT)]
        wheel_right = msg.velocity[msg.name.index(RIGHT_JOINT)]
        v, w = wheels_to_twist(wheel_left, wheel_right, self.radius, self.separation)
        self.pose = integrate_pose(*self.pose, v, w, dt)

        if now - self.last_sample >= self.sample_period:
            self.last_sample = now
            self.rows.append([now, *self.pose, *self.odom, *self.truth.pose,
                              wheel_left, wheel_right, *self.command_wheels])

    def report(self):
        if self.pose is None or self.odom is None or self.truth.pose is None:
            return
        error = math.hypot(self.pose[0] - self.odom[0], self.pose[1] - self.odom[1])
        heading_error = wrap_angle(self.pose[2] - self.odom[2])
        true_error = math.hypot(self.pose[0] - self.truth.pose[0], self.pose[1] - self.truth.pose[1])
        true_heading_error = wrap_angle(self.pose[2] - self.truth.pose[2])
        self.get_logger().info(
            f"integrated x={self.pose[0]:.3f} y={self.pose[1]:.3f} theta={self.pose[2]:.3f}; "
            f"from /odom: {error:.3f} m, {heading_error:.3f} rad; "
            f"from the true pose: {true_error:.3f} m, {true_heading_error:.3f} rad")

    def save(self):
        if self.rows:
            write_csv(self.output, HEADER, self.rows)
            # The logger is gone once the context has shut down
            print(f"Saved {len(self.rows)} rows to {self.output}")


def main():
    rclpy.init()
    node = KinematicsNode()
    run(node, on_exit=node.save)


if __name__ == "__main__":
    main()
