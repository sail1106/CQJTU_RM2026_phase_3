import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
import cv2
import numpy as np
from ultralytics import YOLO

class DetectNode(Node):
    def __init__(self):
        super().__init__('detect_node')

        self.declare_parameter('model_path', '')
        self.declare_parameter('conf_thres', 0.5)
        self.declare_parameter('device', 'cpu')

        model_path = self.get_parameter('model_path').get_parameter_value().string_value
        self.conf_thres = self.get_parameter('conf_thres').get_parameter_value().double_value
        self.device = self.get_parameter('device').get_parameter_value().string_value

        self.model = YOLO(model_path)
        self.model.to(self.device)

        self.subscription = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback, 10)
        self.image_pub = self.create_publisher(Image, '/detection_image', 10)
        self.get_logger().info('Detect node initialized')

    def image_callback(self, msg):
        # 手动将 Image 消息转回 numpy 数组
        if msg.encoding != 'bgr8':
            self.get_logger().error(f'Unsupported encoding: {msg.encoding}')
            return
        frame = np.frombuffer(msg.data, dtype=np.uint8).reshape(msg.height, msg.width, 3)

        # 推理
        results = self.model(frame, conf=self.conf_thres, device=self.device, verbose=False)
        detections = results[0].boxes

        drawn_frame = frame.copy()
        if detections is not None:
            boxes = detections.xyxy.cpu().numpy()
            confs = detections.conf.cpu().numpy()
            clss = detections.cls.cpu().numpy()

            for i, box in enumerate(boxes):
                x1, y1, x2, y2 = map(int, box)
                conf = confs[i]
                cls_id = int(clss[i])
                label = self.model.names[cls_id] if hasattr(self.model, 'names') else str(cls_id)

                cv2.rectangle(drawn_frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(drawn_frame, f'{label} {conf:.2f}', (x1, y1 - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        # 手动构建输出图像消息
        out_msg = Image()
        out_msg.header = msg.header
        out_msg.height = drawn_frame.shape[0]
        out_msg.width = drawn_frame.shape[1]
        out_msg.encoding = 'bgr8'
        out_msg.is_bigendian = 0
        out_msg.step = drawn_frame.shape[1] * 3
        out_msg.data = drawn_frame.tobytes()

        self.image_pub.publish(out_msg)

def main(args=None):
    rclpy.init(args=args)
    node = DetectNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()