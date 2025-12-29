#!/usr/bin/env python3

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # Launch arguments
    real_ns_arg = DeclareLaunchArgument(
        'real_ns',
        default_value='real_robot',
        description='Real robot namespace'
    )
    
    serial_port_arg = DeclareLaunchArgument(
        'serial_port',
        default_value='/dev/ttyUSB0',
        description='Serial port for RPLIDAR C1'
    )
    
    serial_baudrate_arg = DeclareLaunchArgument(
        'serial_baudrate',
        default_value='460800',
        description='Baudrate for RPLIDAR C1'
    )
    
    frame_id_arg = DeclareLaunchArgument(
        'frame_id',
        default_value='laser',
        description='Frame ID for laser scan'
    )
    
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='false',
        description='Use simulation time'
    )
    
    # Launch configurations
    real_ns = LaunchConfiguration('real_ns')
    serial_port = LaunchConfiguration('serial_port')
    serial_baudrate = LaunchConfiguration('serial_baudrate')
    frame_id = LaunchConfiguration('frame_id')
    use_sim_time = LaunchConfiguration('use_sim_time')
    
    return LaunchDescription([
        real_ns_arg,
        serial_port_arg,
        serial_baudrate_arg,
        frame_id_arg,
        use_sim_time_arg,
        
        # RPLIDAR C1 Node
        Node(
            package='rplidar_ros2',
            executable='rplidar_node',
            name='rplidar_node',
            namespace=real_ns,
            output='screen',
            parameters=[{
                'serial_port': serial_port,
                'serial_baudrate': serial_baudrate,
                'frame_id': frame_id,
                'inverted': False,
                'angle_compensate': True,
                'scan_frequency': 10.0,
                'use_sim_time': use_sim_time
            }]
        ),
        
        # Static TF: base_link -> laser
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='base_to_laser_tf',
            namespace=real_ns,
            output='screen',
            arguments=['0', '0', '0.1', '0', '0', '0', 'base_link', 'laser'],
            parameters=[{'use_sim_time': use_sim_time}]
        ),
    ])