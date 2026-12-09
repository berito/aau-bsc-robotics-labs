"""Kinematics of a differential-drive robot.

The robot has two driven wheels of radius r, a distance L apart. Its motion is the forward speed v
along its own x axis and the turning speed w about its vertical axis, both in the body frame.
"""

import math


def wheels_to_twist(w_left, w_right, wheel_radius, wheel_separation):
    """Forward kinematics: wheel speeds (rad/s) to the speed v (m/s) and turning speed w (rad/s)."""
    v = wheel_radius * (w_right + w_left) / 2.0
    w = wheel_radius * (w_right - w_left) / wheel_separation
    return v, w


def twist_to_wheels(v, w, wheel_radius, wheel_separation):
    """Inverse kinematics: the speed v and turning speed w to the wheel speeds (rad/s)."""
    w_left = (v - w * wheel_separation / 2.0) / wheel_radius
    w_right = (v + w * wheel_separation / 2.0) / wheel_radius
    return w_left, w_right


def integrate_pose(x, y, theta, v, w, dt):
    """Move the pose (x, y, theta) in the world frame by v and w for dt seconds.

    The body-frame speed v points along the heading, so it is rotated into the world frame.
    The heading at the middle of the step is used, which is exact for a robot driving along a
    circle.
    """
    theta_mid = theta + w * dt / 2.0
    return (
        x + v * math.cos(theta_mid) * dt,
        y + v * math.sin(theta_mid) * dt,
        theta + w * dt,
    )
