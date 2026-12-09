from glob import glob

from setuptools import setup

package_name = 'motion_control'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        ('share/' + package_name + '/worlds', glob('worlds/*.sdf')),
        ('share/' + package_name + '/rviz', glob('rviz/*.rviz')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    description='Kinematics and feedback control of a differential-drive robot in Gazebo.',
    license='MIT',
    entry_points={
        'console_scripts': [
            'kinematics = motion_control.kinematics_node:main',
            'square = motion_control.square:main',
            'distance_hold = motion_control.distance_hold:main',
            'go_to_goal = motion_control.go_to_goal:main',
            'path_trace = motion_control.path_trace:main',
            'plot_results = motion_control.plot_results:main',
        ],
    },
)
