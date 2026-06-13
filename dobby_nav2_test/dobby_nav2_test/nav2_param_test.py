import time
import subprocess

from std_msgs.msg import Bool
from rclpy.parameter import Parameter

import rclpy
import sys

from rclpy.action import ActionClient
from rclpy.node import Node
from rclpy.qos import QoSDurabilityPolicy, QoSHistoryPolicy, QoSReliabilityPolicy
from rclpy.qos import QoSProfile


class ParameterChanger(Node):

    def __init__(self):
        super().__init__('parameter_changer')
        self.subscription = self.create_subscription(
            Bool,  # 또는 사용하려는 메시지 타입
            'lift',  # 원하는 토픽 이름
            self.listener_callback,
            10)
        self.subscription  # prevent unused variable warning

    def listener_callback(self, msg):
        self.get_logger().info(f"I heard: {msg.data}")

        new_range = 4.0 if msg.data else 0.1  # 조건에 따른 새로운 robot_radius 값 설정
        try:
            subprocess.run(['ros2', 'param', 'set', '/ydlidar_ros2_driver_node', 'range_min', str(new_range)], check=True)
            self.get_logger().info(f"Successfully changed range_min to {new_range}")
        except subprocess.CalledProcessError as e:
            self.get_logger().error(f"Failed to set parameter: {e}")

def main(args=None):
    rclpy.init(args=args)
    parameter_changer = ParameterChanger()
    rclpy.spin(parameter_changer)
    parameter_changer.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
