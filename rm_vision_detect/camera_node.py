import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
import cv2
import numpy as np
import os

class CameraNode(Node):
    def __init__(self):
        super().__init__('camera_node')
        self.publisher = self.create_publisher(Image, '/camera/image_raw', 10)

        self.declare_parameter('video_path', '')
        video_path = self.get_parameter('video_path').get_parameter_value().string_value

        if not os.path.exists(video_path):
            self.get_logger().error(f'Video file not found: {video_path}')
            raise FileNotFoundError(f'Video file not found: {video_path}')

        self.cap = cv2.VideoCapture(video_path)
        self.timer = self.create_timer(0.04, self.publish_frame)
        self.get_logger().info(f'Camera node started, playing: {video_path}')

    def publish_frame(self):
        ret, frame = self.cap.read()
        if not ret:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ret, frame = self.cap.read()
            if not ret:
                self.get_logger().error('Cannot read video')
                return

        # 手动构建 Image 消息，不用 cv_bridge
        msg = Image()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'camera_frame'
        msg.height = frame.shape[0]
        msg.width = frame.shape[1]
        msg.encoding = 'bgr8'
        msg.is_bigendian = 0
        msg.step = frame.shape[1] * 3
        msg.data = frame.tobytes()
        self.publisher.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = CameraNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()