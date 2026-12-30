# 灯守 HIMORI

<p align="center"><img src="docs/images/front.jpg" width="48%" alt="灯守 HIMORI の完成イメージ"> <img src="docs/images/lit.jpg" width="48%" alt="灯りをつけた完成イメージ"></p>

金沢の意匠をまとった、提灯の移動ロボットです。TurtleBot3 Burger のモーター、基板、LiDAR、電池を、3D プリントの重箱と紙の提灯で包みます。

**[説明サイトを見る](https://atsu3.github.io/himori/)** ・ [English](README.en.md)

> [!WARNING]
> **試作中です。** 部品を順番に印刷して確かめている途中で、全体を組み立てた実機はまだありません。上の絵は完成イメージ(CG)です。

- 大きさ 192 × 185 × 426 mm、質量は約 1.45 kg の見込み
- 印刷した部品どうしは、ねじなしで「パチッ」とはまる
- 黒と金の 2 色。全部の部品が 180 mm 角の造形範囲に入る

## はじめかた
| したいこと | 見る場所 |
|---|---|
| 部品を印刷する | [はめ合いの試し](hardware/stl/0_fit_test/00_fit_test.stl)を先に印刷し、[印刷のページ](https://atsu3.github.io/himori/docs/print.html)へ |
| 部品を選ぶ | [hardware/](hardware/README.md) に絵つきの一覧 |
| 組み立てる | [組み立てのページ](https://atsu3.github.io/himori/docs/assembly.html) |
| シミュレーションで走らせる | [ROS 2 のページ](https://atsu3.github.io/himori/docs/ros2.html) |

## 構成
```
hardware/            印刷する部品
  stl/               STL。色と場所ごとに 5 つのフォルダ
  3mf/               Bambu Lab A1 mini 用のデータ
  parts.json         部品の名前、個数、大きさ
ros2/                ROS 2 Jazzy のパッケージ
  himori_description URDF / xacro とメッシュ
  himori_bringup     実機、Gazebo、Nav2 の起動と、灯りの制御
  test/              シミュレーションの検査
docs/                説明サイト (GitHub Pages)
tools/               サイトとメッシュを作る道具
```
部品の表と説明サイトは `python3 tools/build_docs.py` で作り直せます。直すのは `docs/_pages/` と `hardware/parts.json` です。

## ライセンス
Copyright © 2026 ATSU3

| 対象 | ライセンス |
|---|---|
| `hardware/`、`docs/`、`ros2/himori_description/meshes/` | [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt) |
| `ros2/`(メッシュ以外)、`tools/` | [Apache-2.0](LICENSES/Apache-2.0.txt) |
| `docs/assets/vendor/`(three.js) | [MIT](docs/assets/vendor/three.LICENSE.txt) |

「灯守 HIMORI」の名前を自分の商品名として使う許可は含みません。改良版には別の名前を付けてください。

This source describes Open Hardware and is licensed under the CERN-OHL-S v2. You may redistribute and modify this source and make products using it under the terms of the CERN-OHL-S v2 (https://ohwr.org/cern_ohl_s_v2.txt). This source is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. Please see the CERN-OHL-S v2 for applicable conditions. Source location: https://github.com/ATSU3/himori

TurtleBot3 は ROBOTIS の製品です。このプロジェクトは同社の公式のものではありません。Nav2 の設定は turtlebot3_navigation2(Apache-2.0)を元にしています。
