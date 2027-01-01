#!/usr/bin/env python3
"""灯守の鳴き声 (自作の機械の音) を作る。音の高さの並びだけで書いてあり、録音した音や既成の音源は使っていない。

  uv run --no-project --with numpy python tools/make_voice.py          ros2/himori_bringup/sounds/ に書き出す
  uv run --no-project --with numpy python tools/make_voice.py --check  書き出したものと同じ音になるか調べる

声を変えるときは CALLS を直す。1 音は (始めの高さ Hz, 終わりの高さ Hz, 長さ 秒, 揺れ Hz, 揺れ幅 Hz)。"""
import pathlib
import sys
import wave

import numpy as np

OUT = pathlib.Path(__file__).resolve().parent.parent / 'ros2/himori_bringup/sounds'
RATE = 22050


def rest(t):
    return (0, 0, t, 0, 0)


CALLS = {
    # あいさつ
    'greet': [(900, 1500, .09, 0, 0), rest(.03), (1700, 1250, .08, 0, 0), rest(.03), (1100, 1100, .07, 0, 0), rest(.05), (1300, 2600, .32, 0, 0), (2600, 2100, .14, 28, 120)],
    # よろこぶ
    'happy': [(1400, 2300, .06, 0, 0), rest(.02), (1600, 2500, .06, 0, 0), rest(.02), (1800, 2800, .06, 0, 0), rest(.04), (2000, 2400, .30, 22, 350), (2400, 3100, .10, 0, 0)],
    # こまった
    'trouble': [(1500, 700, .34, 0, 0), rest(.08), (900, 760, .16, 18, 60), rest(.05), (740, 420, .42, 9, 40)],
    # たずねる
    'ask': [(1000, 1050, .10, 0, 0), rest(.04), (1300, 1250, .10, 0, 0), rest(.04), (1100, 2500, .26, 0, 0)],
}


def render(notes):
    """音を 1 つずつ作ってつなぐ。位相を引き継ぐので、つなぎ目で雑音が出ない。"""
    out, phase = [], 0.0
    for a, b, sec, vib_hz, vib in notes:
        n = int(sec * RATE)
        t = np.arange(n) / RATE
        if not a:
            out.append(np.zeros(n))
            continue
        f = a * (b / a) ** (t / sec) + vib * np.sin(2 * np.pi * vib_hz * t)
        p = phase + np.cumsum(2 * np.pi * f / RATE)
        phase = p[-1]
        y = .55 * np.sin(p + .8 * np.sin(2 * p)) + .15 * np.sin(1.5 * p)
        out.append(y * np.minimum(1, np.minimum(t, sec - t) / .006))
    return np.concatenate(out + [np.zeros(RATE // 10)])


if __name__ == '__main__':
    bad = 0
    OUT.mkdir(exist_ok=True)
    for name, notes in CALLS.items():
        pcm = (np.clip(render(notes), -1, 1) * 30000).astype('<i2')
        path = OUT / f'{name}.wav'
        if '--check' in sys.argv:
            with wave.open(str(path)) as w:
                old = np.frombuffer(w.readframes(w.getnframes()), '<i2')
            ok = len(old) == len(pcm) and np.abs(old.astype(int) - pcm).max() <= 1
            bad += not ok
            print('一致' if ok else 'ずれあり', name)
            continue
        with wave.open(str(path), 'wb') as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes(pcm.tobytes())
        print(f'{name}.wav {len(pcm) / RATE:.2f} 秒')
    sys.exit(bad > 0)
