#!/usr/bin/env python3
"""docs/_pages/*.html と hardware/parts.json から、説明サイト (docs/*.html) と hardware/README.md を作る。
   python3 tools/build_docs.py        追加のライブラリは不要"""
import csv, html, json, pathlib

R = pathlib.Path(__file__).resolve().parent.parent
REPO = 'https://github.com/ATSU3/himori'
PAGES = [('index', 'はじめに', ''), ('parts', '部品', 'wide'), ('bom', 'BOM', ''), ('print', '印刷', ''), ('assembly', '組み立て', ''), ('speaker', 'スピーカーあり版', ''), ('densou', '電装', ''), ('wiring', '配線と注意点', ''), ('robot', 'ロボットモデル', ''), ('ros2', 'ROS 2', ''), ('remote', '遠隔操作', ''), ('orchestration', '協調と襖(構想)', ''), ('about', 'ライセンス', ''), ('fusuma', '襖を開ける装置', '')]
UNDER = {'fusuma': 'orchestration', 'speaker': 'parts'}      # 上の一覧には出さず、親のページから進む
parts = json.loads((R/'hardware/parts.json').read_text())
COUNT = sum(p['qty'] for g in parts[1:] if not g.get('option') for p in g['parts'])      # 標準版の個数 (試しは除く)
bom = json.loads((R/'hardware/bom.json').read_text())
e = html.escape


def cards():
    o = []
    for g in parts:
        o.append(f'<h2 id="{g["dir"]}">{e(g["ja"])}</h2>' + ('<p>標準のスピーカーなし版には要りません。USB スピーカーを入れるときだけ、標準の部品と差し替えます。<a href="speaker.html#swap">差し替え表</a></p>' if g.get('option') else '') + '\n<div class="parts">')
        for p in g['parts']:
            f = f'../hardware/stl/{g["dir"]}/{p["id"]}.stl'; s = ' × '.join(map(str, p['size']))
            o.append(f'<article class="part"><img loading="lazy" src="images/parts/{p["id"]}.png" alt="" width="320" height="260"><h3>{e(p["ja"])}</h3><p>{e(p["note"])}</p>'
                     + (f'<p>外す部品: {e(p["replaces"])}</p>' if 'replaces' in p else '')+f'<p class="q">{g["color"]}で {p["qty"]} 個、{s} mm</p><div class="do"><button type="button" data-stl="{f}" data-gold="{int(g["color"] == "金")}" data-name="{e(p["ja"])}">回して見る</button><a href="{f}" download aria-label="{e(p["ja"])}のSTLを保存">STL</a></div></article>')
        o.append('</div>')
    return '\n'.join(o)


def bom_html():
    o = []
    for g in bom:
        o.append(f'<h2 id="{g["id"]}">{e(g["title"])}</h2>' + (f'<p>{e(g["lead"])}</p>' if g['lead'] else '') + '<div class="scroll"><table class="bom"><thead><tr><th>もの</th><th>数</th><th>補足</th><th>買える場所</th></tr></thead><tbody>')
        for p in g['items']:
            ln = '<br>'.join(f'<a href="{e(l["url"])}">{e(l["label"])}</a>' for l in p['links']) or '—'
            o.append(f'<tr><td><strong>{e(p["name"])}</strong></td><td>{e(p["qty"])}</td><td>{e(p["note"])}</td><td>{ln}</td></tr>')
        o.append('</tbody></table></div>')
    o.append(f'<h2 id="printed">印刷する部品: スピーカーなし版(標準)</h2><p>合計 {COUNT} 個と、最初に刷る試し 1 個です。すべて <a href="parts.html">部品のページ</a>から保存できます。</p><div class="scroll"><table class="bom"><thead><tr><th>部品</th><th>数</th><th>色</th><th>データ</th></tr></thead><tbody>')
    row = lambda g, p, x='': f'<tr><td>{e(p["ja"])}</td>{x}<td>{p["qty"]}</td><td>{g["color"]}</td><td><a href="../hardware/stl/{g["dir"]}/{p["id"]}.stl" download>{p["id"]}.stl</a></td></tr>'
    o += [row(g, p) for g in parts if not g.get('option') for p in g['parts']]
    o.append('</tbody></table></div><h2 id="printed-speaker">オプション: スピーカーあり版で差し替える部品</h2><p>USB スピーカーを入れるときだけ使います。上の表の部品を外し、代わりにこの 6 個を入れます。<a href="speaker.html">スピーカーあり版のページ</a></p><div class="scroll"><table class="bom"><thead><tr><th>入れる部品</th><th>外す部品</th><th>数</th><th>色</th><th>データ</th></tr></thead><tbody>')
    o += [row(g, p, f'<td>{e(p["replaces"])}</td>') for g in parts if g.get('option') for p in g['parts']]
    return '\n'.join(o) + '</tbody></table></div>'


FUSUMA = [('f1_motor_mount', 'モーターの台', '110 × 38 × 48', 'モーターを鴨居の手前に持つ'), ('f2_motor_pulley', 'モーターのプーリー', '直径 27 × 9', 'GT2 の 40 歯。ベルトを回す'), ('f3_idler_mount', '反対側の台', '76 × 38 × 8', '長穴で 12 mm 動かし、ベルトを張る'),
          ('f4_idler_pulley', '反対側のプーリー', '直径 27 × 10', '軸受 2 個で軽く回る'), ('f5_carriage', '動く台', '60 × 26 × 37', 'ベルトと一緒に動き、磁石で襖を引く'), ('f6_belt_jaw', 'ベルトの押さえ', '60 × 9 × 5', 'ベルトの両端をはさむ'), ('f7_fusuma_magnet_plate', '襖側の板', '60 × 20 × 7', '襖の木枠に貼る。磁石が入る')]


def fusuma_parts():
    return '\n'.join(f'<tr><td><a href="../hardware/fusuma/stl/{f}.stl" download>{ja}</a></td><td>{s}</td><td>{note}</td></tr>' for f, ja, s, note in FUSUMA)


def cut():
    """装置の横からの断面 (make_fusuma.py の寸法)。左が部屋の奥、右が手前"""
    X, Y = lambda y: 285+y*3.6, lambda z: 175-z*3.6
    b = lambda y0, y1, z0, z1, c, x='': f'<rect x="{X(y0):.1f}" y="{Y(z1):.1f}" width="{(y1-y0)*3.6:.1f}" height="{(z1-z0)*3.6:.1f}" fill="{c}" stroke="#2b2622" {x}/>'
    pl = lambda q, c: '<path d="M'+'L'.join(f'{X(y):.1f} {Y(z):.1f}' for y, z in q)+f'Z" fill="{c}" stroke="#2b2622"/>'
    t = lambda y, z, s, a='start', c='#2b2622': f'<text x="{X(y):.0f}" y="{Y(z):.0f}" text-anchor="{a}" fill="{c}">{s}</text>'
    ln = lambda *q: '<path d="M'+'L'.join(f'{X(y):.1f} {Y(z):.1f}' for y, z in q)+'" fill="none" stroke="#b8331b" stroke-width="2"/>'
    o = [b(-45, 0, 0, 38, '#c79a68'), b(-38, -15, -40, -1, '#f3ead2'), b(0, 4, 0, 38, '#55555c'), b(4, 48, 0, 5, '#55555c'), b(20, 54, 5, 33.5, '#9aa0a8'), b(8.6, 18, 5.6, 32.9, '#d9a441'),
         pl([(4.6, 13), (8.5, 13), (8.5, 6), (18, 6), (18, -2), (8.5, -11.5), (8.5, -24), (-7.7, -24), (-7.7, -4), (4.6, -4)], '#77777f'), b(-15, -8, -24, -4, '#d9a441'), b(-13.6, -8.6, -19, -9, '#e9e9ee'), b(-7.1, -2.1, -19, -9, '#e9e9ee'), b(10.3, 16.3, 5.9, 7.3, '#c0432b')]
    o += [t(-43, 30, '鴨居'), t(-36, -33, '襖'), t(37, 17, 'モーター', 'middle'), t(22, -8, '動く台'), ln((21, -7), (14, -4)), t(12, -30, '磁石'), ln((11, -28), (-3, -16)), t(58, 12, '台'), ln((57, 13), (47, 3)), t(58, 34, 'プーリーとベルト'), ln((57, 35), (14, 35), (14, 31))]
    o += [ln((-50, 0), (-50, 38)), ln((-52, 0), (-48, 0)), ln((-52, 38), (-48, 38)), t(-53, 17, '鴨居の高さ', 'end', '#b8331b'), ln((-15, -36), (0, -36)), ln((-15, -38), (-15, -34)), ln((0, -38), (0, 0)), t(3, -38, '奥行き', 'start', '#b8331b')]
    return ''.join(o)


CUT = cut()

for name, title, cls in PAGES:
    body = (R/f'docs/_pages/{name}.html').read_text().replace('{{PARTS}}', cards()).replace('{{BOM}}', bom_html()).replace('{{FPARTS}}', fusuma_parts()).replace('{{CUT}}', CUT).replace('{{REPO}}', REPO)
    hero, _, main = body.rpartition('<!--main-->')
    nav = ''.join(f'<a href="{n}.html"{" aria-current=page" if n == UNDER.get(name, name) else ""}>{t}</a>' for n, t, _ in PAGES[1:] if n not in UNDER)
    full = '灯守 HIMORI' if name == 'index' else f'{title} | 灯守 HIMORI'
    (R/f'docs/{name}.html').write_text(f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{full}</title>
<meta name="description" content="金沢の意匠をまとった提灯の移動ロボット「灯守 HIMORI」の部品と作り方">
<link rel="icon" href="assets/icon.svg"><link rel="stylesheet" href="assets/style.css"></head><body>
<header class="top"><div><a class="brand" href="index.html">灯守 HIMORI</a>{nav}<a href="{REPO}">GitHub</a></div></header>
{hero}<main{f' class="{cls}"' if cls else ''}>
{main.strip()}
</main>
<footer><div>© 2026 ATSU3。ハードウェアは CERN-OHL-S-2.0、ソフトウェアは Apache-2.0。TurtleBot3 は ROBOTIS の製品で、このプロジェクトは同社の公式のものではありません。</div></footer>
</body></html>
''')

t = ['# 印刷する部品 / Printable parts', '', '<!-- tools/build_docs.py が parts.json から作る -->', '単位は mm。印刷する向きに置いてあります。印刷の順番と設定は [印刷のページ](https://atsu3.github.io/himori/docs/print.html) を見てください。', '',
     '*Units are millimetres. Parts are already in print orientation.*']
for g in parts:
    t += [f'\n## {g["ja"]} / {g["en"]}\n'] + (['標準のスピーカーなし版には要りません。USB スピーカーを入れるときだけ、標準の部品と差し替えます。[差し替え表](https://atsu3.github.io/himori/docs/speaker.html#swap)\n'] if g.get('option') else []) + [ '| 絵 | 部品 | Part | 個数 | 大きさ (mm) | STL |', '|---|---|---|---|---|---|']
    t += [f'| <img src="../docs/images/parts/{p["id"]}.png" width="110" alt="{p["ja"]}"> | **{p["ja"]}**<br>{p["note"]}{"<br>外す部品: "+p["replaces"] if "replaces" in p else ""} | {p["en"]} | {p["qty"]} | {" × ".join(map(str, p["size"]))} | [{p["id"]}.stl](stl/{g["dir"]}/{p["id"]}.stl) |' for p in g['parts']]
(R/'hardware/README.md').write_text('\n'.join(t)+'\n')
b = ['# 部品表(BOM)', '', '<!-- tools/build_docs.py が bom.json から作る -->', '灯守 HIMORI を 1 台作るのに必要な市販の部品です。頭脳には **Raspberry Pi 4** を使っています。価格は 2026-12-31 に見た税込の値段です。買う前に、型番、長さ、在庫を商品ページで確かめてください。印刷する部品は [部品の一覧](README.md) にあります。']
rows = [['分類', 'もの', '数', '補足', '購入先', 'URL']]
for g in bom:
    b += ['', f'## {g["title"]}', ''] + ([g['lead'], ''] if g['lead'] else []) + ['| もの | 数 | 補足 | 買える場所 |', '|---|---|---|---|']
    for p in g['items']:
        b.append(f'| **{p["name"]}** | {p["qty"]} | {p["note"]} | ' + ('<br>'.join(f'[{l["label"]}]({l["url"]})' for l in p['links']) or '—') + ' |')
        rows += [[g['title'], p['name'], p['qty'], p['note'], l['label'], l['url']] for l in p['links'] or [dict(label='', url='')]]
for g in parts:
    rows += [[f'{"オプション(スピーカーあり版) " if g.get("option") else ""}印刷する部品 {g["color"]}', p['ja'], p['qty'], p['note'] + (f'。外す部品: {p["replaces"]}' if 'replaces' in p else ''), 'STL', f'{REPO}/blob/main/hardware/stl/{g["dir"]}/{p["id"]}.stl'] for p in g['parts']]
(R/'hardware/BOM.md').write_text('\n'.join(b)+'\n')
with open(R/'hardware/BOM.csv', 'w', encoding='utf-8-sig', newline='') as f:      # Excel で文字化けしないよう BOM 付き
    csv.writer(f).writerows(rows)
print(len(PAGES), 'ページ', sum(len(g['parts']) for g in parts), '部品')
