"""灯りノードの検査: 信号の形, 電流制限, モード切替, 電池警告。akari.py を起動した状態で実行"""
import importlib.util, os, sys, time
from ament_index_python.packages import get_package_prefix
import rclpy
from std_msgs.msg import ColorRGBA, String
from sensor_msgs.msg import BatteryState
sp = importlib.util.spec_from_file_location('akari', os.path.join(get_package_prefix('himori_bringup'), 'lib', 'himori_bringup', 'akari.py')); A = importlib.util.module_from_spec(sp); sp.loader.exec_module(A)
bad = 0
def chk(n, ok, v=''):
    global bad; bad += not ok; print('OK ' if ok else 'NG ', n, v)
def dec(b):
    bits = ''.join(f'{x:08b}' for x in b[4:-40]); s = ''.join({'1000': '0', '1100': '1'}[bits[i:i+4]] for i in range(0, len(bits), 4)); return [int(s[i:i+8], 2) for i in range(0, len(s), 8)]
chk('信号 GRBW の往復', dec(A.encode([(1, 2, 3, 4), (255, 0, 170, 85)])) == [2, 1, 3, 4, 0, 255, 170, 85])
chk('信号 GRB の往復', dec(A.encode([(1, 2, 3), (255, 0, 170)])) == [2, 1, 3, 0, 255, 170]); chk('電球色を 3 色に混ぜる', A.to_rgb((0, 0, 0, 255)) == (255, 107, 20) and A.to_rgb((255, 0, 9, 0)) == (255, 0, 9))
px, a = A.limit([(255,)*3]*10, 20.0, 0.2); chk('全色最大でも 0.2A 以下', a <= 0.2001 and sum(map(sum, px))/255*.02 <= 0.2, f'{a:.2f}A'); chk('消灯時に割り算で落ちない', A.limit([(0,)*4]*20, 20., .8)[1] == 0)
rclpy.init(); n = rclpy.create_node('chk'); got = []; n.create_subscription(ColorRGBA, 'akari/state', lambda m: got.append((m.r, m.g, m.b, m.a)), 10)
pm, pc, pb = n.create_publisher(String, 'akari/mode', 10), n.create_publisher(ColorRGBA, 'akari/color', 10), n.create_publisher(BatteryState, 'battery_state', 10)
def see(sec, keep=1.0):
    got.clear(); e = time.time()+sec
    while time.time() < e: rclpy.spin_once(n, timeout_sec=.05)
    k = got[-int(keep*30):]; return k
def mode(m): pm.publish(String(data=m))
x = see(4, 2); w = [q[3] for q in x]; chk('ろうそく: 電球色だけが揺らぐ', len(w) > 40 and max(w)-min(w) > .08 and min(w) > .25 and max(q[0] for q in x) == 0, f'{min(w):.2f}-{max(w):.2f}')
mode('steady'); x = see(3); w = [q[3] for q in x]; chk('一定: 揺れない', max(w)-min(w) < .01 and abs(w[-1]-.6) < .03, f'{w[-1]:.2f}')
mode('へん'); x = see(1, .5); chk('知らないモードは無視', x[-1][3] > .5)
pc.publish(ColorRGBA(r=0., g=0., b=1., a=0.)); x = see(1, .5); chk('色の変更', x[-1][2] > .5 and x[-1][3] == 0)
mode('off'); x = see(4, .5); chk('消灯', max(x[-1]) < .01)
pb.publish(BatteryState(voltage=10.8)); x = see(3); chk('電池低下: 消灯中でも赤', max(q[0] for q in x) > .1 and max(q[2] for q in x) == 0)
pb.publish(BatteryState(voltage=11.2)); x = see(1.5); chk('11.2V ではまだ警告を続ける', x[-1][0] > .02)
pb.publish(BatteryState(voltage=12.0)); x = see(4, .3); chk('回復で戻る', max(x[-1]) < .01)
print('不合格', bad); sys.exit(bad > 0)
