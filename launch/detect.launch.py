from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    # Declare launch parameters
    model_arg = DeclareLaunchArgument(name="model")
    zoo_arg = DeclareLaunchArgument(name="zoo_url", default_value="degirum/public")
    device_type_arg = DeclareLaunchArgument(name="accelerator", default_value="TFLITE/CPU")
    device_index_arg = DeclareLaunchArgument(name="device", default_value="0")
    threshold_arg = DeclareLaunchArgument(name="confidence_threshold", default_value="0.5")
    overlay_arg = DeclareLaunchArgument(name="publish_overlay", default_value="False")

    # Construct description
    return LaunchDescription(
        [
            model_arg,
            zoo_arg,
            device_type_arg,
            device_index_arg,
            threshold_arg,
            overlay_arg,
            Node(
                package="degirum_ros",
                executable="detect",
                name="detector",
                parameters=[
                    {
                        "model": LaunchConfiguration("model"),
                        "zoo_url": LaunchConfiguration("zoo_url"),
                        "accelerator": LaunchConfiguration("accelerator"),
                        "device": LaunchConfiguration("device"),
                        "confidence_threshold": LaunchConfiguration("confidence_threshold"),
                        "publish_overlay": LaunchConfiguration("publish_overlay"),
                    }
                ],
            ),
        ]
    )
