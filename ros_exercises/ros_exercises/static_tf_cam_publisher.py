"""Publish static TF frames for cameras."""

import numpy as np
import rclpy
from rclpy.node import Node
from tf2_ros.static_transform_broadcaster import StaticTransformBroadcaster
from geometry_msgs.msg import TransformStamped
from tf_transformations import translation_matrix, quaternion_from_matrix


class StaticTFCamPublisher(Node):
    """Broadcast static transforms for left and right cameras."""

    def __init__(self):
        """Create static broadcasters and send transforms."""
        super().__init__('static_tf_cam_publisher')
        self.broadcaster = StaticTransformBroadcaster(self)
        self.publish_transforms()

    def publish_transforms(self) -> None:
        """Publish the two static transforms."""
        base_to_left = translation_matrix([0.0, 0.05, 0.0])
        left_to_right = translation_matrix([0.0, -0.05 * 2, 0.0])

        self.broadcaster.sendTransform([
            self.to_transform(base_to_left, 'base_link', 'left_cam'),
            self.to_transform(left_to_right, 'left_cam', 'right_cam'),
        ])

    def to_transform(
        self, mat: np.ndarray, parent: str, child: str
    ) -> TransformStamped:
        """Convert a matrix to a TransformStamped."""
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = parent
        t.child_frame_id = child
        trans = mat[0:3, 3]
        quat = quaternion_from_matrix(mat)
        t.transform.translation.x = float(trans[0])
        t.transform.translation.y = float(trans[1])
        t.transform.translation.z = float(trans[2])
        t.transform.rotation.x = float(quat[0])
        t.transform.rotation.y = float(quat[1])
        t.transform.rotation.z = float(quat[2])
        t.transform.rotation.w = float(quat[3])
        return t


def main(args=None):
    """Entry point for the static TF publisher."""
    rclpy.init(args=args)
    node = StaticTFCamPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':  # pragma: no cover
    main()
