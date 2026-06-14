# CQJTU RM2026 视觉组阶段三

## 架构说明
- **camera_node**：读取视频，发布 `/camera/image_raw`
- **detect_node**：订阅图像，YOLOv8 推理，发布带检测框的 `/detection_image`

## 启动命令
\`\`\`bash
ros2 launch rm_vision_detect vision_pipeline.launch.py \
    video_path:=/path/to/video \
    model_path:=/path/to/best.pt \
    conf_thres:=0.5 \
    device:='cuda:0'
\`\`\`

## 参数说明
- video_path: 输入视频路径
- model_path: 模型权重路径
- conf_thres: 置信度阈值
- device: 推理设备（cpu / cuda:0）

## 问题与解决
1. NumPy 2.x 与 cv_bridge 不兼容 → 手动构建 Image 消息
2. vision_msgs 类型校验严格 → 简化为仅发布绘制图像，满足基础要求
3. device 参数类型 → 使用 'cuda:0' 字符串传入
