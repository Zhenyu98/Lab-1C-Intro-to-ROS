"""Publish base_link_2 frame derived from left_cam and static TF."""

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


class BaseLinkTFPublisher(Node):
    """Publish base_link_2 frame by composing TFs."""

    def __init__(self):
        """Initialize TF listener and broadcaster."""
        super().__init__('base_link_tf_pub')
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.br = TransformBroadcaster(self)
        self.left_to_base = translation_matrix([0.0, -0.05, 0.0])
        self.timer = self.create_timer(0.05, self.timer_callback)

    def timer_callback(self):
        """Recompute and send base_link_2 transform."""
        try:
            t = self.tf_buffer.lookup_transform(
                'odom',
                'left_cam',
                rclpy.time.Time(),
            )
        except Exception:
            return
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
        base_mat = mat @ self.left_to_base
        self.send_transform(base_mat, 'odom', 'base_link_2')

    def send_transform(self, mat: np.ndarray, parent: str, child: str) -> None:
        """Send a transform using the broadcaster."""
        msg = TransformStamped()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = parent
        msg.child_frame_id = child
        trans = mat[0:3, 3]
        quat = quaternion_from_matrix(mat)
        msg.transform.translation.x = float(trans[0])
        msg.transform.translation.y = float(trans[1])
        msg.transform.translation.z = float(trans[2])
        msg.transform.rotation.x = float(quat[0])
        msg.transform.rotation.y = float(quat[1])
        msg.transform.rotation.z = float(quat[2])
        msg.transform.rotation.w = float(quat[3])
        self.br.sendTransform(msg)


def main(args=None):
    """Entry point for the base_link_2 TF publisher."""
    rclpy.init(args=args)
    node = BaseLinkTFPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':  # pragma: no cover
    main()
