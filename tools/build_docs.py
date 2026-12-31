#!/usr/bin/env python3
"""docs/_pages/*.html と hardware/parts.json から、説明サイト (docs/*.html) と hardware/README.md を作る。
   python3 tools/build_docs.py        追加のライブラリは不要"""
import csv, html, json, pathlib

R = pathlib.Path(__file__).resolve().parent.parent
REPO = 'https://github.com/ATSU3/himori'
PAGES = [('index', 'はじめに', ''), ('parts', '部品', 'wide'), ('bom', 'BOM', ''), ('print', '印刷', ''), ('assembly', '組み立て', ''), ('wiring', '配線と注意点', ''), ('robot', 'ロボットモデル', ''), ('ros2', 'ROS 2', ''), ('remote', '遠隔操作', ''), ('orchestration', '協調と襖(構想)', ''), ('about', 'ライセンス', '')]
parts = json.loads((R/'hardware/parts.json').read_text())
bom = json.loads((R/'hardware/bom.json').read_text())
e = html.escape


def cards():
    o = []
    for g in parts:
        o.append(f'<h2 id="{g["dir"]}">{e(g["ja"])}</h2>\n<div class="parts">')
        for p in g['parts']:
            f = f'../hardware/stl/{g["dir"]}/{p["id"]}.stl'; s = ' × '.join(map(str, p['size']))
            o.append(f'<article class="part"><img loading="lazy" src="images/parts/{p["id"]}.png" alt="" width="320" height="260"><h3>{e(p["ja"])}</h3><p>{e(p["note"])}</p>'
                     f'<p class="q">{g["color"]}で {p["qty"]} 個、{s} mm</p><div class="do"><button type="button" data-stl="{f}" data-gold="{int(g["color"] == "金")}" data-name="{e(p["ja"])}">回して見る</button><a href="{f}" download aria-label="{e(p["ja"])}のSTLを保存">STL</a></div></article>')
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
    o.append('<h2 id="printed">印刷する部品</h2><p>合計 47 個と、最初に刷る試し 1 個です。すべて <a href="parts.html">部品のページ</a>から保存できます。</p><div class="scroll"><table class="bom"><thead><tr><th>部品</th><th>数</th><th>色</th><th>データ</th></tr></thead><tbody>')
    for g in parts:
        for p in g['parts']:
            o.append(f'<tr><td>{e(p["ja"])}</td><td>{p["qty"]}</td><td>{g["color"]}</td><td><a href="../hardware/stl/{g["dir"]}/{p["id"]}.stl" download>{p["id"]}.stl</a></td></tr>')
    return '\n'.join(o) + '</tbody></table></div>'


for name, title, cls in PAGES:
    body = (R/f'docs/_pages/{name}.html').read_text().replace('{{PARTS}}', cards()).replace('{{BOM}}', bom_html()).replace('{{REPO}}', REPO)
    hero, _, main = body.rpartition('<!--main-->')
    nav = ''.join(f'<a href="{n}.html"{" aria-current=page" if n == name else ""}>{t}</a>' for n, t, _ in PAGES[1:])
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
    t += [f'\n## {g["ja"]} / {g["en"]}\n', '| 絵 | 部品 | Part | 個数 | 大きさ (mm) | STL |', '|---|---|---|---|---|---|']
    t += [f'| <img src="../docs/images/parts/{p["id"]}.png" width="110" alt="{p["ja"]}"> | **{p["ja"]}**<br>{p["note"]} | {p["en"]} | {p["qty"]} | {" × ".join(map(str, p["size"]))} | [{p["id"]}.stl](stl/{g["dir"]}/{p["id"]}.stl) |' for p in g['parts']]
(R/'hardware/README.md').write_text('\n'.join(t)+'\n')
b = ['# 部品表(BOM)', '', '<!-- tools/build_docs.py が bom.json から作る -->', '灯守 HIMORI を 1 台作るのに必要な市販の部品です。頭脳には **Raspberry Pi 4** を使っています。価格は 2026-12-31 に見た税込の値段です。買う前に、型番、長さ、在庫を商品ページで確かめてください。印刷する部品は [部品の一覧](README.md) にあります。']
rows = [['分類', 'もの', '数', '補足', '購入先', 'URL']]
for g in bom:
    b += ['', f'## {g["title"]}', ''] + ([g['lead'], ''] if g['lead'] else []) + ['| もの | 数 | 補足 | 買える場所 |', '|---|---|---|---|']
    for p in g['items']:
        b.append(f'| **{p["name"]}** | {p["qty"]} | {p["note"]} | ' + ('<br>'.join(f'[{l["label"]}]({l["url"]})' for l in p['links']) or '—') + ' |')
        rows += [[g['title'], p['name'], p['qty'], p['note'], l['label'], l['url']] for l in p['links'] or [dict(label='', url='')]]
for g in parts:
    rows += [[f'印刷する部品 {g["color"]}', p['ja'], p['qty'], p['note'], 'STL', f'{REPO}/blob/main/hardware/stl/{g["dir"]}/{p["id"]}.stl'] for p in g['parts']]
(R/'hardware/BOM.md').write_text('\n'.join(b)+'\n')
with open(R/'hardware/BOM.csv', 'w', encoding='utf-8-sig', newline='') as f:      # Excel で文字化けしないよう BOM 付き
    csv.writer(f).writerows(rows)
print(len(PAGES), 'ページ', sum(len(g['parts']) for g in parts), '部品')
