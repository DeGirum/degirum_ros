# Copyright 2016 Open Source Robotics Foundation, Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import degirum
import degirum_tools
import rclpy
import rclpy.node

from std_msgs.msg import String
from sensor_msgs.msg import Image
from vision_msgs.msg import Detection2DArray, Detection2D, ObjectHypothesisWithPose
from cv_bridge import CvBridge


class PySDKNode(rclpy.node.Node):
    """PySDK wrapper Node class.

    This class subscribes to the "image" topic of type sesnsor_msg.Image, and for each image received
    publishes a vision_msgs.Detection2DArray with inference results on the topic "detections".

    Node Parameters:

     - model: name of the model in the DeGirum model zoo. Required.
     - zoo_url: url of a zoo containing the model. Defaults to "degirum/public".
     - accelerator: accelerator type identifier, from one of those reported by degirum sys-info. Defaults to "TFLITE/CPU".
     - device: inference device ordinal. Defaults to 0.
     - confidence_threshold: floor of confidence threshold for detections. Defaults to 0.5.
     - publish_overlay: set to true to publish an image with detection box overlays. Defaults to False.

    """

    def __init__(self):
        """Constructor."""

        super().__init__("PySDK_node")

        self.cv_bridge = CvBridge()

        # Parameters
        self.declare_parameter("model", "")
        self.declare_parameter("zoo_url", "degirum/public")
        self.declare_parameter("accelerator", "TFLITE/CPU")
        self.declare_parameter("device", 0)
        self.declare_parameter("confidence_threshold", 0.5)
        self.declare_parameter("publish_overlay", False)

        # Input Subscription
        self.subscription = self.create_subscription(Image, "image", self.listener_callback, 10)
        self.subscription  # prevent unused variable warning

        # Output Publication
        self.publisher = self.create_publisher(Detection2DArray, "detections", 10)

    def setup_model(self):
        """Transfers ROS2 parameters to PySDK."""
        # PySDK
        model = self.get_parameter("model").get_parameter_value().string_value
        zoo = self.get_parameter("zoo_url").get_parameter_value().string_value
        device_type = self.get_parameter("accelerator").get_parameter_value().string_value
        device_index = self.get_parameter("device").get_parameter_value().integer_value
        threshold = self.get_parameter("confidence_threshold").get_parameter_value().double_value

        self.model = degirum.load_model(model_name=model, inference_host_address="@local", zoo_url=zoo, device_type=device_type)

        self.model.output_confidence_threshold = threshold
        self.model.devices_selected = [device_index]

    def listener_callback(self, msg):
        """Listener callback for the "image" topic."""
        try:
            image = self.cv_bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
        except Exception as exception:
            self.get_logger().error(f"Corrupt image: {exception}", throttle_duration_sec=1)

        try:
            inference_result = self.model.predict(image)
        except Exception as exception:
            self.get_logger().error(f"Inference error: {exception}", throttle_duration_sec=1)

        reply = Detection2DArray()
        reply.header.stamp = self.get_clock().now().to_msg()
        reply.header.frame_id = msg.header.frame_id

        for result in inference_result.results:
            try:
                detection = Detection2D()
                detection.header = reply.header

                self.get_logger().info(f'Result label: {result["label"]}')

                hypothesis = ObjectHypothesisWithPose()
                hypothesis.hypothesis.class_id = result["label"]
                hypothesis.hypothesis.score = result["score"]
                detection.results.append(hypothesis)

                xtop = result["bbox"][0]
                ytop = result["bbox"][1]
                xbot = result["bbox"][2]
                ybot = result["bbox"][3]

                detection.bbox.center.position.x = (xbot + xtop) / 2
                detection.bbox.center.position.y = (ybot + ytop) / 2
                detection.bbox.size_x = xbot - xtop
                detection.bbox.size_y = ybot - ytop

                reply.detections.append(detection)
            except Exception as exception:
                self.get_logger().error(f"Result parsing error: {exception}", throttle_duration_sec=1)

        self.publisher.publish(reply)


def main(args=None):
    """Main."""
    rclpy.init(args=args)

    node = PySDKNode()
    node.setup_model()

    rclpy.spin(node)


if __name__ == "__main__":
    main()
