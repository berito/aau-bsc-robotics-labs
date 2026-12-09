#!/usr/bin/env python3
"""Plots the result files the lab's nodes save, one figure for the files given.

    ros2 run motion_control plot_results kinematics results/kinematics.csv
    ros2 run motion_control plot_results square results/square_*.csv
    ros2 run motion_control plot_results distance results/distance_*.csv
    ros2 run motion_control plot_results goal results/goal_*.csv --goal 1.5 1.0

The figure is saved as a PNG named by -o (default: <kind>.png in the folder of the first file).
The square plot draws the true square with side --side (default 1.0 m).
"""

import argparse
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from motion_control.common import read_csv  # noqa: E402


def label_of(path):
    return os.path.splitext(os.path.basename(path))[0]


def plot_kinematics(files, ax):
    data = read_csv(files[0])
    ax.plot(data["x_true"], data["y_true"], "k", label="true path (/ground_truth)")
    ax.plot(data["x_odom"], data["y_odom"], label="Gazebo /odom", linewidth=3, alpha=0.5)
    ax.plot(data["x"], data["y"], "--", label="integrated from the wheel speeds")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_aspect("equal")
    ax.set_title("Pose from the wheel speeds, /odom and the true path")


def plot_square(files, ax, side):
    data = read_csv(files[0])
    x0, y0, th0 = data["x_true"][0], data["y_true"][0], data["theta_true"][0]
    corners = [(0.0, 0.0), (side, 0.0), (side, side), (0.0, side), (0.0, 0.0)]
    # The true square starts at the robot's start pose and points the way it points
    xs = [x0 + cx * math.cos(th0) - cy * math.sin(th0) for cx, cy in corners]
    ys = [y0 + cx * math.sin(th0) + cy * math.cos(th0) for cx, cy in corners]
    ax.plot(xs, ys, "k--", label="true square")
    for path in files:
        d = read_csv(path)
        ax.plot(d["x_true"], d["y_true"], label=label_of(path).replace("square_", ""))
        ax.plot(d["x_true"][-1], d["y_true"][-1], "o", color=ax.lines[-1].get_color())
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_aspect("equal")
    ax.set_title("True path of the square (dots mark where each run ended)")


def plot_distance(files, ax):
    setpoint = None
    for path in files:
        d = read_csv(path)
        ax.plot(d["t"], d["distance"], label=label_of(path).replace("distance_", ""))
        setpoint = d["setpoint"][0]
    ax.axhline(setpoint, color="k", linestyle="--", label="set point")
    ax.set_xlabel("time since the step (s)")
    ax.set_ylabel("distance to the wall (m)")
    ax.set_title("Holding a distance from the wall")


def plot_goal(files, ax, goal=None):
    if goal:
        ax.plot(goal[0], goal[1], "k*", markersize=14, label="goal")
    for path in files:
        d = read_csv(path)
        ax.plot(d["x_true"], d["y_true"], label=label_of(path).replace("goal_", ""))
        ax.plot(d["x_true"][-1], d["y_true"][-1], "o", color=ax.lines[-1].get_color())
        ax.annotate("", xy=(d["x_true"][-1] + 0.15 * math.cos(d["theta_true"][-1]),
                            d["y_true"][-1] + 0.15 * math.sin(d["theta_true"][-1])),
                    xytext=(d["x_true"][-1], d["y_true"][-1]), arrowprops=dict(arrowstyle="->"))
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_aspect("equal")
    ax.set_title("True path to the goal pose (arrow: final heading)")


PLOTS = {"kinematics": plot_kinematics, "square": plot_square, "distance": plot_distance, "goal": plot_goal}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("kind", choices=PLOTS)
    parser.add_argument("files", nargs="+")
    parser.add_argument("-o", "--output", help="PNG file to write")
    parser.add_argument("--side", type=float, default=1.0, help="side of the true square in m (square plot)")
    parser.add_argument("--goal", type=float, nargs=2, metavar=("X", "Y"), help="goal position to mark (goal plot)")
    args = parser.parse_args()

    fig, ax = plt.subplots(figsize=(7, 6))
    if args.kind == "square":
        plot_square(args.files, ax, args.side)
    elif args.kind == "goal":
        plot_goal(args.files, ax, args.goal)
    else:
        PLOTS[args.kind](args.files, ax)
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)
    output = args.output or os.path.join(os.path.dirname(os.path.abspath(args.files[0])), f"{args.kind}.png")
    fig.tight_layout()
    fig.savefig(output, dpi=130)
    print(f"Saved {output}")


if __name__ == "__main__":
    main()
