<p align="center"><img src="docs/images/makie/header.jpg" width="100%" alt="蒔絵風の絵。黒漆に金の雲と流水、灯りのともった提灯ロボット灯守"></p>

# 灯守 HIMORI

<p align="center"><img src="docs/images/front.jpg" width="48%" alt="灯守 HIMORI の完成イメージ"> <img src="docs/images/lit.jpg" width="48%" alt="灯りをつけた完成イメージ"></p>

<p align="center"><a href="https://atsu3.github.io/himori/docs/video/gattai.mp4"><img src="docs/video/gattai.webp" width="100%" alt="金粉の舞う畳の部屋で、部品が集まって灯守 HIMORI に合体する CG 動画"></a><br>部品が合体して、灯りがともるまで(CG)。<a href="https://atsu3.github.io/himori/docs/video/gattai.mp4">音つきの動画を見る(20 秒)</a></p>

金沢の意匠をまとった、提灯の移動ロボットです。TurtleBot3 Burger のモーター、基板、LiDAR、電池を、3D プリントの重箱と紙の提灯で包みます。

**[説明サイトを見る](https://atsu3.github.io/himori/)** ・ [English](README.en.md)

> [!WARNING]
> **試作中です。** 部品を順番に印刷して確かめている途中で、全体を組み立てた実機はまだありません。上の絵と動画は完成イメージ(CG)です。

- 大きさ 193 × 185 × 426 mm、質量は約 1.45 kg の見込み
- 印刷した部品どうしは、ねじなしで「パチッ」とはまる
- 黒と金の 2 色。全部の部品が 180 mm 角の造形範囲に入る

<p align="center"><img src="docs/images/makie/divider.png" width="100%" alt=""></p>

## 2 つの版
| | スピーカーなし版(標準) | スピーカーあり版(オプション) |
|---|---|---|
| 鳴き声 | なし | あり(自作の 4 声) |
| 印刷する部品 | 47 個 | 47 個。そのうち 6 個が専用の部品 |
| 買い足す物 | なし | USB スピーカー(ADA-3369) |
| データ | `hardware/stl/` の 1 〜 4 | 1 〜 4 のうち 6 個を、`5_speaker_black` と `6_speaker_gold` に替える |
| ROS 2 の起動 | そのまま | `speaker:=true` を付ける |

迷ったら標準のスピーカーなし版を作ってください。[スピーカーあり版](https://atsu3.github.io/himori/docs/speaker.html)は CAD で確かめた段階で、印刷と本物のスピーカーでの確認はまだです。

<p align="center"><img src="docs/images/makie/divider.png" width="100%" alt=""></p>

## はじめかた
| したいこと | 見る場所 |
|---|---|
| 部品を印刷する | [はめ合いの試し](hardware/stl/0_fit_test/00_fit_test.stl)を先に印刷し、[印刷のページ](https://atsu3.github.io/himori/docs/print.html)へ |
| 部品を選ぶ | [hardware/](hardware/README.md) に絵つきの一覧 |
| 市販の部品をそろえる | [部品表(BOM)](hardware/BOM.md)に数と購入先。頭脳は Raspberry Pi 4 |
| 組み立てる | [組み立てのページ](https://atsu3.github.io/himori/docs/assembly.html) |
| 電装のつながりを見る | [電装のページ](https://atsu3.github.io/himori/docs/densou.html)に全体図、ピン番号、USB の図 |
| 配線する | [配線と注意点のページ](https://atsu3.github.io/himori/docs/wiring.html) |
| シミュレーションで走らせる | [ROS 2 のページ](https://atsu3.github.io/himori/docs/ros2.html) |
| スマホから動かす | [遠隔操作](https://atsu3.github.io/himori/docs/remote.html)。操作画面は [himori-saihai](https://github.com/ATSU3/himori-saihai)(Home Assistant と Tailscale を使う) |
| 鳴き声を付ける(オプション) | [スピーカーあり版の差し替え表](https://atsu3.github.io/himori/docs/speaker.html#swap) |
| この先の構想 | [協調と襖](https://atsu3.github.io/himori/docs/orchestration.html)。Open-RMF で 2 台と自動の襖を動かす案と、シミュレーションの結果(本物は未製作) |
| 強化学習の実験を見る | [rl/](rl/README.md)。柱をよける動きと、畳の縁・敷居を越える動き(シミュレーションのみ) |

<p align="center"><img src="docs/images/makie/divider.png" width="100%" alt=""></p>

## 電装のつながり
OpenCR が電気を配ってモーターを回し、ラズパイが見て考えて灯りをつけます。2 枚の基板は、5V の線と USB の線でつながります。

<p align="center"><img src="docs/images/guide/densou_zentai.svg" width="90%" alt="電池から OpenCR へ 11.1V、OpenCR からモーターとラズパイへ。ラズパイに LED、カメラ、LiDAR がつながる"></p>

| つなぐもの | つなぐ場所 |
|---|---|
| 電池 11.1V | OpenCR の電池端子 |
| 左右のモーター(ID 1、ID 2) | OpenCR の TTL(3 ピン) |
| ラズパイの電源 | OpenCR の 5V 出口 → ラズパイの 4 番(5V)・6 番(GND)。番号は付属の線で確かめる |
| OpenCR との通信 | USB。`/dev/ttyACM0` |
| LiDAR | USB2LDS 基板 → ラズパイの USB。`/dev/tb3_lidar` |
| カメラ | ラズパイの CAMERA 端子 |
| LED テープ | ラズパイの 2 番(5V)・9 番(GND)・19 番(信号、GPIO10) |

<p align="center"><img src="docs/images/guide/densou_raspi.svg" width="90%" alt="ラズパイのピンと USB に何をつなぐか"></p>

OpenCR の差し口と、LiDAR の道の図は [電装のページ](https://atsu3.github.io/himori/docs/densou.html) にあります。

<p align="center"><img src="docs/images/makie/divider.png" width="100%" alt=""></p>

## 作る前に知っておくこと
詳しい手順は [配線と注意点のページ](https://atsu3.github.io/himori/docs/wiring.html) にあります。**つなぐ前に電池を外してください。** 長さは図面からの見積りで、灯りの配線は実物では未確認です。

### LED の灯り
5V の LED テープ(M5Stack SK6812 など)を、Grove 4 ピン → メスのジャンパー線でラズパイに直接つなぎます。はんだ付けは要りません。

<p align="center"><img src="docs/images/guide/led_connect.svg" width="80%" alt="コネクタ側の LED 10 個を残して切り、ジャンパー線で 5V を 2 番、GND を 9 番、信号を 19 番のピンへ"></p>

線の色ではなく、テープの「5V・GND・DIN」の文字からたどってください。5V を隣のピンに挿すと、ラズパイが壊れるおそれがあります。

<p align="center"><img src="docs/images/guide/led_pins.svg" width="80%" alt="ラズパイのピンの位置"></p>
<p align="center"><img src="docs/images/guide/led_wrap.svg" width="80%" alt="支柱 下にテープを 2 周巻き、線を横の穴から中へ通す"></p>

### カメラのケーブルは 50 cm
付属に多い 15 cm では届きません。ラズパイ 4 用の、両端とも 15 ピンのものを使います。

<p align="center"><img src="docs/images/guide/camera_cable.svg" width="80%" alt="カメラからラズパイまで約 33 cm なので、50 cm のケーブルを使う"></p>

### 提灯の正面に穴を開ける
カメラを付ける前に、提灯だけを机に置いて切ります。大きさは横 46 mm、縦 20 mm で、骨は切りません。切り口は、あとから付ける「目の輪」で隠れます。

<p align="center"><img src="docs/images/guide/lantern_hole.svg" width="80%" alt="印を付け、内側に厚紙を当てて上下をカッター、左右を小さなはさみで切り、角を補強して目の輪で隠す"></p>

### 梅の花はパチッとはめる
花弁 5 枚は、裏の柱を目の輪の穴に合わせて押すと留まります。接着剤は使いません。[詳しい付け方](https://atsu3.github.io/himori/docs/wiring.html#flower)

<p align="center"><img src="docs/images/guide/flower_snap.svg" width="80%" alt="花弁の柱を輪の穴に合わせて押すと、爪がかかって留まる"></p>

### そのほかの注意
| 注意 | 理由 |
|---|---|
| 低い物を片付けてから走らせる | LiDAR は高さ約 42 cm にあり、[座卓・座布団・敷居が見えない](docs/images/guide/lidar_blind.svg) |
| 灯りは LED だけにする | 提灯は紙なので、火や白熱電球は使えない |
| LiDAR の変換基板は絶縁して留める | [後ろ側の棚](docs/images/guide/lidar_board.svg)に置く。USB のプラグは短いものか L 字型 |
| 最初は車輪を浮かせて試す | 重心が高め。急停止と坂を避ける |
| 重い処理をするならラズパイを冷やす | 重箱の中は熱がこもりやすい |

<p align="center"><img src="docs/images/makie/divider.png" width="100%" alt=""></p>

## 構成
```
hardware/            印刷する部品
  stl/               STL。色と場所ごとに 7 つのフォルダ(5 と 6 はオプションのスピーカーあり版)
  3mf/               Bambu Lab A1 mini 用のデータ
  parts.json         部品の名前、個数、大きさ
  BOM.md / BOM.csv   市販の部品と購入先(元のデータは bom.json)
ros2/                ROS 2 Jazzy のパッケージ
  himori_description URDF / xacro とメッシュ
  himori_bringup     実機、Gazebo、Nav2 の起動、灯りと鳴き声の制御、声の wav
  test/              シミュレーションの検査
rl/                  強化学習の実験 (Isaac Lab)。作るのには不要
docs/                説明サイト (GitHub Pages)
tools/               サイト、メッシュ、URDF、鳴き声を作る道具
```
部品の表と説明サイトは `python3 tools/build_docs.py` で作り直せます。直すのは `docs/_pages/`、`hardware/parts.json`、`hardware/bom.json` です。

<p align="center"><img src="docs/images/makie/divider.png" width="100%" alt=""></p>

## ライセンス
Copyright © 2026 ATSU3

| 対象 | ライセンス |
|---|---|
| `hardware/`、`docs/`、`ros2/himori_description/meshes/` | [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt) |
| `ros2/`(メッシュ以外)、`rl/`、`tools/` | [Apache-2.0](LICENSES/Apache-2.0.txt) |
| `docs/assets/vendor/`(three.js) | [MIT](docs/assets/vendor/three.LICENSE.txt) |

「灯守 HIMORI」の名前を自分の商品名として使う許可は含みません。改良版には別の名前を付けてください。

This source describes Open Hardware and is licensed under the CERN-OHL-S v2. You may redistribute and modify this source and make products using it under the terms of the CERN-OHL-S v2 (https://ohwr.org/cern_ohl_s_v2.txt). This source is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. Please see the CERN-OHL-S v2 for applicable conditions. Source location: https://github.com/ATSU3/himori

TurtleBot3 は ROBOTIS の製品です。このプロジェクトは同社の公式のものではありません。Nav2 の設定は turtlebot3_navigation2(Apache-2.0)を元にしています。

<p align="center"><img src="docs/images/makie/footer.jpg" width="100%" alt=""></p>
