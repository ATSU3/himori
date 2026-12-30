#!/usr/bin/env python3
"""SLAM しながら Nav2 でゴールへ行けるか。"""
import math, re, subprocess, sys, time
import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose
from nav_msgs.msg import Odometry
from rclpy.action import ActionClient
from rclpy.parameter import Parameter
from tf2_ros import Buffer, TransformListener
rclpy.init(); n = rclpy.create_node('nav_check', parameter_overrides=[Parameter('use_sim_time', value=True)]); o = {}
n.create_subscription(Odometry, '/odom', lambda m: o.update(p=m.pose.pose.position), 10)
buf = Buffer(); TransformListener(buf, n)
def truth():
    s = subprocess.run(['gz', 'model', '-m', 'himori', '-p'], capture_output=True, text=True, timeout=15).stdout
    v = re.findall(r'\[([-\d.e]+) ([-\d.e]+) ([-\d.e]+)\]', s); return float(v[0][0]), float(v[0][1])
c = ActionClient(n, NavigateToPose, 'navigate_to_pose'); assert c.wait_for_server(timeout_sec=60)
ok = True
for x, y in ((1.0, 0.3), (-1.0, 1.0)):
    for k in range(10):
        g = NavigateToPose.Goal(); g.pose = PoseStamped(); g.pose.header.frame_id = 'map'; g.pose.pose.position.x, g.pose.pose.position.y = x, y; g.pose.pose.orientation.w = 1.0
        f = c.send_goal_async(g); rclpy.spin_until_future_complete(n, f, timeout_sec=10)
        if f.result() and f.result().accepted: break
        time.sleep(3)
    r = f.result().get_result_async(); t = time.time(); rclpy.spin_until_future_complete(n, r, timeout_sec=90); st = r.result().status if r.done() else 'timeout'
    for _ in range(40): rclpy.spin_once(n, timeout_sec=0.05)
    m = buf.lookup_transform('map', 'base_footprint', rclpy.time.Time()).transform.translation; tx, ty = truth(); e = math.hypot(tx-x, ty-y)
    print(f'   真値 ({tx:.2f}, {ty:.2f})  地図上 ({m.x:.2f}, {m.y:.2f})  オドメトリ ({o["p"].x:.2f}, {o["p"].y:.2f})')
    good = st == 4 and e < 0.35; ok &= good
    print('OK ' if good else 'NG ', f'ゴール ({x}, {y}) 状態 {st} (4=成功) 残り {e:.2f} m, {time.time()-t:.0f} 秒')
sys.exit(not ok)
