#!/usr/bin/env python3
"""Holds a set distance from the wall in front of the robot, measured with the lidar.

The robot first settles at start_distance. Then the set point steps to setpoint and the chosen
controller (bang_bang, p or pid) drives the forward speed from the distance error.
"""

import math

import rclpy
from geometry_msgs.msg import Point
from sensor_msgs.msg import LaserScan
from visualization_msgs.msg import Marker

from motion_control.common import write_csv
from motion_control.controllers import PID, make_controller
from motion_control.robot_node import RobotNode, check_choice, run

# Rays within this angle of straight ahead measure the distance to the wall
FRONT_HALF_ANGLE = math.radians(5.0)
SETPOINT_LINE_HALF_WIDTH = 0.5
SETTLE_TOLERANCE = 0.02
SETTLE_TIME = 1.0


def front_distance(scan):
    """Shortest range straight ahead, or None when no ray hits."""
    ranges = []
    for i, r in enumerate(scan.ranges):
        angle = scan.angle_min + i * scan.angle_increment
        if abs(angle) <= FRONT_HALF_ANGLE and math.isfinite(r):
            ranges.append(r)
    return min(ranges) if ranges else None


def setpoint_line(scan, distance, target):
    """A line across the robot's path, where it stands when it is target from the wall."""
    marker = Marker()
    marker.header = scan.header
    marker.ns = "setpoint"
    marker.type = Marker.LINE_STRIP
    marker.action = Marker.ADD
    marker.pose.orientation.w = 1.0
    marker.scale.x = 0.03
    marker.color.g = 1.0
    marker.color.a = 1.0
    for y in (-SETPOINT_LINE_HALF_WIDTH, SETPOINT_LINE_HALF_WIDTH):
        marker.points.append(Point(x=distance - target, y=y))
    return marker


class DistanceHold(RobotNode):

    def __init__(self):
        super().__init__("distance_hold")
        self.declare_parameter("controller", "p")
        self.declare_parameter("kp", 1.0)
        self.declare_parameter("ki", 0.0)
        self.declare_parameter("kd", 0.0)
        self.declare_parameter("setpoint", 1.0)
        self.declare_parameter("start_distance", 2.0)
        self.declare_parameter("duration", 12.0)
        self.declare_parameter("max_speed", 0.3)
        self.declare_parameter("output", "")

        self.kind = check_choice("controller", self.get_parameter("controller").value,
                                 ("bang_bang", "p", "pid"))
        self.setpoint = self.get_parameter("setpoint").value
        self.start_distance = self.get_parameter("start_distance").value
        self.duration = self.get_parameter("duration").value
        max_speed = self.get_parameter("max_speed").value
        kp = self.get_parameter("kp").value
        ki = self.get_parameter("ki").value
        kd = self.get_parameter("kd").value
        self.controller = make_controller(self.kind, kp, ki, kd, max_speed)
        self.settle_controller = PID(1.0, limit=max_speed)
        self.output = self.get_parameter("output").value or (
            f"results/distance_{self.kind}_kp{kp}_ki{ki}_kd{kd}.csv")

        self.phase = "settle"
        self.settled_since = None
        self.step_time = None
        self.last_time = None
        self.rows = []

        self.setpoint_marker = self.create_publisher(Marker, "setpoint_marker", 10)
        self.create_subscription(LaserScan, "scan", self.on_scan, 10)

    def on_scan(self, scan):
        if self.done:
            return
        distance = front_distance(scan)
        if distance is None:
            return
        now = scan.header.stamp.sec + scan.header.stamp.nanosec * 1e-9
        dt = 0.0 if self.last_time is None else now - self.last_time
        self.last_time = now

        target = self.start_distance if self.phase == "settle" else self.setpoint
        self.setpoint_marker.publish(setpoint_line(scan, distance, target))
        if self.phase == "settle":
            self.settle(distance, now, dt)
        else:
            self.hold(distance, now, dt)

    def settle(self, distance, now, dt):
        error = distance - self.start_distance
        self.drive(self.settle_controller.update(error, dt))
        if abs(error) > SETTLE_TOLERANCE:
            self.settled_since = None
        elif self.settled_since is None:
            self.settled_since = now
        elif now - self.settled_since >= SETTLE_TIME:
            self.phase = "step"
            self.step_time = now
            self.get_logger().info(f"Settled at {distance:.3f} m, set point now {self.setpoint} m")

    def hold(self, distance, now, dt):
        # A positive error drives the robot toward the wall
        command = self.controller.update(distance - self.setpoint, dt)
        self.drive(command)
        self.rows.append([now - self.step_time, distance, self.setpoint, command])
        if now - self.step_time >= self.duration:
            self.finish()

    def finish(self):
        self.done = True
        self.stop()
        write_csv(self.output, ["t", "distance", "setpoint", "command"], self.rows)
        final = self.rows[-1][1]
        overshoot = max(0.0, self.setpoint - min(r[1] for r in self.rows))
        self.get_logger().info(
            f"{self.kind} done: final distance {final:.3f} m (set point {self.setpoint} m), "
            f"overshoot {overshoot:.3f} m. Saved {len(self.rows)} rows to {self.output}")


def main():
    rclpy.init()
    node = DistanceHold()
    run(node, on_exit=node.stop)


if __name__ == "__main__":
    main()
