"""The robot's true pose, the base node for the tasks that drive the robot, and their run loop."""

import math

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.parameter import Parameter
from tf2_msgs.msg import TFMessage

from motion_control.common import pose_from_odometry, yaw_from_quaternion

# Distance from the origin of diffdrive_bot to its axle (wheel_x in its URDF)
AXLE_OFFSET = 0.10


class GroundTruth:
    """The robot's true pose from Gazebo (/ground_truth), None until the first message.

    The pose is that of the axle midpoint, the point /odom tracks, with the same origin as /odom.
    """

    def __init__(self, node):
        self.pose = None
        node.create_subscription(TFMessage, "ground_truth", self.on_message, 10)

    def on_message(self, msg):
        if not msg.transforms:
            return
        # The first transform is the robot itself, the others its links
        t = msg.transforms[0].transform
        theta = yaw_from_quaternion(t.rotation)
        self.pose = (t.translation.x + AXLE_OFFSET * (math.cos(theta) - 1.0),
                     t.translation.y + AXLE_OFFSET * math.sin(theta), theta)


class RobotNode(Node):
    """A node that reads the robot's odometry and true pose and sends it speed commands."""

    def __init__(self, name):
        super().__init__(name, parameter_overrides=[Parameter("use_sim_time", value=True)])
        self.odom_pose = None
        self.truth = GroundTruth(self)
        self.done = False
        self.cmd_vel = self.create_publisher(Twist, "cmd_vel", 10)
        self.create_subscription(Odometry, "odom", self.on_odom, 10)

    def on_odom(self, msg):
        self.odom_pose = pose_from_odometry(msg)

    def has_pose(self):
        return self.odom_pose is not None and self.truth.pose is not None

    def pose(self, feedback):
        """The pose a controller reads: ground_truth or odom."""
        return self.truth.pose if feedback == "ground_truth" else self.odom_pose

    def now(self):
        return self.get_clock().now().nanoseconds * 1e-9

    def drive(self, v, w=0.0):
        twist = Twist()
        twist.linear.x = float(v)
        twist.angular.z = float(w)
        self.cmd_vel.publish(twist)

    def stop(self):
        if rclpy.ok():
            self.drive(0.0, 0.0)


def check_choice(name, value, choices):
    if value not in choices:
        raise ValueError(f"{name} must be one of {', '.join(choices)}, not '{value}'")
    return value


def run(node, on_exit=None):
    """Spin the node until it is done or stopped with Ctrl+C, then call on_exit."""
    try:
        while rclpy.ok() and not getattr(node, "done", False):
            rclpy.spin_once(node, timeout_sec=0.1)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    except Exception:
        # Ctrl+C can shut the context down in the middle of a spin
        if rclpy.ok():
            raise
    finally:
        if on_exit:
            on_exit()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
