#!/usr/bin/env python3
"""OpenCR に車輪の加速度制限を送る。
turtlebot3_node は profile_acceleration を「実行中に変わったとき」しか OpenCR に送らない (YAML に書いても効かない) ので、
起動を待って一度だけ変更する。頭が重いロボットなので、teleop でも Nav2 でも急発進・急停止させないため。"""
import math
import sys

import rclpy
from rcl_interfaces.msg import Parameter, ParameterType, ParameterValue
from rcl_interfaces.srv import SetParameters


def main():
    rclpy.init()
    node = rclpy.create_node('soft_accel')
    accel = node.declare_parameter('accel', 0.6).value            # m/s^2
    radius = node.declare_parameter('wheel_radius', 0.033).value
    target = node.declare_parameter('target', 'turtlebot3_node').value
    value = accel / (2 * math.pi * radius) * 3600.0               # m/s^2 -> rev/min^2
    cli = node.create_client(SetParameters, f'{target}/set_parameters')
    if not cli.wait_for_service(timeout_sec=60.0):
        node.get_logger().error(f'{target} が見つかりません。加速度制限は入っていません')
        sys.exit(1)
    req = SetParameters.Request(parameters=[Parameter(
        name='motors.profile_acceleration', value=ParameterValue(type=ParameterType.PARAMETER_DOUBLE, double_value=value))])
    for _ in range(5):
        fut = cli.call_async(req)
        rclpy.spin_until_future_complete(node, fut, timeout_sec=5.0)
        if fut.done() and fut.result() and all(r.successful for r in fut.result().results):
            node.get_logger().info(f'加速度制限 {accel} m/s^2 ({value:.0f} rev/min^2) を設定しました')
            return
    node.get_logger().error('加速度制限を設定できませんでした')
    sys.exit(1)


if __name__ == '__main__':
    main()
