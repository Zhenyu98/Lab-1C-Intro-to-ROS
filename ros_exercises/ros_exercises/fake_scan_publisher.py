"""Publish fake LaserScan data for Lab 1C."""

import math
import random
from typing import Optional

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
from sensor_msgs.msg import LaserScan


class FakeScanPublisher(Node):
    """Publish fake laser scans and the array length."""

    def __init__(self):
        """Initialize parameters and publishers."""
        super().__init__('fake_scan_publisher')
        self.declare_parameter('topic', 'fake_scan')
        self.declare_parameter('publish_rate', 20.0)
        self.declare_parameter('angle_min', -2.0 / 3.0 * math.pi)
        self.declare_parameter('angle_max', 2.0 / 3.0 * math.pi)
        self.declare_parameter('range_min', 1.0)
        self.declare_parameter('range_max', 10.0)
        self.declare_parameter('angle_increment', math.pi / 300.0)

        topic_param = self.get_parameter('topic')
        rate_param = self.get_parameter('publish_rate')
        angle_min_param = self.get_parameter('angle_min')
        angle_max_param = self.get_parameter('angle_max')
        range_min_param = self.get_parameter('range_min')
        range_max_param = self.get_parameter('range_max')
        angle_inc_param = self.get_parameter('angle_increment')

        topic = topic_param.get_parameter_value().string_value
        rate = rate_param.get_parameter_value().double_value
        self.angle_min = angle_min_param.get_parameter_value().double_value
        self.angle_max = angle_max_param.get_parameter_value().double_value
        self.range_min = range_min_param.get_parameter_value().double_value
        self.range_max = range_max_param.get_parameter_value().double_value
        self.angle_increment = (
            angle_inc_param.get_parameter_value().double_value
        )

        self.publisher_ = self.create_publisher(LaserScan, topic, 10)
        self.length_pub = self.create_publisher(Float32, 'range_test', 10)
        timer_period = 1.0 / rate
        self.timer = self.create_timer(timer_period, self.timer_callback)

    def timer_callback(self):
        """Publish a fake LaserScan message."""
        scan = LaserScan()
        scan.header.stamp = self.get_clock().now().to_msg()
        scan.header.frame_id = 'base_link'
        scan.angle_min = float(self.angle_min)
        scan.angle_max = float(self.angle_max)
        scan.angle_increment = float(self.angle_increment)
        delta = self.angle_max - self.angle_min
        num_readings = int(round(delta / self.angle_increment)) + 1
        scan.time_increment = 0.0
        scan.scan_time = float(self.timer.timer_period_ns) / 1e9
        scan.range_min = float(self.range_min)
        scan.range_max = float(self.range_max)
        scan.ranges = [
            random.uniform(self.range_min, self.range_max)
            for _ in range(num_readings)
        ]
        self.publisher_.publish(scan)

        length_msg = Float32()
        length_msg.data = float(len(scan.ranges))
        self.length_pub.publish(length_msg)


def main(args: Optional[list] = None):
    """Entry point for the fake scan publisher."""
    rclpy.init(args=args)
    node = FakeScanPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':  # pragma: no cover
    main()
