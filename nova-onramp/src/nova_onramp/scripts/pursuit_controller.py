#!/usr/bin/env python3
import math
import time
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, DurabilityPolicy
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from nova_onramp.msg import ChaseMode


class PursuitController(Node):
    def __init__(self):
        super().__init__('pursuit_controller')
        self.first = self.second = self.chase = None
        self.first_seen = self.second_seen = 0.0
        self.publisher = self.create_publisher(Twist, '/turtle2/cmd_vel', 10)
        self.create_subscription(Pose, '/turtle1/pose', self.update_first, 10)
        self.create_subscription(Pose, '/turtle2/pose', self.update_second, 10)
        qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.create_subscription(ChaseMode, '/chase_mode', self.update_mode, qos)
        self.create_timer(0.05, self.control)

    def update_first(self, msg):
        self.first = msg
        self.first_seen = time.monotonic()

    def update_second(self, msg):
        self.second = msg
        self.second_seen = time.monotonic()

    def update_mode(self, msg):
        self.chase = msg.chase
        self.get_logger().info('Pursuit mode: ' + ('CHASE' if self.chase else 'FLEE'))

    def control(self):
        cmd = Twist()
        if (self.first is None or self.second is None or self.chase is None
                or time.monotonic() - min(self.first_seen, self.second_seen) > 0.5):
            self.publisher.publish(cmd)
            return
        a, b = self.first, self.second
        dx, dy = a.x - b.x, a.y - b.y
        distance = math.hypot(dx, dy)
        if self.chase:
            if distance <= 0.75:
                self.publisher.publish(cmd)
                return
            desired = math.atan2(dy, dx)
            speed = min(3.0, 1.8 * (distance - 0.65))
        else:
            if distance >= 4.0:
                self.publisher.publish(cmd)
                return
            # Choose a short safe step that increases separation, considering walls.
            choices = []
            for i in range(36):
                heading = i * math.tau / 36
                x = b.x + 0.45 * math.cos(heading)
                y = b.y + 0.45 * math.sin(heading)
                if 0.05 <= x <= 11.04 and 0.05 <= y <= 11.04:
                    separation = math.hypot(x - a.x, y - a.y)
                    turn = abs(math.atan2(math.sin(heading - b.theta), math.cos(heading - b.theta)))
                    choices.append((separation - 0.02 * turn, separation, heading))
            if not choices:
                self.publisher.publish(cmd)
                return
            _, separation, desired = max(choices)
            if separation <= distance + 0.005:
                self.publisher.publish(cmd)
                return
            speed = min(3.0, 1.8 * (4.1 - distance))
        angle = desired - b.theta
        angle = math.atan2(math.sin(angle), math.cos(angle))
        cmd.angular.z = max(-5.0, min(5.0, 6.0 * angle))
        cmd.linear.x = speed * max(0.0, math.cos(angle)) if abs(angle) < 0.6 else 0.0
        self.publisher.publish(cmd)


def main():
    rclpy.init()
    node = PursuitController()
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
