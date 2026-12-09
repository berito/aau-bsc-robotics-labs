#!/usr/bin/env python3
"""Drives a square, open loop or closed loop.

Open loop: each side and each corner runs for a set time at a set speed.
Closed loop: each side ends when the robot has driven the side length and each corner when the
heading has reached the next side's heading, with a P or PID controller on each error.
"""

import math

import rclpy
from nav_msgs.msg import Path

from motion_control.common import wrap_angle, write_csv
from motion_control.controllers import pid_from_parameters
from motion_control.display import LATCHED, path
from motion_control.robot_node import RobotNode, check_choice, run

CONTROL_PERIOD = 0.02
PAUSE = 0.5
SIDES = 4
DISTANCE_TOLERANCE = 0.005
HEADING_TOLERANCE = 0.01


class Square(RobotNode):

    def __init__(self):
        super().__init__("square")
        self.declare_parameter("mode", "closed")
        self.declare_parameter("feedback", "ground_truth")
        self.declare_parameter("controller", "p")
        self.declare_parameter("side", 1.0)
        self.declare_parameter("speed", 0.2)
        self.declare_parameter("turn_rate", 0.5)
        self.declare_parameter("kp_distance", 1.0)
        self.declare_parameter("ki_distance", 0.0)
        self.declare_parameter("kd_distance", 0.0)
        self.declare_parameter("kp_heading", 1.5)
        self.declare_parameter("ki_heading", 0.0)
        self.declare_parameter("kd_heading", 0.0)
        self.declare_parameter("output", "")

        self.mode = check_choice("mode", self.get_parameter("mode").value, ("open", "closed"))
        self.feedback = check_choice("feedback", self.get_parameter("feedback").value,
                                     ("ground_truth", "odom"))
        kind = check_choice("controller", self.get_parameter("controller").value, ("p", "pid"))
        self.side = self.get_parameter("side").value
        self.speed = self.get_parameter("speed").value
        self.turn_rate = self.get_parameter("turn_rate").value
        self.distance_pid = pid_from_parameters(self, "distance", kind, self.speed)
        self.heading_pid = pid_from_parameters(self, "heading", kind, self.turn_rate)

        run_name = "open" if self.mode == "open" else f"closed_{kind}_{self.feedback}"
        self.output = self.get_parameter("output").value or f"results/square_{run_name}.csv"

        self.rows = []
        self.sides_done = 0
        self.state = None
        self.after_pause = None
        self.heading0 = None
        self.segment_start_time = None
        self.segment_start_pose = None
        self.last_time = None

        self.planned_path = self.create_publisher(Path, "planned_path", LATCHED)
        self.create_timer(CONTROL_PERIOD, self.step)

    def side_heading(self, k):
        return self.heading0 + k * math.pi / 2

    def publish_plan(self):
        x, y, _ = self.pose(self.feedback)
        corners = [(x, y)]
        for k in range(SIDES):
            x += self.side * math.cos(self.side_heading(k))
            y += self.side * math.sin(self.side_heading(k))
            corners.append((x, y))
        self.planned_path.publish(path(corners, self.get_clock().now().to_msg()))

    def start_segment(self, state):
        self.state = state
        self.segment_start_time = self.now()
        self.segment_start_pose = self.pose(self.feedback)
        self.distance_pid.reset()
        self.heading_pid.reset()

    def step(self):
        if not self.has_pose() or self.done:
            return
        if self.state is None:
            self.heading0 = self.pose(self.feedback)[2]
            self.publish_plan()
            self.start_segment("drive")

        now = self.now()
        self.rows.append([now, *self.odom_pose, *self.truth.pose])
        dt = 0.0 if self.last_time is None else now - self.last_time
        self.last_time = now
        elapsed = now - self.segment_start_time

        if self.state == "pause":
            self.drive(0.0, 0.0)
            if elapsed >= PAUSE:
                self.start_segment(self.after_pause)
            return

        if self.state == "drive":
            v, w, finished = self.drive_side(elapsed, dt)
        else:
            v, w, finished = self.turn_corner(elapsed, dt)
        self.drive(v, w)
        if finished:
            self.end_segment()

    def drive_side(self, elapsed, dt):
        if self.mode == "open":
            return self.speed, 0.0, elapsed >= self.side / self.speed
        x, y, theta = self.pose(self.feedback)
        x0, y0, _ = self.segment_start_pose
        remaining = self.side - math.hypot(x - x0, y - y0)
        heading_error = wrap_angle(self.side_heading(self.sides_done) - theta)
        v = max(0.0, self.distance_pid.update(remaining, dt))
        w = self.heading_pid.update(heading_error, dt)
        return v, w, remaining < DISTANCE_TOLERANCE

    def turn_corner(self, elapsed, dt):
        if self.mode == "open":
            return 0.0, self.turn_rate, elapsed >= (math.pi / 2) / self.turn_rate
        theta = self.pose(self.feedback)[2]
        remaining = wrap_angle(self.side_heading(self.sides_done + 1) - theta)
        return 0.0, self.heading_pid.update(remaining, dt), abs(remaining) < HEADING_TOLERANCE

    def end_segment(self):
        self.stop()
        if self.state == "turn":
            self.sides_done += 1
            if self.sides_done == SIDES:
                self.finish()
                return
        self.after_pause = "turn" if self.state == "drive" else "drive"
        self.start_segment("pause")

    def finish(self):
        self.done = True
        write_csv(self.output, ["t", "x", "y", "theta", "x_true", "y_true", "theta_true"], self.rows)
        x0, y0, th0 = self.rows[0][4:]
        x, y, th = self.rows[-1][4:]
        ox0, oy0, _ = self.rows[0][1:4]
        ox, oy, _ = self.rows[-1][1:4]
        self.get_logger().info(
            f"Square done ({self.mode} loop). True end {math.hypot(x - x0, y - y0):.3f} m from the "
            f"true start, heading error {math.degrees(wrap_angle(th - th0)):.1f} deg; /odom says "
            f"{math.hypot(ox - ox0, oy - oy0):.3f} m. Saved {len(self.rows)} rows to {self.output}")


def main():
    rclpy.init()
    node = Square()
    run(node, on_exit=node.stop)


if __name__ == "__main__":
    main()
