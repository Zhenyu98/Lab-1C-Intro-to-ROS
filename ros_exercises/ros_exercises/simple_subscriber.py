"""Simple subscriber node for Lab 1C."""

import math

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32


class SimpleSubscriber(Node):
    """Subscribe to a float and publish its natural log."""

    def __init__(self):
        """Initialize the subscriber and publisher."""
        super().__init__('simple_subscriber')
        self.publisher_ = self.create_publisher(
            Float32,
            'random_float_log',
            10,
        )
        self.subscription = self.create_subscription(
            Float32,
            'my_random_float',
            self.listener_callback,
            10,
        )

    def listener_callback(self, msg: Float32):
        """Handle incoming data and publish the log."""
        out = Float32()
        if msg.data > 0:
            out.data = float(math.log(msg.data))
        else:
            out.data = float('-inf')
        self.publisher_.publish(out)


def main(args=None):
    """Entry point for the subscriber node."""
    rclpy.init(args=args)
    node = SimpleSubscriber()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':  # pragma: no cover
    main()
