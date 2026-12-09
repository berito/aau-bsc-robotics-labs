"""Messages the nodes publish for RViz, in the world frame."""

import math

from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Path
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy

FRAME = "world"

# Kept for subscribers that join after the message was sent
LATCHED = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL,
                     reliability=ReliabilityPolicy.RELIABLE)


def pose_stamped(x, y, theta, stamp):
    pose = PoseStamped()
    pose.header.frame_id = FRAME
    pose.header.stamp = stamp
    pose.pose.position.x = float(x)
    pose.pose.position.y = float(y)
    pose.pose.orientation.z = math.sin(theta / 2.0)
    pose.pose.orientation.w = math.cos(theta / 2.0)
    return pose


def path(points, stamp):
    """A path through a list of (x, y) points."""
    msg = Path()
    msg.header.frame_id = FRAME
    msg.header.stamp = stamp
    msg.poses = [pose_stamped(x, y, 0.0, stamp) for x, y in points]
    return msg
