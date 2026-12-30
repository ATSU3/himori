#!/usr/bin/env python3
"""Gazebo 上の動作確認: 前進と急停止, 旋回, 傾き, /scan, カメラ。 画像は引数のフォルダに保存。"""
import math, sys, time
import numpy as np
import rclpy
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from rclpy.qos import qos_profile_sensor_data as Q
from sensor_msgs.msg import CameraInfo, Image, Imu, LaserScan
from tf2_ros import Buffer, TransformListener

rclpy.init(); n = rclpy.create_node('sim_check'); L = {}; T = []; cnt = {}
def sub(t, m):
    def cb(x):
        L[t] = x; cnt[t] = cnt.get(t, 0)+1
        if t == '/imu': q = x.orientation; T.append(math.degrees(math.acos(max(-1, min(1, 1-2*(q.x**2+q.y**2))))))
    n.create_subscription(m, t, cb, Q)
for t, m in (('/odom', Odometry), ('/scan', LaserScan), ('/imu', Imu), ('/camera/image_raw', Image), ('/camera/camera_info', CameraInfo)): sub(t, m)
pub = n.create_publisher(TwistStamped, '/cmd_vel', 10); buf = Buffer(); TransformListener(buf, n)
def run(v, w, s):
    t0 = time.time()
    while time.time()-t0 < s:
        c = TwistStamped(); c.header.stamp = n.get_clock().now().to_msg(); c.twist.linear.x = float(v); c.twist.angular.z = float(w); pub.publish(c); rclpy.spin_once(n, timeout_sec=0.02)
def pose(): p = L['/odom'].pose.pose; return p.position.x, p.position.y, 2*math.atan2(p.orientation.z, p.orientation.w)
t0 = time.time()
while time.time()-t0 < 60 and len(L) < 5: rclpy.spin_once(n, timeout_sec=0.1)
print('受信:', sorted(L)); run(0, 0, 2); ok = len(L) == 5
def chk(name, good, val): global ok; ok &= bool(good); print('OK ' if good else 'NG ', name, val)
rest = T[-1]; chk('静止時の傾き < 1 deg', rest < 1, round(rest, 3))
a = pose(); T.clear(); run(0.2, 0, 4); run(0, 0, 1.5); b = pose(); d = math.hypot(b[0]-a[0], b[1]-a[1]); chk('0.2 m/s 前進→急停止 の移動量', 0.5 < d < 0.95, round(d, 3)); chk('走行中の最大傾き < 4 deg', max(T) < 4, round(max(T), 3))
T.clear(); a = pose(); run(0, 1.0, 3); run(0, 0, 1); b = pose(); dy = (b[2]-a[2]) % (2*math.pi); chk('旋回 [rad]', 1.8 < dy < 3.6, round(dy, 2)); chk('旋回中の最大傾き < 4 deg', max(T) < 4, round(max(T), 3))
s = L['/scan']; r = np.array(s.ranges); f = np.isfinite(r); chk('/scan 点数・有効率', len(r) == 400 and f.mean() > 0.95, (len(r), round(float(f.mean()), 3), 'min %.2f max %.2f' % (r[f].min(), r[f].max()))); chk('LiDAR が自分の体を見ていない (min > 0.25 m)', r[f].min() > 0.25, round(float(r[f].min()), 3))
im = L['/camera/image_raw']; A = np.frombuffer(im.data, np.uint8).reshape(im.height, im.width, 3); chk('カメラ画像', A.std() > 5, (im.width, im.height, im.encoding, im.header.frame_id))
for c in ('base_scan', 'camera_optical_frame', 'imu_link'):
    t = buf.lookup_transform('base_footprint', c, rclpy.time.Time()).transform.translation; print('TF base_footprint ->', c, [round(q, 4) for q in (t.x, t.y, t.z)])
if len(sys.argv) > 1:
    from PIL import Image as P
    P.fromarray(A).save(sys.argv[1]+'/sim_camera.png')
print('結果:', 'すべて合格' if ok else '不合格あり'); sys.exit(not ok)
