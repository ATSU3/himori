"""地図を使った自律移動 (PC 側で実行)。 ros2 launch himori_bringup nav2.launch.py map:=/path/map.yaml [use_sim_time:=true] [slam:=True]"""
import os
from ament_index_python.packages import get_package_share_directory as share
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration as Conf


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('map', default_value=''), DeclareLaunchArgument('slam', default_value='False'), DeclareLaunchArgument('use_sim_time', default_value='false'),
        IncludeLaunchDescription(PythonLaunchDescriptionSource(os.path.join(share('nav2_bringup'), 'launch', 'bringup_launch.py')),
                                 launch_arguments={'map': Conf('map'), 'slam': Conf('slam'), 'use_sim_time': Conf('use_sim_time'),
                                                   'params_file': os.path.join(share('himori_bringup'), 'config', 'nav2.yaml')}.items()),
    ])
