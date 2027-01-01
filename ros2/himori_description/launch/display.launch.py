"""モデルだけを RViz で見る。 ros2 launch himori_description display.launch.py [speaker:=true]"""
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    share = get_package_share_directory('himori_description')
    desc = ParameterValue(Command(['xacro ', os.path.join(share, 'urdf', 'himori.urdf.xacro'), ' speaker:=', LaunchConfiguration('speaker')]), value_type=str)
    return LaunchDescription([
        DeclareLaunchArgument('speaker', default_value='false', description='true: スピーカーあり版の形'),
        Node(package='robot_state_publisher', executable='robot_state_publisher', parameters=[{'robot_description': desc}]),
        Node(package='joint_state_publisher', executable='joint_state_publisher'),
        Node(package='rviz2', executable='rviz2', arguments=['-d', os.path.join(share, 'rviz', 'himori.rviz')]),
    ])
