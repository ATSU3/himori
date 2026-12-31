#!/usr/bin/env python3
"""組み立てた状態でぶつからないか、すき間・強さ・張り出しを調べる。動かし方は make_fusuma.py と同じ"""
import math, warnings, numpy as np, trimesh as T
warnings.filterwarnings('ignore')
import make_fusuma as M
from make_fusuma import *
mv = lambda m, x=0, y=0, z=0: (lambda k: (k.apply_translation((x, y, z)), k)[1])(m.copy())
ang = math.radians(4)
# 市販の部品。モーターは公式図面 XL-430 (24-Mar-18) の寸法
motor = u([box(-11.25, 35.25, CF, CF+34, AZ-14.25, AZ+14.25), cyl('y', (0, AZ), 10.25, CF-2, CF), cyl('y', (0, AZ), 4, CF-3.9, CF), cyl('y', (0, AZ), 10.25, CF+34, CF+36)])
bear = [d_([cyl('y', (0, AZ), 7.99, a, a+5), cyl('y', (0, AZ), 2.5, a-1, a+6)]) for a in (8.0, 13.6)]
bolt5 = u([cyl('y', (0, AZ), 2.45, 0.2, 25.2), cyl('y', (0, AZ), 4.6, .1, 3.6, 6)])
def run(z0, up): return box(-AX, 0, BY-3, BY+3, *( (z0-.376, z0+.254) if not up else (z0-.254, z0+.376) ))
belt_hi = run(AZ+RP, True); belt_lo = run(ZB, False)
kamoi = box(-1200, 400, -30, -.01, 0.01, 60); fusuma = box(-1200, 400, -REC-30, -REC-.01, -500, -.5)
m3 = [u([cyl('z', (x, BY), 1.5, JZ+5-16, JZ+5), cyl('z', (x, BY), 2.75, JZ+5.01, JZ+8), cyl('z', (x, BY), 3.1, -1.9, .5, 6)]) for x in (-4, 4)]
magA = [cyl('y', (x, -14), 5, py+CV, py+CV+5) for x in MX]; magB = [cyl('y', (x, -14), 5, FY-CV-5, FY-CV) for x in MX]
m2 = [u([cyl('y', (8*math.cos(a), AZ+8*math.sin(a)), 1, P1-3, P1+3), cyl('y', (8*math.cos(a), AZ+8*math.sin(a)), 1.9, P1-5, P1-3)]) for a in (0, math.pi/2, math.pi, 1.5*math.pi)]
m26 = [u([cyl('z', (x, CF+y), 1.3, SH-2, SH+3), cyl('z', (x, CF+y), 2.4, SH-4, SH-2)]) for x in (4, 28) for y in (11, 23)]
bad = 0
def hit(n, a, b, ok=.01):
    global bad
    v = sum(max(0, n_([p, q]).volume) if n_([p, q]).faces.shape[0] else 0 for p in a for q in b); f = v > ok; bad += f; print('  不合格' if f else '  合格', n, f'重なり {v:.3f} mm3')
L = lambda m: [mv(m, -AX)]
fixR = [motor_mount]; fixL = L(idler_mount)
hit('モーターと台', [motor], fixR); hit('モーターとプーリー', [motor], [pulley]); hit('プーリーと台', [pulley], fixR)
hit('プーリーのねじと台・モーター', [n_([k, box(-20, 20, 0, P1-2.9, 0, 60)]) for k in m2], fixR+[pulley]); hit('底のねじと台', m26, fixR)
hit('ベルトと 2 つの台', [belt_hi, belt_lo], fixR+fixL); hit('ベルトとモーター', [belt_hi, belt_lo], [motor])
for s_ in (-6, 0, 6):
    hit(f'反対側のプーリー (張り {s_:+d} mm) と台', [mv(idler, -AX+s_)]+[mv(b, -AX+s_) for b in bear], fixL); hit(f'ボルト (張り {s_:+d} mm)', [mv(bolt5, -AX+s_)], fixL+[mv(idler, -AX+s_)])
hit('軸受とプーリー', bear, [idler]); hit('台と鴨居・襖', fixR+fixL, [kamoi, fusuma])
x1 = -(RF+30+6); x0 = x1-TRAVEL; car = [carriage, jaw]
for x in np.linspace(x0, x1, 10):
    c_ = [mv(k, x) for k in car+m3+magA]; hit(f'動く台 x={x:.0f}', c_, fixR+fixL+[mv(idler, -AX), pulley, motor, kamoi, fusuma, belt_hi, mv(plate, x)])
hit('動く台と押さえ', [carriage], [jaw]); hit('ねじ・磁石と動く台', m3+magA, car); hit('磁石と襖側の板', magB, [plate]); hit('襖側の板と鴨居・襖', [plate], [kamoi, fusuma])
for x in (x0, x1): hit(f'襖側の板 x={x:.0f} と台', [mv(plate, x)], fixR+fixL)
print('左右の余り', round(x0-30-(-AX+6+RF), 1), 'mm / 磁石の間', round(2*CV+py-FY, 2), 'mm / 鴨居からの出っ張り', CF+36, 'mm / 高さ', KAMOI, 'mm')
# 強さ: ベルトの張り 2x15 N と引く力 25 N を、台がすべて受けるとして
F = 55.0; w, t = 38.0, 4.0
print('棚の付け根のせん断', round(F/(47*SH), 2), 'MPa / 支えの軸 (径 7.8) の曲げ', round(F*5.3*32/math.pi/7.8**3, 1), 'MPa / 動く台の首 60x3.9 の曲げ', round(25*20.5*6/(60**2*3.9), 2), 'MPa (PLA の目安 30 MPa 以下)')
print('テープの面', round(110*38/100), 'cm2 と', round(76*38/100), 'cm2')
for k, m, r in PARTS:
    q = rot(m.copy(), *r); q.apply_translation(-q.bounds[0]); f = (q.face_normals[:, 2] < -.75) & (q.triangles_center[:, 2] > .3); print(k, f'下向きの面 {q.area_faces[f].sum():.0f} mm2, 底 {q.area_faces[(q.face_normals[:,2]<-.99)&(q.triangles_center[:,2]<.05)].sum():.0f} mm2')
print('不合格', bad)
