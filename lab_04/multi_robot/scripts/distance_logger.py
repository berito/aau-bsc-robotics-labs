#!/usr/bin/env python3
"""
Writes the distance between every pair of robots to a CSV file, twice a second, for
plot_distances.py. The first column is the simulation time in seconds, then one column per pair.

Parameters: robots (names), output (path of the CSV file).
"""

import csv
import itertools
import math

import rclpy
from geometry_msgs.msg import PoseStamped
from rclpy.node import Node


class DistanceLogger(Node):
    def __init__(self):
        super().__init__("distance_logger")
        self.names = list(self.declare_parameter("robots", ["robot1"]).value)
        path = self.declare_parameter("output", "distances.csv").value

        self.pairs = list(itertools.combinations(self.names, 2))
        self.positions = {}
        for name in self.names:
            self.create_subscription(PoseStamped, f"/{name}/pose",
                                     lambda msg, n=name: self.on_pose(n, msg), 10)

        self.file = open(path, "w", newline="")
        self.writer = csv.writer(self.file)
        self.writer.writerow(["time"] + [f"{a}-{b}" for a, b in self.pairs])
        self.file.flush()
        self.create_timer(0.5, self.log)
        self.get_logger().info(f"Writing distances to {path}")

    def on_pose(self, name, msg):
        self.positions[name] = (msg.pose.position.x, msg.pose.position.y)

    def log(self):
        if len(self.positions) < len(self.names):
            return
        now = self.get_clock().now().nanoseconds / 1e9
        row = [f"{now:.2f}"]
        for a, b in self.pairs:
            row.append(f"{math.dist(self.positions[a], self.positions[b]):.3f}")
        self.writer.writerow(row)
        self.file.flush()


def main():
    rclpy.init()
    node = DistanceLogger()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.file.close()
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()


if __name__ == "__main__":
    main()
