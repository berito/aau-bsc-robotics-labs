"""Reading config/robots.yaml for the launch files of multi_robot."""

import os

import yaml
from ament_index_python.packages import get_package_share_directory


def default_robots_file():
    return os.path.join(get_package_share_directory("multi_robot"), "config", "robots.yaml")


def load_robots(path):
    """The robots in the file as dicts with name, x, y, yaw, index and an optional goal."""
    with open(path) as f:
        entries = yaml.safe_load(f)["robots"]
    robots = []
    for index, entry in enumerate(entries):
        robots.append({
            "name": entry["name"],
            "x": float(entry.get("x", 0.0)),
            "y": float(entry.get("y", 0.0)),
            "yaw": float(entry.get("yaw", 0.0)),
            "goal": [float(v) for v in entry["goal"]] if "goal" in entry else None,
            "index": index,
        })
    return robots
