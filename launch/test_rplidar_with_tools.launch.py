#!/usr/bin/env python3

"""
Comprehensive test launch file for RPLidar with debugging tools.

This launches:
1. RPLidar node
2. Test client (optional)
3. rqt_graph for topology visualization (optional)
4. rqt_plot for real-time data plotting (optional)
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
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
            'use_client',
            default_value='true',
            description='Whether to launch the test client node'
        ),
        DeclareLaunchArgument(
            'use_rqt_graph',
            default_value='false',
            description='Whether to launch rqt_graph for topology visualization'
        ),
        DeclareLaunchArgument(
            'use_rqt_plot',
            default_value='false',
            description='Whether to launch rqt_plot for data visualization'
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
                'frame_id': 'laser',
                'inverted': False,
                'angle_compensate': True,
                'scan_frequency': 10.0
            }]
        ),
        
        # Launch the test client (conditional)
        Node(
            package='rplidar_ros2',
            executable='rplidar_client',
            name='rplidar_client',
            output='screen',
            condition=IfCondition(LaunchConfiguration('use_client'))
        ),
        
        # Launch rqt_graph (conditional)
        ExecuteProcess(
            cmd=['rqt_graph'],
            output='screen',
            condition=IfCondition(LaunchConfiguration('use_rqt_graph'))
        ),
        
        # Launch rqt_plot for range data (conditional)
        ExecuteProcess(
            cmd=['rqt_plot', '/scan/ranges[0]', '/scan/ranges[90]', '/scan/ranges[180]', '/scan/ranges[270]'],
            output='screen',
            condition=IfCondition(LaunchConfiguration('use_rqt_plot'))
        )
    ])