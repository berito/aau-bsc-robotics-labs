#!/usr/bin/env python3
"""Shows the robot in RViz where it really is, with the paths it has driven.

Publishes the transform world -> odom that puts the robot model at its true pose, the true path
and the odometry path. Both paths restart when a new plan or goal is published.
"""

import math

import rclpy
from geometry_msgs.msg import PoseStamped, TransformStamped
from nav_msgs.msg import Odometry, Path
from rclpy.node import Node
from rclpy.parameter import Parameter
from tf2_ros import TransformBroadcaster

from motion_control.common import pose_from_odometry
from motion_control.display import FRAME, LATCHED, path
from motion_control.robot_node import AXLE_OFFSET, GroundTruth, run

PERIOD = 0.2
MIN_STEP = 0.02
MAX_POINTS = 2000


class PathTrace(Node):

    def __init__(self):
        super().__init__("path_trace", parameter_overrides=[Parameter("use_sim_time", value=True)])
        self.odom_pose = None
        self.true_points = []
        self.odom_points = []

        self.truth = GroundTruth(self)
        self.tf = TransformBroadcaster(self)
        self.true_path = self.create_publisher(Path, "true_path", 10)
        self.odom_path = self.create_publisher(Path, "odom_path", 10)
        self.create_subscription(Odometry, "odom", self.on_odom, 10)
        self.create_subscription(Path, "planned_path", self.clear, LATCHED)
        self.create_subscription(PoseStamped, "goal_pose", self.clear, LATCHED)
        self.create_timer(PERIOD, self.step)

    def on_odom(self, msg):
        self.odom_pose = pose_from_odometry(msg)
        if self.truth.pose is not None:
            self.publish_world_to_odom(msg)

    def publish_world_to_odom(self, msg):
        """The transform that moves the robot from where /odom puts it to where it is."""
        x, y, theta = self.truth.pose
        # The robot's origin is behind its axle
        x -= AXLE_OFFSET * math.cos(theta)
        y -= AXLE_OFFSET * math.sin(theta)
        ox, oy, otheta = self.odom_pose
        rotation = theta - otheta

        t = TransformStamped()
        t.header.stamp = msg.header.stamp
        t.header.frame_id = FRAME
        t.child_frame_id = msg.header.frame_id
        t.transform.translation.x = x - (ox * math.cos(rotation) - oy * math.sin(rotation))
        t.transform.translation.y = y - (ox * math.sin(rotation) + oy * math.cos(rotation))
        t.transform.rotation.z = math.sin(rotation / 2.0)
        t.transform.rotation.w = math.cos(rotation / 2.0)
        self.tf.sendTransform(t)

    def clear(self, _msg):
        self.true_points.clear()
        self.odom_points.clear()

    @staticmethod
    def add(points, pose):
        if not points or math.hypot(pose[0] - points[-1][0], pose[1] - points[-1][1]) >= MIN_STEP:
            points.append(pose[:2])
            del points[:-MAX_POINTS]

    def step(self):
        if self.odom_pose is None or self.truth.pose is None:
            return
        stamp = self.get_clock().now().to_msg()
        self.add(self.true_points, self.truth.pose)
        self.add(self.odom_points, self.odom_pose)
        self.true_path.publish(path(self.true_points, stamp))
        self.odom_path.publish(path(self.odom_points, stamp))


def main():
    rclpy.init()
    run(PathTrace())


if __name__ == "__main__":
    main()
