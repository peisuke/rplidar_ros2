#!/usr/bin/env python3

"""
Used for visualising rplidar A2M8 in action.

It launches both the rplidar A2M8 node and rviz for visualization.
"""

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
import os


def generate_launch_description():
    # Get package directory
    pkg_dir = get_package_share_directory('rplidar_ros2')
    
    # Path to rviz config
    rviz_config_path = os.path.join(pkg_dir, 'rviz', 'rplidar.rviz')
    
    return LaunchDescription([
        # Include the rplidar A2M8 launch file
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource([
                os.path.join(pkg_dir, 'launch', 'rplidar_a2m8.launch.py')
            ])
        ),
        
        # Launch RViz with rplidar config
        Node(
            package='rviz2',
            executable='rviz2',
            name='rviz2',
            arguments=['-d', rviz_config_path],
            output='screen'
        )
    ])