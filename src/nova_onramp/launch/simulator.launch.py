from launch import LaunchDescription
from launch.actions import ExecuteProcess
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(package='turtlesim', executable='turtlesim_node', output='screen'),
        ExecuteProcess(cmd=['ros2', 'service', 'call', '/spawn', 'turtlesim/srv/Spawn',
                            '{x: 2.0, y: 2.0, theta: 0.0, name: turtle2}'], output='screen'),
        Node(package='nova_onramp', executable='mouse_controller.py', output='screen'),
    ])
