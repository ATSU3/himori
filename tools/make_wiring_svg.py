#!/usr/bin/env python3
"""電装の図 (docs/images/guide/densou_*.svg) を描く。   python3 tools/make_wiring_svg.py   追加のライブラリは不要"""
import pathlib
O = pathlib.Path(__file__).resolve().parent.parent/'docs/images/guide'
INK, SUB, LINE, KIN, AO, SHU, MIDORI = '#2a2520', '#6b6259', '#6b6259', '#b07a12', '#1f6f9c', '#b8331b', '#2f7d4f'
CSS = '.fl{stroke-dasharray:3 15;animation:fl 1s linear infinite}@keyframes fl{to{stroke-dashoffset:-18}}.ro{animation:ro 3s linear infinite;transform-box:fill-box;transform-origin:center}@keyframes ro{to{transform:rotate(360deg)}}.pu{animation:pu 1.8s ease-in-out infinite}@keyframes pu{50%{opacity:.35}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}'


def T(x, y, s, z=16, c=INK, a='start', w=400):
    return f'<text x="{x}" y="{y}" font-size="{z}" fill="{c}" text-anchor="{a}" font-weight="{w}">{s}</text>'


def B(x, y, w, h, f='#fff', s=LINE, r=8, q=1.6, x_=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{s}" stroke-width="{q}" {x_}/>'


def C(x, y, r, f='#fff', s=LINE, q=1.6, x_=''):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" stroke="{s}" stroke-width="{q}" {x_}/>'


def W(d, c, back=False):
    """線。中を粒が流れる (back: 逆向き)"""
    k = ' style="animation-direction:reverse"' if back else ''
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><path class="fl" d="{d}" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round"{k}/>'


def tag(x, y, s, c, z=14):
    w = sum(z if ord(ch) > 255 else z*.58 for ch in s)+28
    return B(x-w/2, y-z*.5-6, w, z+12, '#fff', c, 13, 1.6)+T(x, y+z*.36, s, z, c, 'middle', 600)


def save(name, w, h, title, body):
    (O/f'densou_{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Hiragino Sans,Noto Sans JP,Yu Gothic,Meiryo,sans-serif" role="img"><title>{title}</title><style>{CSS}</style><rect width="{w}" height="{h}" rx="14" fill="#faf8f4" stroke="#e2dcd2"/>{"".join(body)}</svg>\n')


def head(x, y, a, b, c=INK):
    return T(x, y, a, 18, c, 'start', 700)+T(x, y+21, b, 13, SUB)


# ---- 1. 全体
b = [T(30, 40, '電装の全体図', 21, w=700), W('M430 34H470', KIN), T(482, 40, '電気', 15), W('M540 34H580', AO), T(592, 40, '信号・データ', 15), W('M706 34H746', MIDORI), T(758, 40, '電気と信号が一緒', 15)]
# 段の帯
for y, h, t, u in ((62, 196, '提灯と頭', ''), (266, 206, '二の段', 'ラズパイ'), (480, 196, '一の段', 'OpenCR'), (684, 158, '一の重', '電池と車輪')):
    b += [B(16, y, 868, h, '#f3eee3', '#e2dcd2', 10, 1), T(32, y+26, t, 15, SUB, w=700), T(32, y+46, u, 13, SUB)]
# 線
b += [W('M235 752V618', KIN), W('M350 612V752', MIDORI, False), W('M560 612V700H610V752', MIDORI, False),
      W('M330 520V420', KIN), W('M480 420V520', AO),
      W('M640 319H716', MIDORI), W('M791 300V152', MIDORI), W('M330 300V184', MIDORI), W('M500 300V216', MIDORI)]
# 箱: 電池, 車輪
b += [B(160, 752, 150, 62, '#3a3530', INK), B(182, 744, 26, 8, KIN, INK, 2), T(235, 780, '電池 LB-012', 15, '#fff', 'middle', 700), T(235, 802, '11.1 V', 14, '#f0d9a0', 'middle')]
for x, n in ((350, '左'), (610, '右')):
    b += [B(x-30, 752, 60, 62, '#4a5560', INK), T(x, 778, 'XL430', 13, '#fff', 'middle', 700), T(x, 800, f'ID {1 if n == "左" else 2}', 14, '#cfe3ef', 'middle', 700),
          C(x+66, 784, 27, '#2e2a27', INK), f'<g class="ro"><circle cx="{x+66}" cy="784" r="18" fill="none" stroke="#8d8378" stroke-width="4" stroke-dasharray="9 7"/></g>', T(x+102, 790, f'{n}の車輪', 14)]
# OpenCR
b += [B(150, 520, 460, 104, '#d9ead9', MIDORI, 10, 2), head(300, 556, 'OpenCR 1.0', 'モーターと電源の基板。傾きも測る'), B(206, 596, 58, 22, '#fff', SHU, 4), T(235, 612, '電池', 13, SHU, 'middle'), B(300, 596, 100, 22, '#fff', MIDORI, 4), T(350, 612, 'TTL 3ピン', 13, MIDORI, 'middle'), B(510, 596, 100-8, 22, '#fff', MIDORI, 4), T(556, 612, 'TTL 3ピン', 13, MIDORI, 'middle'),
      ]
b += [B(630, 530, 236, 84, '#fff', '#e2dcd2', 8, 1), T(646, 554, '電源スイッチは OpenCR の上', 14, w=600), T(646, 576, 'モーターの電気も、ラズパイの', 13, SUB), T(646, 596, '5V も、ここから配る', 13, SUB)]
# Pi
b += [B(200, 300, 440, 120, '#e3f0e0', '#3c8a4e', 10, 2), head(330, 352, 'Raspberry Pi 4', '頭脳。ROS 2 が動く'), T(330, 396, '道を考え、灯りと目を動かす', 13, SUB)]
b += [B(286, 400, 88, 20, '#fff', KIN, 4), T(330, 415, '5V のピン', 12.5, KIN, 'middle'), B(436, 400, 88, 20, '#fff', AO, 4), T(480, 415, 'USB', 12.5, AO, 'middle'),
      B(286, 300, 88, 20, '#fff', MIDORI, 4), T(330, 315, 'ピン 3 本', 12.5, MIDORI, 'middle'), B(450, 300, 100, 20, '#fff', MIDORI, 4), T(500, 315, 'CAMERA', 12.5, MIDORI, 'middle'), B(590, 309, 50, 20, '#fff', MIDORI, 4), T(615, 324, 'USB', 12.5, MIDORI, 'middle')]
# 上の機器
for k in range(6):
    b.append(C(268+k*25, 168, 8, '#ffc46b', '#8a6414', 1.4, f'class="pu" style="animation-delay:{k*.2}s"'))
b += [B(250, 154, 160, 28, 'none', LINE, 5), T(330, 112, 'LED テープ 10 個', 16, a='middle', w=700), T(330, 134, '提灯の灯り', 13, SUB, 'middle'), 
      B(464, 150, 72, 62, '#dfe7ee', LINE, 6), C(500, 181, 19, '#2e2a27', INK), C(500, 181, 8, '#5f9dc0', '#fff', 2, 'class="pu"'), T(500, 112, 'カメラ IMX219', 16, a='middle', w=700), T(500, 134, '線は 50 cm', 13, SUB, 'middle')]
b += [B(716, 292, 150, 50, '#dfe7ee', LINE, 8), T(791, 313, 'USB2LDS', 14, a='middle', w=700), T(791, 332, 'LiDAR の変換基板', 12, SUB, 'middle'), B(746, 124, 90, 32, '#4a5560', INK, 6), C(791, 140, 11, '#2e2a27', '#cfe3ef', 2), '<g class="ro"><path d="M791 140h9" stroke="#ffb45a" stroke-width="3"/><path d="M791 140h-9" stroke="#2e2a27" stroke-width="3"/></g>', T(791, 112, 'LiDAR LDS-03', 16, a='middle', w=700)]
b += [B(716, 352, 150, 62, '#fff', LINE, 8, 1.4, 'stroke-dasharray="6 5"'), T(791, 377, 'USB スピーカー', 14, a='middle', w=600), T(791, 399, 'スピーカーあり版だけ', 12, SUB, 'middle'), '<path d="M640 383H716" fill="none" stroke="#6b6259" stroke-width="3" stroke-dasharray="6 6"/>']
b += [tag(330, 470, '5V(最大 4A)', KIN), tag(506, 470, '命令 ⇄ 車輪と傾き', AO), tag(235, 690, '11.1 V', KIN), tag(405, 690, '電気と命令', MIDORI), tag(330, 242, '5V・GND・信号', MIDORI), tag(500, 242, '平たい線 15 本', MIDORI), tag(791, 242, '約 35 cm の線', MIDORI)]
save('zentai', 900, 858, '電池、OpenCR、ラズパイ、モーター、LiDAR、カメラ、LED のつながり', b)

# ---- 2. OpenCR の端子 (公式の端子図の並び)
b = [T(30, 40, 'OpenCR: 使うのは 4 種類の差し口', 21, w=700), T(30, 64, '部品の面を上、電源スイッチを左にして見た図', 14, SUB), B(250, 90, 400, 330, '#2f6f86', INK, 12, 2), T(470, 245, 'OpenCR', 30, '#fff', 'middle', 700), T(470, 272, '1.0', 16, '#cfe3ef', 'middle')]
g = lambda y, s: B(236, y, 44, 34, '#cfc8bb', '#8d8378', 4)+T(290, y+22, s, 12.5, '#cfe3ef')
b += [g(110, '3.3V'), B(236, 152, 44, 36, '#fff', KIN, 4, 3), T(290, 175, '5V', 14, '#ffe2a0', w=700), g(196, '12V'), B(214, 240, 62, 44, '#c8324a', SHU, 4, 3), B(200, 254, 22, 14, '#26241f', INK, 3), g(294, '電源の出口'), B(214, 336, 62, 36, '#26241f', INK, 4), T(290, 359, 'AC アダプター', 12.5, '#cfe3ef')]
b += [B(296, 394, 52, 40, '#c8324a', SHU, 4, 3), *[B(362+k*48, 396, 42, 36, '#fff' if k < 2 else '#cfc8bb', MIDORI if k < 2 else '#8d8378', 4, 3 if k < 2 else 1.5) for k in range(3)], *[B(510+k*44, 396, 38, 36, '#cfc8bb', '#8d8378', 4) for k in range(3)], T(572, 386, 'RS485', 12.5, '#cfe3ef', 'middle'), T(430, 386, 'TTL', 14, '#d4f0d8', 'middle', 700), B(624, 210, 42, 42, '#fff', AO, 4, 3), T(612, 236, 'USB', 14, '#d4ebf7', 'end', 700)]
b += [W('M236 170H176', KIN), T(166, 158, 'ラズパイへ 5V', 16, KIN, 'end', 700), T(166, 180, '上が GND、下が 5V', 13, SUB, 'end'), T(166, 256, '電源スイッチ', 16, SHU, 'end', 700), T(166, 278, '全部の電気の元', 13, SUB, 'end'),
      W('M666 231H726', AO), T(736, 220, 'ラズパイの USB へ', 16, AO, w=700), T(736, 242, 'micro-USB。L 型の', 13, SUB), T(736, 260, '変換で向きを変える', 13, SUB),
      W('M322 434V480H250', KIN, True), T(240, 476, '電池 LB-012 から', 16, SHU, 'end', 700), T(240, 498, '11.1 V。赤い端子', 13, SUB, 'end'),
      W('M383 432V530', MIDORI), W('M431 432V480H560V530', MIDORI), B(338, 532, 90, 44, '#4a5560', INK), T(383, 560, '左 ID 1', 15, '#fff', 'middle', 700), B(515, 532, 90, 44, '#4a5560', INK), T(560, 560, '右 ID 2', 15, '#fff', 'middle', 700), T(620, 520, 'モーター XL430', 16, MIDORI, w=700), T(620, 542, '3 ピン: GND・VDD・Data', 13, SUB), T(620, 562, 'どの TTL の口でもよい。', 13, SUB), T(620, 580, '左右は ID で見分ける', 13, SUB)]
b += [T(450, 618, '灰色の差し口は使いません。絵は略図です。つなぐ前に、基板の印字(+ と −)を見て確かめてください。', 14, SUB, 'middle')]
save('opencr', 900, 640, 'OpenCR の端子と、つなぐ相手', b)

# ---- 3. ラズパイのピンと差し口
b = [T(30, 40, 'ラズパイ 4: どの口に、何をつなぐか', 21, w=700), T(30, 64, 'USB の口を右にして、上から見た図', 14, SUB), B(60, 190, 640, 320, '#3c8a4e', INK, 14, 2), T(450, 380, 'Raspberry Pi 4', 26, '#fff', 'middle', 700)]
U = {2: (KIN, '5V'), 4: (SHU, '5V'), 6: (SHU, 'GND'), 9: (KIN, 'GND'), 19: (KIN, '信号')}
b.append(B(84, 200, 436, 52, '#26241f', INK, 5))
px = lambda n: 102+((n-1)//2)*21.1
py = lambda n: 214 if n % 2 == 0 else 238
for n in range(1, 41):
    c = U.get(n, ('#8d8378', ''))[0]
    b.append(C(round(px(n), 1), py(n), 9.6 if n in U else 7, '#fff' if n in U else '#cfc8bb', c, 3 if n in U else 1)+T(round(px(n), 1), py(n)+3.6, n, 10 if n in U else 7.5, c if n in U else '#5b544b', 'middle', 700 if n in U else 400))
b += [W('M123.1 204V140', SHU, True), W('M144.2 204V172H215V140', SHU), B(86, 88, 250, 52, '#fff', SHU), T(211, 109, 'OpenCR から 5V を受ける', 15, SHU, 'middle', 700), T(211, 130, '4 番 = 5V、6 番 = GND(線で確認)', 13, SUB, 'middle')]
b += [W('M102 204V160H56V560H130V590', KIN), W('M186.4 249V590', KIN), W('M291.9 249V570H243V590', KIN), B(96, 592, 200, 58, '#fff', KIN), T(196, 615, 'LED テープ', 16, KIN, 'middle', 700), T(196, 638, '5V=2、GND=9、信号=19', 13.5, INK, 'middle'), *[C(118+k*22, 668, 7, '#ffc46b', '#8a6414', 1.2, f'class="pu" style="animation-delay:{k*.2}s"') for k in range(8)]]
# 口
b += [B(640, 204, 78, 62, '#c5ccd6', INK, 4), T(679, 240, 'LAN', 13, a='middle')]
for y, t in ((286, 0), (390, 1)):
    b += [B(640, y, 78, 84, '#c5ccd6', INK, 4), B(662, y+12, 50, 24, '#fff', AO, 3, 2), B(662, y+48, 50, 24, '#fff', AO, 3, 2), T(630, y+48, 'USB', 13, '#fff', 'end', 600)]
b += [W('M716 310H770', AO), T(780, 303, 'OpenCR', 16, AO, w=700), T(780, 323, '/dev/ttyACM0', 12, SUB), W('M716 346H770', MIDORI), T(780, 349, 'LiDAR', 16, MIDORI, w=700), T(780, 369, '/dev/tb3_lidar', 12, SUB), T(736, 418, '残り 2 口は空き', 14, SUB), T(736, 438, 'スピーカーあり版は 1 口使う', 11.5, SUB), T(736, 462, '4 口の合計で約 1.2A まで', 11.5, SUB)]
b += [B(470, 462, 120, 26, '#26241f', INK, 4), T(530, 480, 'CAMERA', 13, '#fff', 'middle', 700), W('M530 490V590', MIDORI), B(440, 592, 180, 58, '#fff', MIDORI), T(530, 615, 'カメラ IMX219', 16, MIDORI, 'middle', 700), T(530, 638, '平たい線 15 本、50 cm', 13.5, INK, 'middle')]
b += [T(660, 610, 'DISPLAY の口は形が似ています。', 13, SUB), T(660, 630, '間違えないでください。', 13, SUB)]
b += [T(450, 712, '図のピン番号は、基板の端から数えた物理番号です。信号の 19 番は GPIO10(SPI の MOSI)にあたります。', 14, SUB, 'middle')]
save('raspi', 900, 734, 'ラズパイ 4 のピンと USB につなぐもの', b)

# ---- 4. LiDAR の道
b = [T(30, 40, 'LiDAR の信号が、地図になるまで', 21, w=700)]
S = [(40, 'LiDAR', 'LDS-03'), (252, 'USB2LDS', '変換基板'), (464, 'ラズパイ', 'USB の口'), (676, 'ROS 2', '/scan')]
b += [W('M200 150H252', MIDORI), W('M412 150H464', MIDORI), W('M624 150H676', AO)]
for x, t, u in S:
    b += [B(x, 84, 160, 132, '#fff', LINE, 10), T(x+80, 186, t, 17, a='middle', w=700), T(x+80, 206, u, 13, SUB, 'middle')]
b += [B(92, 100, 56, 52, '#4a5560', INK, 8), C(120, 126, 17, '#2e2a27', '#cfe3ef', 2), '<g class="ro"><path d="M120 126h15" stroke="#ffb45a" stroke-width="4"/><path d="M120 126h-15" stroke="#2e2a27" stroke-width="4"/></g>',
      B(292, 106, 80, 42, '#3c8a4e', INK, 4), B(364, 118, 20, 18, '#c5ccd6', INK, 2), B(308, 116, 22, 22, '#26241f', INK, 2), B(500, 100, 88, 54, '#3c8a4e', INK, 5), B(576, 110, 22, 14, '#c5ccd6', INK, 2), B(576, 130, 22, 14, '#c5ccd6', INK, 2)]
b += [f'<path d="M712 {152-d} q12 -{18+d} 24 -2 t24 -6 t24 4 t16 -8" fill="none" stroke="{AO}" stroke-width="3" class="pu"/>' for d in (0,)]
for x, l in ((120, ('回りながら光を出し、', '12 m 先までの距離を測る')), (332, ('細い信号(3.3V)を', 'USB に変える。5V も渡す')), (544, ('/dev/tb3_lidar という', '名前で見える')), (756, ('まわりの形になり、', 'Nav2 の地図作りへ進む'))):
    b += [T(x, 246+k*20, s, 13.5, INK, 'middle') for k, s in enumerate(l)]
b += [B(40, 292, 820, 62, '#fff', '#e2dcd2', 8, 1), T(60, 318, '電気は逆向きに流れます。', 15, KIN, w=700), T(244, 318, 'ラズパイの USB の 5V が、変換基板を通って LiDAR を回します(0.24〜0.32A)。', 14), T(60, 341, 'LiDAR からラズパイのピンへ直接つなぐ線は、ありません。', 14, SUB)]
save('lidar', 900, 374, 'LiDAR から変換基板、USB、ROS 2 までの道', b)
