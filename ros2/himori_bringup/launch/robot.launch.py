"""実機 (Raspberry Pi) で動かす起動ファイル。
  ros2 launch himori_bringup robot.launch.py [use_camera:=false] [use_lidar:=false] [use_opencr:=false] [use_light:=false] [light_mode:=candle] [speaker:=true]
turtlebot3_bringup/robot.launch.py (Burger, LDS-03) と同じ中身で、URDF だけ提灯ロボ、さらにカメラと加速度制限を足したもの。"""
import os
from ament_index_python.packages import get_package_share_directory as share
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration as Conf
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    xacro = os.path.join(share('himori_description'), 'urdf', 'himori.urdf.xacro')
    return LaunchDescription([
        DeclareLaunchArgument('usb_port', default_value='/dev/ttyACM0', description='OpenCR'),
        DeclareLaunchArgument('use_camera', default_value='true'),
        DeclareLaunchArgument('use_lidar', default_value='true'),
        DeclareLaunchArgument('use_opencr', default_value='true'),
        DeclareLaunchArgument('use_light', default_value='true', description='提灯の灯り (LED)'),
        DeclareLaunchArgument('light_mode', default_value='candle', description='off / steady / candle / call'),
        DeclareLaunchArgument('speaker', default_value='false', description='true: スピーカーあり版。形を切り替え, 鳴き声を使えるようにする'),
        DeclareLaunchArgument('accel', default_value='0.6', description='車輪の加速度制限 m/s^2'),
        Node(package='robot_state_publisher', executable='robot_state_publisher', output='screen',
             parameters=[{'robot_description': ParameterValue(Command(['xacro ', xacro, ' speaker:=', Conf('speaker')]), value_type=str)}]),
        Node(package='turtlebot3_node', executable='turtlebot3_ros', output='screen', arguments=['-i', Conf('usb_port')],
             parameters=[os.path.join(share('turtlebot3_bringup'), 'param', 'burger.yaml'), {'namespace': ''}],
             condition=IfCondition(Conf('use_opencr'))),
        Node(package='himori_bringup', executable='soft_accel.py', output='screen',
             parameters=[{'accel': ParameterValue(Conf('accel'), value_type=float)}], condition=IfCondition(Conf('use_opencr'))),
        Node(package='himori_bringup', executable='akari.py', output='screen',
             parameters=[os.path.join(share('himori_bringup'), 'config', 'akari.yaml'), {'mode': Conf('light_mode')}], condition=IfCondition(Conf('use_light'))),
        Node(package='himori_bringup', executable='koe.py', output='screen',
             parameters=[os.path.join(share('himori_bringup'), 'config', 'koe.yaml')], condition=IfCondition(Conf('speaker'))),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(os.path.join(share('coin_d4_driver'), 'launch', 'single_lidar_node.launch.py')),
                                 condition=IfCondition(Conf('use_lidar'))),
        Node(package='camera_ros', executable='camera_node', name='camera', output='screen',
             parameters=[os.path.join(share('himori_bringup'), 'config', 'camera.yaml')],
             remappings=[('~/image_raw', '/camera/image_raw'), ('~/camera_info', '/camera/camera_info')],
             condition=IfCondition(Conf('use_camera')), respawn=True, respawn_delay=5.0),
    ])
