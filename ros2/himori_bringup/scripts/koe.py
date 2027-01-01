#!/usr/bin/env python3
"""灯守の鳴き声。USB スピーカーから短い wav を鳴らす。
  購読: /koe/play (std_msgs/String: greet happy trouble ask)
  発行: /koe/state (std_msgs/String, 鳴らしている声の名前。鳴っていないときは idle)
鳴っている間に来た指示は捨てる。aplay やスピーカーが無いときは, 警告だけ出して動き続ける。"""
import array
import io
import os
import shutil
import subprocess
import sys
import tempfile
import wave

import rclpy
from ament_index_python.packages import get_package_share_directory
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String

LIMIT = 10.0                                              # 秒。これより長く鳴り続けたら止める


def load(path, volume):
    """16 ビットの wav を読み, 音量をかけた wav のバイト列にして返す。"""
    with wave.open(path, 'rb') as w:
        if w.getsampwidth() != 2:
            raise ValueError('16 ビットの wav ではありません')
        ch, rate, pcm = w.getnchannels(), w.getframerate(), array.array('h', w.readframes(w.getnframes()))
    if sys.byteorder == 'big':
        pcm.byteswap()
    pcm = array.array('h', (int(v * volume) for v in pcm))
    if sys.byteorder == 'big':
        pcm.byteswap()
    out = io.BytesIO()
    with wave.open(out, 'wb') as w:
        w.setnchannels(ch)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm.tobytes())
    return out.getvalue()


class Koe(Node):
    def __init__(self):
        super().__init__('koe')
        p = lambda n, d: self.declare_parameter(n, d).value
        self.device = p('device', 'default')
        volume = min(1.0, max(0.0, p('volume', 0.5)))
        d = p('sound_dir', '') or os.path.join(get_package_share_directory('himori_bringup'), 'sounds')
        hello = p('greet_on_start', False)
        self.voices, self.proc, self.since = {}, None, None
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if f.endswith('.wav'):
                try:
                    self.voices[f[:-4]] = load(os.path.join(d, f), volume)
                except (OSError, EOFError, ValueError, wave.Error) as e:
                    self.get_logger().warning(f'{f} を読めません ({e})')
        if not self.voices:
            self.get_logger().warning(f'{d} に wav がありません。鳴りません')
        if not shutil.which('aplay'):
            self.get_logger().warning('aplay がありません。sudo apt install alsa-utils で入ります')
        self.pub = self.create_publisher(String, 'koe/state', 10)
        self.create_subscription(String, 'koe/play', self.on_play, 10)
        self.create_timer(0.05, self.tick)
        if hello:
            self.play('greet')

    def on_play(self, m):
        self.play(m.data)

    def play(self, name):
        if name not in self.voices:
            self.get_logger().warning(f'知らない声 "{name}"。使えるのは {" ".join(self.voices)}')
            return
        if self.proc:
            return
        try:
            with tempfile.TemporaryFile() as f:           # パイプだと長い wav で待たされるので, ファイルで渡す
                f.write(self.voices[name])
                f.seek(0)
                self.proc = subprocess.Popen(['aplay', '-q', '-D', self.device, '-t', 'wav', '-'],
                                             stdin=f, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        except OSError as e:
            self.get_logger().warning(f'aplay を動かせません ({e})')
            return
        self.since = self.get_clock().now()
        self.say(name)

    def say(self, name):
        self.pub.publish(String(data=name))

    def tick(self):
        if not self.proc:
            return
        rc = self.proc.poll()
        if rc is None:
            if (self.get_clock().now() - self.since).nanoseconds > LIMIT * 1e9:
                self.get_logger().warning('音が終わらないので止めます')
                self.proc.kill()
            return
        err = self.proc.stderr.read().decode(errors='replace').strip().splitlines()
        self.proc.stderr.close()
        self.proc = None
        if rc:
            self.get_logger().warning(f'鳴らせませんでした (出力先 {self.device}): {err[0] if err else rc}')
        self.say('idle')

    def stop(self):
        if self.proc:
            self.proc.kill()
            self.proc.wait()


def main():
    rclpy.init()
    node = Koe()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.stop()


if __name__ == '__main__':
    main()
