from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():

    mode = LaunchConfiguration("mode")

    robot_node = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(PathJoinSubstitution([FindPackageShare("bot_control"), "launch", "view.launch.py"])),
        launch_arguments = {"mode" : mode}.items()
    )

    commander_node = Node(
        package = "bot_frontend",
        executable = "commander.py",
        output = "screen"
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            "mode",
            default_value = "hw",
            description = "Robot mode.",
            choices = [
                "gz",
                "hw"
            ]
        ),
        robot_node,
        commander_node
    ])