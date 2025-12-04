#!/usr/bin/env python3

"""
Generic test launch file for RPLidar with configurable parameters.

This launches both the rplidar node and a client node that subscribes to 
laser scan data and prints detailed information for testing purposes.
Allows customization of all lidar parameters via launch arguments.
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        # Launch arguments
        DeclareLaunchArgument(
            'serial_port',
            default_value='/dev/ttyUSB0',
            description='Serial port for the RPLidar'
        ),
        DeclareLaunchArgument(
            'serial_baudrate',
            default_value='115200',
            description='Serial baudrate for the RPLidar'
        ),
        DeclareLaunchArgument(
            'frame_id',
            default_value='laser',
            description='Frame ID for laser scan messages'
        ),
        DeclareLaunchArgument(
            'inverted',
            default_value='false',
            description='Whether to invert the laser scan direction'
        ),
        DeclareLaunchArgument(
            'angle_compensate',
            default_value='true',
            description='Whether to enable angle compensation'
        ),
        DeclareLaunchArgument(
            'scan_frequency',
            default_value='10.0',
            description='Scan frequency in Hz'
        ),
        DeclareLaunchArgument(
            'use_client',
            default_value='true',
            description='Whether to launch the test client node'
        ),
        
        # Launch the rplidar node
        Node(
            package='rplidar_ros2',
            executable='rplidar_node',
            name='rplidar_node',
            output='screen',
            parameters=[{
                'serial_port': LaunchConfiguration('serial_port'),
                'serial_baudrate': LaunchConfiguration('serial_baudrate'),
                'frame_id': LaunchConfiguration('frame_id'),
                'inverted': LaunchConfiguration('inverted'),
                'angle_compensate': LaunchConfiguration('angle_compensate'),
                'scan_frequency': LaunchConfiguration('scan_frequency')
            }]
        ),
        
        # Launch the test client (conditional)
        Node(
            package='rplidar_ros2',
            executable='rplidar_client',
            name='rplidar_client',
            output='screen',
            condition=IfCondition(LaunchConfiguration('use_client'))
        )
    ])