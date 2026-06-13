import rclpy
from rclpy.node import Node
from std_msgs.msg import Bool
import yaml

class ParameterLoaderNode(Node):

    def __init__(self):
        super().__init__('parameter_loader_node')
        self.subscription = self.create_subscription(
            Bool,
            'lift',
            self.lift_callback,
            10
        )
        self.subscription

    def load_parameters_from_file(self, file_path):
        with open(file_path, 'r') as f:
            params = yaml.load(f, Loader=yaml.FullLoader)
            
            for param_name, param_value in params.items():
                param_type = self.get_param_type(param_value)
                self.declare_parameter(param_name, param_value)
                self.set_parameters([rclpy.parameter.Parameter(param_name, param_type, param_value)])

    def get_param_type(self, value):
        if isinstance(value, bool):
            return rclpy.parameter.Parameter.Type.BOOL
        elif isinstance(value, int):
            return rclpy.parameter.Parameter.Type.INTEGER
        elif isinstance(value, float):
            return rclpy.parameter.Parameter.Type.DOUBLE
        elif isinstance(value, str):
            return rclpy.parameter.Parameter.Type.STRING
        elif isinstance(value, list):
                return rclpy.parameter.Parameter.Type.BYTE_ARRAY
        else:
            raise ValueError(f"Unsupported parameter type for value {value}")

    def lift_callback(self, msg):
        if msg.data:  # If the data is True
            self.load_parameters_from_file("/home/rodu/ros2_ws/src/dobby/dobby_navigation2/params/nav2_params_platte.yaml")

def main(args=None):
    rclpy.init(args=args)

    node = ParameterLoaderNode()

    rclpy.spin(node)

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
