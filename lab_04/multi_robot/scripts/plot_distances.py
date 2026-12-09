#!/usr/bin/env python3
"""
Plots the distances between the robots over time from the CSV file of distance_logger.py.

Usage:
    ros2 run multi_robot plot_distances.py distances.csv
    ros2 run multi_robot plot_distances.py distances.csv --save distances.png
"""

import argparse
import csv

import matplotlib

def read_distances(path):
    with open(path) as f:
        rows = list(csv.reader(f))
    header, data = rows[0], rows[1:]
    times = [float(r[0]) for r in data]
    series = {label: [float(r[i]) for r in data] for i, label in enumerate(header[1:], start=1)}
    return times, series


def main():
    parser = argparse.ArgumentParser(description="Plot the distances between robots over time")
    parser.add_argument("csv_file", help="file written by distance_logger.py")
    parser.add_argument("--save", metavar="PNG", help="write the plot to this file instead of showing it")
    args = parser.parse_args()

    if args.save:
        matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    times, series = read_distances(args.csv_file)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for label, values in series.items():
        ax.plot(times, values, label=label)
    ax.set_xlabel("time (s)")
    ax.set_ylabel("distance between robots (m)")
    ax.grid(True)
    ax.legend()
    fig.tight_layout()

    if args.save:
        fig.savefig(args.save, dpi=150)
    else:
        plt.show()


if __name__ == "__main__":
    main()
