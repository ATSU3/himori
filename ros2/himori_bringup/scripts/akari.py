#!/usr/bin/env python3
"""提灯の灯り。SK6812 の LED テープ (3 色の RGB か, 電球色つき 4 色の RGBW) をラズパイの SPI (GPIO10) で光らせる。
  購読: /akari/mode (std_msgs/String: off steady candle call), /akari/color (std_msgs/ColorRGBA, a=電球色), /battery_state
  発行: /akari/state (std_msgs/ColorRGBA, 電流制限をかけた後の平均色)
SPI が無い PC では光らせずに /akari/state だけを出す。"""
import math
import random

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from sensor_msgs.msg import BatteryState
from std_msgs.msg import ColorRGBA, String

MODES = ('off', 'steady', 'candle', 'call')
RATE = 30.0
WARM = (1.0, 0.42, 0.08)                                  # 3 色のテープで混ぜて作る電球色


def encode(pixels):
    """(r, g, b) か (r, g, b, w) 0-255 -> SPI のバイト列。3.2 MHz で 1 ビットを 4 ビットに広げる (0=1000, 1=1100)。送る順は GRB(W)。"""
    out = bytearray(4)                                    # 頭の 0: 信号線を確実に低くする
    for r, g, b, *w in pixels:
        for v in (g, r, b, *w):
            for i in (6, 4, 2, 0):
                q = (v >> i) & 3
                out.append((0xC0 if q & 2 else 0x80) | (0x0C if q & 1 else 0x08))
    return bytes(out + bytearray(40))                     # 80 us 以上の休みで確定


def to_rgb(p):
    """電球色 (w) を赤・緑・青に混ぜて, 3 色のテープ用にする。"""
    return tuple(min(255, int(v + p[3] * k)) for v, k in zip(p[:3], WARM))


def limit(pixels, ma, amps):
    """合計電流が amps を超えるなら, 全体を同じ割合で暗くする。"""
    total = sum(sum(p) for p in pixels) / 255.0 * ma / 1000.0
    k = min(1.0, amps / total) if total > 0 else 1.0
    return [tuple(int(v * k) for v in p) for p in pixels], total * k


class Akari(Node):
    def __init__(self):
        super().__init__('akari')
        p = lambda n, d: self.declare_parameter(n, d).value
        self.n = p('num_leds', 10)
        self.rgbw = p('rgbw', False)
        self.mode = p('mode', 'candle')
        self.bright = min(1.0, max(0.0, p('brightness', 0.6)))
        self.amps, self.ma, self.low_v = p('max_current', 0.2), p('ma_per_channel', 20.0), p('low_voltage', 11.0)
        if self.mode not in MODES:
            self.get_logger().warning(f'知らないモード {self.mode}。candle にします')
            self.mode = 'candle'
        self.color, self.low, self.t, self.level = (0.0, 0.0, 0.0, 1.0), False, 0.0, 0.0
        self.flick, self.goal = [1.0, 1.0], [1.0, 1.0]
        self.spi = None
        dev = p('spi_device', '/dev/spidev0.0')
        try:
            import spidev
            bus, cs = dev.replace('/dev/spidev', '').split('.')
            self.spi = spidev.SpiDev()
            self.spi.open(int(bus), int(cs))
            self.spi.max_speed_hz, self.spi.mode = 3200000, 0
        except (ImportError, OSError, ValueError) as e:
            self.spi = None
            self.get_logger().warning(f'{dev} を開けません ({e})。LED は光りません。/akari/state だけ出します')
        self.pub = self.create_publisher(ColorRGBA, 'akari/state', 10)
        self.create_subscription(String, 'akari/mode', self.on_mode, 10)
        self.create_subscription(ColorRGBA, 'akari/color', self.on_color, 10)
        self.create_subscription(BatteryState, 'battery_state', self.on_batt, 10)
        self.create_timer(1.0 / RATE, self.tick)

    def on_mode(self, m):
        if m.data in MODES:
            self.mode = m.data
        else:
            self.get_logger().warning(f'知らないモード "{m.data}"。使えるのは {" ".join(MODES)}')

    def on_color(self, m):
        v = (m.r, m.g, m.b, m.a)
        if all(math.isfinite(x) for x in v):
            self.color = tuple(min(1.0, max(0.0, x)) for x in v)

    def on_batt(self, m):
        if self.low_v <= 0 or not math.isfinite(m.voltage) or m.voltage < 5.0:    # 5V 未満は USB 給電中など
            return
        was = self.low
        self.low = m.voltage < self.low_v + (0.3 if self.low else 0.0)            # 0.3V 戻るまで警告を続ける
        if self.low and not was:
            self.get_logger().warning(f'電池が減っています ({m.voltage:.1f} V)')

    def frame(self):
        self.t += 1.0 / RATE
        mode = self.mode
        self.level += (float(mode != 'off' or self.low) - self.level) * 0.08      # ふわっと点いて消える
        c, gain = self.color, [1.0, 1.0]
        if self.low:
            c, gain = (1.0, 0.0, 0.0, 0.0), [0.35 + 0.25 * math.sin(self.t * 2.0)] * 2
        elif mode == 'candle':                                                  # 上下を別々に, ゆっくりした揺らぎ
            for i in (0, 1):
                if random.random() < 0.12:                                      # 平均 0.3 秒ごとに次の明るさを決める
                    self.goal[i] = random.uniform(0.55, 1.0)
                self.flick[i] += (self.goal[i] - self.flick[i]) * 0.2
            gain = self.flick
        elif mode == 'call':                                                    # 呼ばれた返事: 大きく明滅
            gain = [0.6 + 0.4 * math.sin(self.t * 5.0)] * 2
        h = self.n // 2
        px = []
        for i in range(self.n):
            k = self.bright * self.level * gain[0 if i < h else 1]
            px.append(tuple(int(255 * k * v) for v in c))
        wire = px if self.rgbw else [to_rgb(q) for q in px]
        want = sum(map(sum, wire))
        wire, amps = limit(wire, self.ma, self.amps)
        k = min(1.0, amps * 255000.0 / self.ma / want) if want else 1.0
        return [tuple(v * k for v in q) for q in px], wire                       # 表示用の色, テープへ送る値

    def tick(self):
        px, wire = self.frame()
        if self.spi:
            self.spi.xfer2(list(encode(wire)))
        a = [sum(p[k] for p in px) / 255.0 / max(1, self.n) for k in range(4)]
        self.pub.publish(ColorRGBA(r=a[0], g=a[1], b=a[2], a=a[3]))

    def off(self):
        if self.spi:
            self.spi.xfer2(list(encode([(0,) * (4 if self.rgbw else 3)] * self.n)))
            self.spi.close()


def main():
    rclpy.init()
    node = Akari()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.off()


if __name__ == '__main__':
    main()
