#!/usr/bin/env python3
"""
Builds the communication graph of the robots from their poses and draws it in RViz.

Two robots are connected when the distance between them is at most `radius`: the disc
communication model. The edges are drawn as lines between the robots, and the groups of
connected robots are written to the log whenever they change. The radius is read on every update, so it can be changed while the node runs:

    ros2 param set /comm_graph radius 3.0

Parameters: robots (names), radius (m).
Publishes: /graph_markers (markers for RViz), /graph/connected (true when all robots form one
group).
"""

import rclpy
from geometry_msgs.msg import Point, PoseStamped
from rclpy.node import Node
from std_msgs.msg import Bool
from visualization_msgs.msg import Marker, MarkerArray

from multi_robot.common import edges, groups


class CommGraph(Node):
    def __init__(self):
        super().__init__("comm_graph")
        self.names = list(self.declare_parameter("robots", ["robot1"]).value)
        self.declare_parameter("radius", 3.0)

        self.positions = {}
        for name in self.names:
            self.create_subscription(PoseStamped, f"/{name}/pose",
                                     lambda msg, n=name: self.on_pose(n, msg), 10)
        self.markers = self.create_publisher(MarkerArray, "/graph_markers", 10)
        self.connected = self.create_publisher(Bool, "/graph/connected", 10)
        self.last_groups = None
        self.create_timer(0.1, self.update)

    def on_pose(self, name, msg):
        self.positions[name] = (msg.pose.position.x, msg.pose.position.y)

    def marker(self, kind, ns, marker_id, color, scale):
        m = Marker()
        m.header.frame_id = "world"
        m.header.stamp = self.get_clock().now().to_msg()
        m.ns = ns
        m.id = marker_id
        m.type = kind
        m.action = Marker.ADD
        m.pose.orientation.w = 1.0
        m.scale.x = m.scale.y = m.scale.z = scale
        m.color.r, m.color.g, m.color.b, m.color.a = color
        return m

    def update(self):
        radius = self.get_parameter("radius").value
        if len(self.positions) < len(self.names):
            return
        positions = {n: self.positions[n] for n in self.names}
        links = edges(positions, radius)
        found = groups(list(positions), links)

        if found != self.last_groups:
            self.last_groups = found
            text = " ".join("[" + ", ".join(g) + "]" for g in found)
            self.get_logger().info(
                f"radius {radius:.2f} m: {len(found)} group(s) {text}"
                + (" (connected)" if len(found) == 1 else ""))

        msg = Bool()
        msg.data = len(found) == 1
        self.connected.publish(msg)

        out = MarkerArray()

        edge_marker = self.marker(Marker.LINE_LIST, "edges", 0, (1.0, 1.0, 1.0, 1.0), 0.05)
        for a, b in links:
            for n in (a, b):
                edge_marker.points.append(Point(x=positions[n][0], y=positions[n][1], z=0.02))
        out.markers.append(edge_marker)
        self.markers.publish(out)


def main():
    rclpy.init()
    rclpy.spin(CommGraph())
    rclpy.shutdown()


if __name__ == "__main__":
    main()
