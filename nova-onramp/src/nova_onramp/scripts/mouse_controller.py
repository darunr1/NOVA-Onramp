#!/usr/bin/env python3
import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from Xlib import display, error


def find_canvas(window):
    try:
        if window.get_wm_name() == 'TurtleSim':
            return window
        for child in window.query_tree().children:
            found = find_canvas(child)
            if found is not None:
                return found
    except error.XError:
        pass
    return None


class MouseController(Node):
    def __init__(self):
        super().__init__('mouse_controller')
        self.pose = None
        self.canvas = None
        self.xdisplay = display.Display()
        self.publisher = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.create_subscription(Pose, '/turtle1/pose', self.update_pose, 10)
        self.create_timer(0.05, self.control)

    def update_pose(self, msg):
        self.pose = msg

    def control(self):
        cmd = Twist()
        try:
            if self.canvas is None:
                self.canvas = find_canvas(self.xdisplay.screen().root)
            if self.canvas is not None and self.pose is not None:
                p = self.canvas.query_pointer()
                g = self.canvas.get_geometry()
                if p.same_screen and 0 <= p.win_x < g.width and 0 <= p.win_y < g.height:
                    # Humble canvas: 499 pixels / 45 pixels per simulation unit.
                    x = max(0.15, min(10.94, p.win_x / (g.width - 1) * (499 / 45)))
                    y = max(0.15, min(10.94, (1 - p.win_y / (g.height - 1)) * (499 / 45)))
                    dx, dy = x - self.pose.x, y - self.pose.y
                    distance = math.hypot(dx, dy)
                    if distance > 0.12:
                        angle = math.atan2(dy, dx) - self.pose.theta
                        angle = math.atan2(math.sin(angle), math.cos(angle))
                        cmd.angular.z = max(-5.0, min(5.0, 6.0 * angle))
                        cmd.linear.x = min(2.2, 2.0 * distance) * max(0.0, math.cos(angle))
        except error.XError:
            self.canvas = None
        self.publisher.publish(cmd)


def main():
    rclpy.init()
    node = MouseController()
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
