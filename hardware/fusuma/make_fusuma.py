#!/usr/bin/env python3
"""襖の開閉装置 (仮の設計) の部品を作る。実物の襖を測ったら、下の寸法を直してもう一度動かす。
   uv run --with trimesh --with numpy --with shapely --with mapbox-earcut --with manifold3d --with scipy --with networkx --with rtree python make_fusuma.py
座標 (mm): x = 襖の動く向き, y = 鴨居の面から手前, z = 上。原点は鴨居の面の下端で、モーターの軸の真下。"""
import json, math, os
import numpy as np, trimesh as T
from shapely.geometry import Polygon, box as sbox

# ---- 測ったら直す値 (今はすべて仮) ------------------------------------------
REC    = 15.0    # 鴨居の面から襖の面までの奥行き
KAMOI  = 38.0    # 鴨居の見えている高さ (装置の高さはこれ以下)
TRAVEL = 450.0   # 開ける幅
# ---- 決めた値 --------------------------------------------------------------
N, PITCH = 40, 2.0                      # プーリーの歯数, GT2 ベルト
RP = N*PITCH/2/math.pi                  # ピッチ円の半径
RO, RF = RP-.254, 13.6                  # 歯先, つばの半径
CF, BY = 20.0, 13.3                     # モーターの正面の y, ベルトの中心の y
SH = 5.0; AZ = SH+14.25                 # 棚の厚さ, 軸の高さ
MX = [-21, -7, 7, 21]; MD, MT, CV = 10.2, 5.2, .6     # 磁石の位置, 穴の径と深さ, 覆いの厚さ
FY = -REC+7                             # 襖側の部品の表面
AX = TRAVEL+60+2*RF+18                  # 2 つの軸の間隔
ZB = AZ-RP                              # 下のベルトのピッチ線
S = 96
u, d_, n_ = T.boolean.union, T.boolean.difference, T.boolean.intersection


def box(x0, x1, y0, y1, z0, z1): return T.creation.box(bounds=[[x0, y0, z0], [x1, y1, z1]])
def rot(m, a, ax): m.apply_transform(T.transformations.rotation_matrix(math.radians(a), ax)); return m
def cyl(ax, c, r, a, b, n=S, r2=None):
    """軸 ax に沿って a から b までの円柱 (n=6 で六角)。c は残り 2 つの座標。"""
    m = T.creation.cylinder(r, b-a, sections=n); m.apply_translation((0, 0, (a+b)/2))
    if ax == 'x': rot(m, 90, (0, 1, 0)); m.apply_translation((0, *c))
    if ax == 'y': rot(m, -90, (1, 0, 0)); m.apply_translation((c[0], 0, c[1]))
    if ax == 'z': m.apply_translation((*c, 0))
    return m
def prism(ax, pts, a, b):
    """x: (y,z) / z: (x,y) の輪郭を押し出す"""
    m = T.creation.extrude_polygon(Polygon(pts), b-a); m.apply_translation((0, 0, a))
    if ax == 'x': m.apply_transform([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    return m
def lathe(pts, cx, cz):
    """(半径, y) の輪郭を y 軸のまわりに回す"""
    m = T.creation.revolve([(r, y) for r, y in pts], sections=160); m.fix_normals(); rot(m, -90, (1, 0, 0)); m.apply_translation((cx, 0, cz)); return m
def cs(x, z, t):                        # 木ねじ 3.5 mm 皿頭の穴
    k = lathe([(0, t-2.4), (1.9, t-2.4), (4.0, t+.01), (4.0, t+1), (0, t+1)], x, z); return [cyl('y', (x, z), 2.0, -1, t+1), k]


# 1 モーターの台。背板を下にして印刷する
b = u([box(-32, 78, 0, 4, 0, KAMOI), box(-5, 42, 0, 48, 0, SH), prism('x', [(3, 1), (48, 1), (48, SH+1), (12, KAMOI-6), (3, KAMOI-2)], 37.5, 42), cyl('y', (0, AZ), 3.9, 3, 15.4), lathe([(0, 3.9), (7, 3.9), (3.9, 8), (0, 8)], 0, AZ)])
h = [cyl('z', (x, CF+y), 1.5, -1, SH+1) for x in (4, 28) for y in (11, 23)] + [cyl('z', (x, CF+y), 2.7, -1, SH-2) for x in (4, 28) for y in (11, 23)]
motor_mount = d_([b]+h+cs(-24, AZ, 4)+cs(51, 9, 4)+cs(51, 29, 4)+cs(70, AZ, 4))

# 2 モーターのプーリー (GT2 40 歯)。つばの内側は 45 度
def flanged(r, y0, y1): return lathe([(0, y0), (RF, y0), (RF, y0+.5), (r, y0+.5+RF-r), (r, y1-.5-RF+r), (RF, y1-.5), (RF, y1), (0, y1)], 0, AZ)
P0, P1 = 8.6, 18.0
g = [cyl('y', (math.cos(2*math.pi*i/N)*(RO-.2), AZ+math.sin(2*math.pi*i/N)*(RO-.2)), .62, P0+1.4, P1-1.4, 20) for i in range(N)]
s = [cyl('y', (8*math.cos(a), AZ+8*math.sin(a)), r, y0, P1+1) for a in (0, math.pi/2, math.pi, 1.5*math.pi) for r, y0 in ((1.15, P0-1),)] + [cyl('y', (8*math.cos(a), AZ+8*math.sin(a)), 2.1, P0-1, P1-3) for a in (0, math.pi/2, math.pi, 1.5*math.pi)]
pulley = d_([flanged(RO, P0, P1), cyl('y', (0, AZ), 4.2, 0, 30)]+g+s)

# 3 反対側の台 (x は自分の軸が 0)。六角ボルト M5 を裏から入れ, 左右 6 mm 動かして張る
idler_mount = d_([u([box(-38, 38, 0, 4, 0, KAMOI), box(-14, 14, 0, 8.0, AZ-8, AZ+8)]),
    u([cyl('y', (-6, AZ), 2.7, -1, 9), cyl('y', (6, AZ), 2.7, -1, 9), box(-6, 6, -1, 9, AZ-2.7, AZ+2.7)]), box(-10.7, 10.7, -1, 3.7, AZ-4.1, AZ+4.1)]+cs(-29, AZ, 4)+cs(29, AZ, 4))

# 4 反対側のプーリー。625ZZ を両側から 1 個ずつ
idler = d_([flanged(RP-.254-.75, 8.3, 18.3), cyl('y', (0, AZ), 8.05, 7, 13.0), cyl('y', (0, AZ), 8.05, 13.6, 20), cyl('y', (0, AZ), 6.7, 0, 30)])

# 5 動く台。x の端を下にして印刷する
LB = ZB+.254-.63                         # ベルトの背の高さ
py = FY+.3
carriage = d_([prism('x', [(4.6, 13), (8.5, 13), (8.5, LB-.1), (18, LB-.1), (18, -2), (8.5, -11.5), (8.5, -24), (py+1, -24), (py, -23), (py, -5), (py+1, -4), (4.6, -4)], -30, 30)]
    + [cyl('y', (x, -14), MD/2, py+CV, 9) for x in MX] + [cyl('z', (x, BY), 1.7, -20, 20) for x in (-4, 4)] + [cyl('z', (x, BY), 3.25, -20, .6, 6) for x in (-4, 4)])

# 6 ベルトの押さえ。歯の面を上にして印刷する
JZ = ZB+.254
jaw = d_([box(-30, 30, 9, 18, JZ, JZ+5)]+[cyl('z', (x, BY), 1.7, 0, 30) for x in (-4, 4)]
    + [cyl('y', (sx*(9+PITCH*i), JZ+.2), .64, 8, 19, 20) for sx in (-1, 1) for i in range(11)])

# 7 襖側の磁石の板。覆いの面を下にして印刷する
plate = d_([prism('z', [(-30, -REC), (30, -REC), (30, FY-2), (27, FY), (-27, FY), (-30, FY-2)], -24, -4)] + [cyl('y', (x, -14), MD/2, -REC-1, FY-CV) for x in MX])

PARTS = [('f1_motor_mount', motor_mount, (90, (1, 0, 0))), ('f2_motor_pulley', pulley, (-90, (1, 0, 0))), ('f3_idler_mount', idler_mount, (90, (1, 0, 0))), ('f4_idler_pulley', idler, (90, (1, 0, 0))),
         ('f5_carriage', carriage, (90, (0, 1, 0))), ('f6_belt_jaw', jaw, (180, (1, 0, 0))), ('f7_fusuma_magnet_plate', plate, (-90, (1, 0, 0)))]
if __name__ == '__main__':
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stl'); os.makedirs(out, exist_ok=True)
    for k, m, r in PARTS:
        m = rot(m.copy(), *r); m.apply_translation(-m.bounds[0]); m.export(f'{out}/{k}.stl'); print(k, m.is_watertight, len(m.split()), np.round(m.extents, 1), f'{m.volume/1000:.1f} cm3')
    print(f'軸の間隔 {AX:.0f} mm, ベルト {2*AX+2*math.pi*RP-16:.0f} mm, 全体の幅 {AX+78+38:.0f} mm')
