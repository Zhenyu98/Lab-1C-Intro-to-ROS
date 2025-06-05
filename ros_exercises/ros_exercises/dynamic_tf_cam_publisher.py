"""Publish dynamic TF frames for cameras."""

from typing import Optional

import numpy as np
import rclpy
from rclpy.node import Node
from tf2_ros import TransformBroadcaster, Buffer, TransformListener
from geometry_msgs.msg import TransformStamped
from tf_transformations import (
    translation_matrix,
    quaternion_matrix,
    quaternion_from_matrix,
)


class DynamicTFCamPublisher(Node):
    """Broadcast camera frames from odom using dynamic TF."""

    def __init__(self):
        """Create publishers and TF buffer."""
        super().__init__('dynamic_tf_cam_publisher')
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.br = TransformBroadcaster(self)

        self.left_tf = translation_matrix([0.0, 0.05, 0.0])
        self.right_tf = translation_matrix([0.0, -0.05, 0.0])

        self.timer = self.create_timer(0.05, self.timer_callback)

    def lookup_transform_matrix(
        self, target: str, source: str
    ) -> Optional[np.ndarray]:
        """Lookup a transform and convert it to a matrix."""
        try:
            t = self.tf_buffer.lookup_transform(
                target,
                source,
                rclpy.time.Time(),
            )
        except Exception:
            return None
        trans = [
            t.transform.translation.x,
            t.transform.translation.y,
            t.transform.translation.z,
        ]
        rot = [
            t.transform.rotation.x,
            t.transform.rotation.y,
            t.transform.rotation.z,
            t.transform.rotation.w,
        ]
        mat = quaternion_matrix(rot)
        mat[0:3, 3] = trans
        return mat

    def timer_callback(self):
        """Compute transforms each timer tick."""
        mat = self.lookup_transform_matrix('odom', 'base_link')
        if mat is None:
            return
        left_mat = mat @ self.left_tf
        right_mat = left_mat @ self.right_tf

        self.send_transform(left_mat, 'odom', 'left_cam')
        self.send_transform(right_mat, 'left_cam', 'right_cam')

    def send_transform(self, mat: np.ndarray, parent: str, child: str) -> None:
        """Send a transform using the broadcaster."""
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
        self.br.sendTransform(t)


def main(args: Optional[list] = None):
    """Entry point for dynamic TF publisher."""
    rclpy.init(args=args)
    node = DynamicTFCamPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':  # pragma: no cover
    main()
