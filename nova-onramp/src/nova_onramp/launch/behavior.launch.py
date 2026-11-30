from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package='nova_onramp', executable='mode_publisher.py', output='screen'),
        Node(package='nova_onramp', executable='pursuit_controller.py', output='screen'),
    ])
