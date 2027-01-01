"""鳴き声ノードの検査: 音量, 出力先, 重なった指示, 知らない声, スピーカーが無いとき。本物の代わりに, 受け取った音を保存する偽の aplay を使うので, 音は鳴らない。"""
import array, io, os, signal, stat, subprocess, sys, tempfile, time, wave
from ament_index_python.packages import get_package_prefix, get_package_share_directory
import rclpy
from std_msgs.msg import String
EXE = os.path.join(get_package_prefix('himori_bringup'), 'lib', 'himori_bringup', 'koe.py'); SND = os.path.join(get_package_share_directory('himori_bringup'), 'sounds')
bad = 0
def chk(n, ok, v=''):
    global bad; bad += not ok; print('OK ' if ok else 'NG ', n, v)
def pcm(b):
    w = wave.open(io.BytesIO(b) if isinstance(b, bytes) else b); return w.getframerate(), array.array('h', w.readframes(w.getnframes()))
rclpy.init(); n = rclpy.create_node('chk'); got = []; n.create_subscription(String, 'koe/state', lambda m: got.append(m.data), 10); pub = n.create_publisher(String, 'koe/play', 10)
def spin(s):
    e = time.time()+s
    while time.time() < e: rclpy.spin_once(n, timeout_sec=.02)
def run(script, params, body):
    with tempfile.TemporaryDirectory() as t:
        if script:
            f = t+'/aplay'; open(f, 'w').write('#!/bin/sh\n'+script.replace('%T', t)); os.chmod(f, os.stat(f).st_mode | stat.S_IEXEC)
        args = [a for k, v in params.items() for a in ('-p', f'{k}:={v}')]
        path = t+':'+os.environ['PATH']
        p = subprocess.Popen([sys.executable, EXE, '--ros-args', *args], env={**os.environ, 'PATH': path}, stderr=subprocess.PIPE, text=True)
        e = time.time()+10
        while (pub.get_subscription_count() < 1 or n.count_publishers('/koe/state') < 1) and time.time() < e: spin(.05)
        spin(.5); got.clear(); body(t); alive = p.poll() is None; p.send_signal(signal.SIGINT); err = p.communicate(timeout=10)[1]
        while pub.get_subscription_count(): spin(.05)
        return alive, err
say = lambda s: pub.publish(String(data=s))
def normal(t):
    for v in ('greet', 'happy', 'trouble', 'ask'):
        got.clear(); say(v); spin(.8); b = open(t+'/last.wav', 'rb').read(); (r, a), (r0, a0) = pcm(b), pcm(f'{SND}/{v}.wav')
        chk(f'{v}: 音量 0.5 で全部渡る', r == r0 == 22050 and len(a) == len(a0) and max(abs(x-y*.5) for x, y in zip(a, a0)) <= 1, f'{len(a)/r:.2f} 秒'); chk(f'{v}: 状態が 声の名前 → idle', got == [v, 'idle'], got)
    chk('出力先を aplay へ渡す', '-D plughw:CARD=X' in open(t+'/args').read(), open(t+'/args').readline().strip())
    k = len(open(t+'/args').readlines()); say('greet'); spin(.1); say('happy'); spin(.9); chk('鳴っている間の指示は捨てる', len(open(t+'/args').readlines()) == k+1)
    got.clear(); say('へん'); spin(.4); chk('知らない声は鳴らさない', got == [] and len(open(t+'/args').readlines()) == k+1)
ok, err = run('echo "$@" >> %T/args; cat > %T/last.wav; sleep .3\n', {'device': 'plughw:CARD=X', 'volume': 0.5}, normal); chk('最後まで動いている', ok); chk('終わるときに異常なし', 'Traceback' not in err)
def fail(t): say('ask'); spin(.8); say('ask'); spin(.8); chk('スピーカーが無い: 失敗のあとも次の指示を受ける', got == ['ask', 'idle']*2, got)
ok, err = run('echo "aplay: main:830: audio open error: No such file or directory" >&2; exit 1\n', {}, fail); chk('スピーカーが無い: 止まらず, 理由を出す', ok and 'audio open error' in err and 'Traceback' not in err)
print('不合格', bad); sys.exit(bad > 0)
