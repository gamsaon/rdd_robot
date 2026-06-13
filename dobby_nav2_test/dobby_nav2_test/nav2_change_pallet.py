import rclpy
import subprocess
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from rclpy.qos import QoSProfile, ReliabilityPolicy
from std_msgs.msg import Bool

class ChangePlatte(Node):

    def __init__(self):
        super().__init__('change_pallet')
        self.declare_parameter('default_range_min', 0.1)
        self.range_min = self.get_parameter('default_range_min').value

        # Create a publisher for the modified scan messages
        self.publisher_ = self.create_publisher(LaserScan, '/modified_scan', 10)

        custom_qos = QoSProfile(depth=10, reliability=ReliabilityPolicy.BEST_EFFORT)

        # Subscribe to the original scan topic
        self.subscription = self.create_subscription(
            LaserScan, '/scan', self.scan_callback, custom_qos)
        self.subscription

        self.range_subscription = self.create_subscription(
            Bool, '/lift', self.listener_callback, 10)
        self.range_subscription  # prevent unused variable warning

    def scan_callback(self, msg):
        # Modify the range_min value
        msg.range_min = self.range_min  # Set this to the desired value
        self.publisher_.publish(msg)

    def listener_callback(self, msg):
        self.get_logger().info(f"I heard: {msg.data}")

        if msg.data:
            self.range_min = 0.6 # or any other value you want for True
            new_robot_radius = 0.40
            new_xy_goal = 0.25
            new_yaw_goal = 0.4
        else:
            self.range_min = 0.1
            new_robot_radius = 0.2
            new_xy_goal = 0.05
            new_yaw_goal = 0.1

        #new_robot_radius = 0.40 if msg.data else 0.2  # 조건에 따른 새로운 robot_radius 값 설정
        try:
            subprocess.run(['ros2', 'param', 'set', '/local_costmap/local_costmap', 'robot_radius', str(new_robot_radius)], check=True)
            subprocess.run(['ros2', 'param', 'set', '/global_costmap/global_costmap', 'robot_radius', str(new_robot_radius)], check=True)
            subprocess.run(['ros2', 'param', 'set', '/controller_server', 'general_goal_checker.xy_goal_tolerance', str(new_xy_goal)], check=True)
            subprocess.run(['ros2', 'param', 'set', '/controller_server', 'general_goal_checker.yaw_goal_tolerance', str(new_yaw_goal)], check=True)
            self.get_logger().info(f"Successfully changed robot_radius to {new_robot_radius}")
            self.get_logger().info(f"Successfully changed xy_ goal_tolerance to {new_xy_goal}")
            self.get_logger().info(f"Successfully changed yaw_goal_tolerance to {new_yaw_goal}")
        except subprocess.CalledProcessError as e:
            self.get_logger().error(f"Failed to set parameter: {e}")


def main(args=None):
    rclpy.init(args=args)
    change_platte = ChangePlatte()
    rclpy.spin(change_platte)
    change_platte.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
