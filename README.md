## The `degirum_ros` package

### Contents

- **Inference node** — generic single-model inference (Image → detections)
- **Launch file** — node launch example

---

## ROS interfaces

### Inputs
- `sensor_msgs/msg/Image` — standard camera input

### Outputs
- `vision_msgs/msg/Detection2DArray` — for object detection node

### Parameters (same schema for both nodes)
- `model` (string) — model name recognized by PySDK (e.g., `yolov8n`, `yolo_widerface`)
- `zoo_url` (string) — DeGirum Hub zoo URL (e.g., `degirum/public`)
- `accelerator` (string) — `hailo`, `edgetpu`, `axelera`, `degirum`, etc.
- `device` (string) — specific device selector if multiple accelerators present
- `confidence_threshold` (float) — default 0.5

### Topics
- Subscribe: `/image` (remappable)
- Publish:
  - `/detections` (detection node)

---
