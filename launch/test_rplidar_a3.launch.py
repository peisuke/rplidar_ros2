#!/usr/bin/env python3

"""
Test launch file for RPLidar A3.

This launches both the rplidar A3 node and a client node that subscribes to 
laser scan data and prints detailed information for testing purposes.
"""

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        # Launch the rplidar A3 node
        Node(
            package='rplidar_ros2',
            executable='rplidar_node',
            name='rplidar_node',
            output='screen',
            parameters=[{
                'serial_port': '/dev/ttyUSB0',
                'serial_baudrate': 256000,
                'frame_id': 'laser',
                'inverted': False,
                'angle_compensate': True,
                'scan_frequency': 10.0
            }]
        ),
        
        # Launch the test client
        Node(
            package='rplidar_ros2',
            executable='rplidar_client',
            name='rplidar_client',
            output='screen'
        )
    ])