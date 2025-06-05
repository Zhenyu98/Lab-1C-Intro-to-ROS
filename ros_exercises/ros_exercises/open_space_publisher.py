"""Compute open space from fake scan and publish result."""

from typing import Optional

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan
from custom_msgs.msg import OpenSpace


class OpenSpacePublisher(Node):
    """Publish the max range and angle from a LaserScan."""

    def __init__(self):
        """Initialize the publisher and subscriber."""
        super().__init__('open_space_publisher')
        self.declare_parameter('subscriber_topic', 'fake_scan')
        self.declare_parameter('publisher_topic', 'open_space')

        sub_param = self.get_parameter('subscriber_topic')
        pub_param = self.get_parameter('publisher_topic')
        sub_topic = sub_param.get_parameter_value().string_value
        pub_topic = pub_param.get_parameter_value().string_value

        self.publisher_ = self.create_publisher(OpenSpace, pub_topic, 10)
        self.subscription = self.create_subscription(
            LaserScan,
            sub_topic,
            self.listener_callback,
            10,
        )

    def listener_callback(self, msg: LaserScan):
        """Process incoming scan and publish the open space."""
        if not msg.ranges:
            return
        max_distance = max(msg.ranges)
        max_index = msg.ranges.index(max_distance)
        angle = msg.angle_min + msg.angle_increment * max_index
        out = OpenSpace()
        out.angle = float(angle)
        out.distance = float(max_distance)
        self.publisher_.publish(out)


def main(args: Optional[list] = None):
    """Entry point for the open space publisher."""
    rclpy.init(args=args)
    node = OpenSpacePublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':  # pragma: no cover
    main()
