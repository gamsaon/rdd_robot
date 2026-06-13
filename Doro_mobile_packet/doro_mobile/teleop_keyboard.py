#!/usr/bin/env python3

import select
import sys
import termios
import tty

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node


HELP = """
---------------------------
Moving around:
        w
   a    s    d
        x

w/x : increase/decrease forward speed
a/d : increase/decrease turning speed
s or space : stop
CTRL-C : quit
"""


class TeleopKeyboard(Node):
    def __init__(self):
        super().__init__("teleop_keyboard")

        self.declare_parameter("max_linear_vel", 0.18)
        self.declare_parameter("max_angular_vel", 1.2)
        self.declare_parameter("linear_step", 0.01)
        self.declare_parameter("angular_step", 0.05)
        self.declare_parameter("publish_rate", 10.0)

        self.max_linear_vel = self.get_parameter("max_linear_vel").value
        self.max_angular_vel = self.get_parameter("max_angular_vel").value
        self.linear_step = self.get_parameter("linear_step").value
        self.angular_step = self.get_parameter("angular_step").value

        rate = self.get_parameter("publish_rate").value
        self.publisher = self.create_publisher(Twist, "cmd_vel", 10)
        self.timer = self.create_timer(1.0 / rate, self.publish_twist)

        self.target_linear_vel = 0.0
        self.target_angular_vel = 0.0
        self.control_linear_vel = 0.0
        self.control_angular_vel = 0.0

    def handle_key(self, key):
        if key == "w":
            self.target_linear_vel = self.constrain(
                self.target_linear_vel + self.linear_step,
                -self.max_linear_vel,
                self.max_linear_vel,
            )
        elif key == "x":
            self.target_linear_vel = self.constrain(
                self.target_linear_vel - self.linear_step,
                -self.max_linear_vel,
                self.max_linear_vel,
            )
        elif key == "a":
            self.target_angular_vel = self.constrain(
                self.target_angular_vel + self.angular_step,
                -self.max_angular_vel,
                self.max_angular_vel,
            )
        elif key == "d":
            self.target_angular_vel = self.constrain(
                self.target_angular_vel - self.angular_step,
                -self.max_angular_vel,
                self.max_angular_vel,
            )
        elif key in ("s", " "):
            self.stop()
        else:
            return

        self.get_logger().info(
            "linear: %.2f m/s, angular: %.2f rad/s"
            % (self.target_linear_vel, self.target_angular_vel)
        )

    def publish_twist(self):
        twist = Twist()

        self.control_linear_vel = self.make_simple_profile(
            self.control_linear_vel,
            self.target_linear_vel,
            self.linear_step / 2.0,
        )
        self.control_angular_vel = self.make_simple_profile(
            self.control_angular_vel,
            self.target_angular_vel,
            self.angular_step / 2.0,
        )

        twist.linear.x = self.control_linear_vel
        twist.angular.z = self.control_angular_vel
        self.publisher.publish(twist)

    def stop(self):
        self.target_linear_vel = 0.0
        self.target_angular_vel = 0.0
        self.control_linear_vel = 0.0
        self.control_angular_vel = 0.0
        self.publish_twist()

    @staticmethod
    def constrain(value, low, high):
        return min(max(value, low), high)

    @staticmethod
    def make_simple_profile(output, target, step):
        if target > output:
            return min(target, output + step)
        if target < output:
            return max(target, output - step)
        return target


def get_key(settings):
    tty.setraw(sys.stdin.fileno())
    ready, _, _ = select.select([sys.stdin], [], [], 0.1)
    key = sys.stdin.read(1) if ready else ""
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
    return key


def main(args=None):
    settings = termios.tcgetattr(sys.stdin)
    rclpy.init(args=args)
    node = TeleopKeyboard()

    try:
        print(HELP)
        while rclpy.ok():
            key = get_key(settings)
            if key == "\x03":
                break
            node.handle_key(key)
            rclpy.spin_once(node, timeout_sec=0.0)
    finally:
        node.stop()
        node.destroy_node()
        rclpy.shutdown()
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)


if __name__ == "__main__":
    main()
