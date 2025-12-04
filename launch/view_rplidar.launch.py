#!/usr/bin/env python3

"""
Used for visualising rplidar in action with configurable parameters.

It launches both the rplidar node and rviz for visualization.
"""

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import os


def generate_launch_description():
    # Get package directory
    pkg_dir = get_package_share_directory('rplidar_ros2')
    
    # Path to rviz config
    rviz_config_path = os.path.join(pkg_dir, 'rviz', 'rplidar.rviz')
    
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
            'use_rviz',
            default_value='true',
            description='Whether to launch RViz'
        ),
        
        # Include the rplidar launch file with arguments
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource([
                os.path.join(pkg_dir, 'launch', 'rplidar.launch.py')
            ]),
            launch_arguments={
                'serial_port': LaunchConfiguration('serial_port'),
                'serial_baudrate': LaunchConfiguration('serial_baudrate'),
                'frame_id': LaunchConfiguration('frame_id')
            }.items()
        ),
        
        # Launch RViz with rplidar config (conditional)
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config_path],
            output='screen',
            condition=IfCondition(LaunchConfiguration('use_rviz'))
        )
    ])