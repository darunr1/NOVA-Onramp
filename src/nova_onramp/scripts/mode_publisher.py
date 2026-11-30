#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, DurabilityPolicy
from nova_onramp.msg import ChaseMode


class ModePublisher(Node):
    def __init__(self):
        super().__init__('mode_publisher')
        qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.publisher = self.create_publisher(ChaseMode, '/chase_mode', qos)
        self.chase = True
        self.publish_mode()
        self.create_timer(10.0, self.switch_mode)

    def publish_mode(self):
        msg = ChaseMode()
        msg.chase = self.chase
        self.publisher.publish(msg)
        self.get_logger().info('CHASE' if self.chase else 'FLEE')

    def switch_mode(self):
        self.chase = not self.chase
        self.publish_mode()


def main():
    rclpy.init()
    node = ModePublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
