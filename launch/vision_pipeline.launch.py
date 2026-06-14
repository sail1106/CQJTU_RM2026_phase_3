from launch import LaunchDescription
from launch_ros.actions import Node
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration

def generate_launch_description():
    model_path_arg = DeclareLaunchArgument('model_path', default_value='')
    conf_thres_arg = DeclareLaunchArgument('conf_thres', default_value='0.5')
    device_arg = DeclareLaunchArgument('device', default_value='cpu')
    video_path_arg = DeclareLaunchArgument('video_path', default_value='')

    camera_node = Node(
        package='rm_vision_detect',
        executable='camera_node',
        name='camera_node',
        parameters=[{'video_path': LaunchConfiguration('video_path')}],
        output='screen'
    )

    detect_node = Node(
        package='rm_vision_detect',
        executable='detect_node',
        name='detect_node',
        parameters=[{
            'model_path': LaunchConfiguration('model_path'),
            'conf_thres': LaunchConfiguration('conf_thres'),
            'device': LaunchConfiguration('device'),
        }],
        output='screen'
    )

    return LaunchDescription([
        model_path_arg,
        conf_thres_arg,
        device_arg,
        video_path_arg,
        camera_node,
        detect_node,
    ])