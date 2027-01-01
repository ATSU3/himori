#!/usr/bin/env python3
"""車輪と電装の表示用メッシュを作る。市販部品の CAD は使わず、外形の寸法だけに合わせた簡単な形。
   uv run --with trimesh --with numpy --with shapely --with mapbox-earcut --with manifold3d python tools/make_simple_meshes.py"""
import math, os
import trimesh as T

M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ros2', 'himori_description', 'meshes')
Y = T.transformations.rotation_matrix(math.pi/2, (1, 0, 0))


def box(lo, hi):
    return T.creation.box(bounds=(lo, hi))


def wheel():
    tire = T.creation.annulus(26, 33, 18, sections=72)
    rim = T.creation.annulus(23.5, 26, 15, sections=72)
    hub = T.creation.cylinder(8, 12, sections=40)
    spokes = []
    for i in range(5):                       # 梅鉢にちなんで 5 本
        s = T.creation.box(extents=(18, 6, 6)); s.apply_translation((15.5, 0, 0))
        s.apply_transform(T.transformations.rotation_matrix(2*math.pi*i/5, (0, 0, 1))); spokes.append(s)
    m = T.util.concatenate([tire, rim, hub]+spokes); m.apply_transform(Y); return m


def ball(c, r):
    s = T.creation.icosphere(subdivisions=2, radius=r); s.apply_translation(c); return s


electronics = [
    box((-35.3, 35, 8.8), (11.3, 69, 37.3)), box((-35.3, -69, 8.8), (11.3, -35, 37.3)),          # モーター
    box((-93, -17.5, 10), (-8.5, 17.5, 37.5)),                                                    # 電池
    box((-96, -7.7, -4), (-66, 9, -0.3)), ball((-81, 0, -5), 5),                                  # キャスター
    box((-84.5, -37.5, 62.2), (20.5, 37.5, 63.4)), box((-84.5, 8, 63.4), (-70.5, 17, 74.6)), box((-84.5, -10, 63.4), (-75.5, 2, 72.6)),   # OpenCR
    box((-60, -29.5, 104.3), (-4, 55, 105.4)), box((-22.3, -29.5, 105.4), (-6.3, -8.2, 118.9)),   # Raspberry Pi
    box((-39.6, -29.7, 105.4), (-26.5, -12.2, 121)), box((-57.6, -29.7, 105.4), (-44.5, -12.2, 121))]
# スピーカーあり版: ラズパイが 21.5 mm 後ろへ下がり、前に USB スピーカー (84 x 43 x 32, 両端が丸い) が寝る
pi = T.util.concatenate([m.copy() for m in electronics[-4:]]); pi.apply_translation((-21.5, 0, 0))
ends = [T.creation.cylinder(21.5, 32, sections=48, transform=T.transformations.translation_matrix((10.5, y, 117.3))) for y in (-20.5, 20.5)]
speaker = electronics[:-4]+[pi, box((-11, -20.5, 101.3), (32, 20.5, 133.3))]+ends
for name, m in (('wheel_left', wheel()), ('wheel_right', wheel()), ('electronics', T.util.concatenate(electronics)),
                ('electronics_speaker', T.util.concatenate(speaker))):
    m.apply_scale(0.001); m.export(f'{M}/{name}.stl'); print(name, len(m.faces), (m.bounds*1000).round(1).tolist())
