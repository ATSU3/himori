"""Gazebo (Harmonic) で試す。 ros2 launch himori_bringup gazebo.launch.py [headless:=true] [speaker:=true]"""
import os
from ament_index_python.packages import get_package_share_directory as share
from launch import LaunchDescription
from launch.actions import AppendEnvironmentVariable, DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration as Conf, PythonExpression
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    d, b = share('himori_description'), share('himori_bringup')
    xacro = os.path.join(d, 'urdf', 'himori.urdf.xacro'); world = os.path.join(b, 'worlds', 'zashiki.sdf')
    sim = {'use_sim_time': True}
    return LaunchDescription([
        DeclareLaunchArgument('headless', default_value='false'), DeclareLaunchArgument('speaker', default_value='false', description='true: スピーカーあり版の形'),
        AppendEnvironmentVariable('GZ_SIM_RESOURCE_PATH', os.path.dirname(d)),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(os.path.join(share('ros_gz_sim'), 'launch', 'gz_sim.launch.py')),
            launch_arguments={'gz_args': PythonExpression(["'-r -v2 ' + ('-s --headless-rendering ' if '", Conf('headless'), "' == 'true' else '') + '", world, "'"]),
                              'on_exit_shutdown': 'true'}.items()),
        Node(package='robot_state_publisher', executable='robot_state_publisher', output='screen',
             parameters=[sim, {'robot_description': ParameterValue(Command(['xacro ', xacro, ' sim:=true speaker:=', Conf('speaker')]), value_type=str)}]),
        Node(package='ros_gz_sim', executable='create', arguments=['-name', 'himori', '-topic', 'robot_description', '-z', '0.002'], output='screen'),
        Node(package='ros_gz_bridge', executable='parameter_bridge', output='screen', parameters=[sim], arguments=[
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock', '/cmd_vel@geometry_msgs/msg/TwistStamped]gz.msgs.Twist',
            '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry', '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
            '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model', '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
            '/imu@sensor_msgs/msg/Imu[gz.msgs.IMU', '/camera/image_raw@sensor_msgs/msg/Image[gz.msgs.Image',
            '/camera/camera_info@sensor_msgs/msg/CameraInfo[gz.msgs.CameraInfo']),
    ])
