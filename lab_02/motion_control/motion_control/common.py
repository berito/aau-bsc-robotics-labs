"""Angles, poses, limits and result files."""

import csv
import math
import os


def yaw_from_quaternion(q):
    """Rotation about the vertical axis, in rad, of an orientation quaternion."""
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def wrap_angle(angle):
    """Angle wrapped to [-pi, pi]."""
    return math.atan2(math.sin(angle), math.cos(angle))


def pose_from_odometry(msg):
    """(x, y, theta) of an Odometry message."""
    p = msg.pose.pose
    return p.position.x, p.position.y, yaw_from_quaternion(p.orientation)


def clamp(value, low, high):
    return max(low, min(high, value))


def write_csv(path, header, rows):
    """Write rows under a header, creating the folder of the file when it is missing."""
    folder = os.path.dirname(os.path.abspath(path))
    os.makedirs(folder, exist_ok=True)
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)


def read_csv(path):
    """Read a result file into a dictionary of column name to list of floats."""
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        columns = {name: [] for name in reader.fieldnames}
        for row in reader:
            for name, value in row.items():
                columns[name].append(float(value))
    return columns
