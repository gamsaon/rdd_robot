#!/usr/bin/env python3

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package="doro_mobile",
            executable="teleop_keyboard",
            name="teleop_keyboard",
            output="screen",
            emulate_tty=True,
        )
    ])
