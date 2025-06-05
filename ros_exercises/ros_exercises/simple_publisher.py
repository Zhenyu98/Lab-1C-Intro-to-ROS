"""Simple publisher node for Lab 1C."""

import random

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32


class SimplePublisher(Node):
    """Publish random float messages."""

    def __init__(self):
        """Initialize the publisher."""
        super().__init__('simple_publisher')
        self.publisher_ = self.create_publisher(Float32, 'my_random_float', 10)
        timer_period = 1.0 / 20.0
        self.timer = self.create_timer(timer_period, self.timer_callback)

    def timer_callback(self):
        """Publish a random number at each timer tick."""
        msg = Float32()
        msg.data = float(random.uniform(0.0, 10.0))
        self.publisher_.publish(msg)


def main(args=None):
    """Entry point for the node."""
    rclpy.init(args=args)
    node = SimplePublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':  # pragma: no cover
    main()
