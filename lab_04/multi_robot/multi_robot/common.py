"""Helpers shared by the nodes of multi_robot: angles, driving toward a point, and the
communication graph of robots that share their positions."""

import math

# One colour per robot, by its position in config/robots.yaml (red, green, blue, ...)
PALETTE = [
    (0.90, 0.20, 0.20),
    (0.20, 0.70, 0.30),
    (0.20, 0.40, 0.90),
    (0.95, 0.75, 0.10),
    (0.60, 0.30, 0.80),
    (0.10, 0.70, 0.80),
    (0.90, 0.50, 0.10),
    (0.50, 0.50, 0.50),
]


def wrap_angle(angle):
    """Angle in (-pi, pi]."""
    return math.atan2(math.sin(angle), math.cos(angle))


def yaw_from_quaternion(q):
    """Yaw of a quaternion with its axis along z."""
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def quaternion_from_yaw(yaw):
    """(x, y, z, w) of a rotation about z."""
    return 0.0, 0.0, math.sin(yaw / 2.0), math.cos(yaw / 2.0)


def clip(value, limit):
    return max(-limit, min(limit, value))


def drive_toward(x, y, yaw, target_x, target_y, k_v, k_w, v_max, w_max):
    """Speed and turn rate that drive a differential-drive robot at (x, y, yaw) toward a point.

    The turn rate is proportional to the heading error. The speed is proportional to the
    distance and goes to zero as the robot faces away from the point, so it turns first.
    """
    dx = target_x - x
    dy = target_y - y
    heading_error = wrap_angle(math.atan2(dy, dx) - yaw)
    v = min(k_v * math.hypot(dx, dy), v_max) * max(0.0, math.cos(heading_error))
    w = clip(k_w * heading_error, w_max)
    return v, w


def follow_velocity(ux, uy, yaw, k_w, v_max, w_max):
    """Speed and turn rate that move a differential-drive robot along the velocity (ux, uy).

    The robot drives backward when the velocity points behind it, so it never turns around.
    """
    heading_error = wrap_angle(math.atan2(uy, ux) - yaw)
    v = min(math.hypot(ux, uy), v_max) * math.cos(heading_error)
    if abs(heading_error) > math.pi / 2:
        heading_error = wrap_angle(heading_error + math.pi)
    return v, clip(k_w * heading_error, w_max)


def distance(a, b):
    """Distance between two (x, y) points."""
    return math.hypot(a[0] - b[0], a[1] - b[1])


def neighbours(name, positions, radius):
    """Names of the robots within `radius` of robot `name`: the disc communication model.

    `positions` maps each robot name to its (x, y).
    """
    here = positions[name]
    return [other for other, there in positions.items()
            if other != name and distance(here, there) <= radius]


def consensus_velocity(name, positions, radius, spacing, gain):
    """Velocity (ux, uy) of robot `name` under the consensus algorithm with a spacing.

    u = gain * sum over the neighbours j of (1 - spacing / d_j) * (p_j - p)

    With spacing 0 this is plain consensus. Otherwise a neighbour closer than spacing pushes.
    """
    here = positions[name]
    ux = uy = 0.0
    for other in neighbours(name, positions, radius):
        there = positions[other]
        apart = distance(here, there)
        if apart == 0.0:
            continue
        pull = gain * (1.0 - spacing / apart)
        ux += pull * (there[0] - here[0])
        uy += pull * (there[1] - here[1])
    return ux, uy


def edges(positions, radius):
    """Pairs of robots that can communicate, each pair once."""
    names = list(positions)
    return [(a, b) for i, a in enumerate(names) for b in names[i + 1:]
            if distance(positions[a], positions[b]) <= radius]


def groups(names, edge_list):
    """Connected groups of robots: lists of names, each group in the order of `names`."""
    parent = {n: n for n in names}

    def find(n):
        while parent[n] != n:
            parent[n] = parent[parent[n]]
            n = parent[n]
        return n

    for a, b in edge_list:
        parent[find(a)] = find(b)

    found = {}
    for n in names:
        found.setdefault(find(n), []).append(n)
    return list(found.values())
