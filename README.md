# 加賀提灯ロボット / Kaga Chochin Robot

<p align="center"><img src="images/front.jpg" width="49%" alt="加賀提灯ロボットの完成イメージ"> <img src="images/lit.jpg" width="49%" alt="灯りをつけた完成イメージ"></p>

金沢の意匠をまとった、提灯の自律移動ロボットです。TurtleBot3 Burger のモーター・基板・LiDAR・電池を使い、車体を 3D プリントの「重箱」に置き換えます。このリポジトリでは、その **3D プリント部品**を公開しています。

*A paper-lantern mobile robot with motifs from Kanazawa, Japan. It reuses the TurtleBot3 Burger electronics in a 3D-printed, snap-fit body. This repository contains the printable parts. See [English](#english).*

> [!WARNING]
> **試作中です。** 部品は順番に印刷しながら確かめている途中で、全体を組み立てた実機はまだありません。写真のように見える絵は完成イメージ(CG)です。

- 大きさ 192 × 185 × 426 mm、質量は約 1.45 kg の見込み
- 印刷した部品どうしは、ねじなしで「パチッ」とはまる(モーター・キャスター・カメラ・LiDAR はねじ留め)
- 黒と金の 2 色。1 つの部品は 1 色なので、多色印刷は不要
- 全部の部品が 180 mm 角の造形範囲(Bambu Lab A1 mini など)に入る

## 金沢の意匠
| 場所 | 元にしたもの |
|---|---|
| 目 | 梅鉢。カメラが花の芯で、金の花弁 5 枚が囲む |
| 頭 | 兼六園の雪吊り |
| 重箱の面 | 木虫籠(茶屋街の格子)、七宝、亀甲、花。差し替えできる |
| 背面 | 車箪笥の引き出し。電池が入る |

## 中身
| フォルダ | 内容 |
|---|---|
| [`stl/`](stl/) | 印刷する向きに置いた STL。単位は mm。名前の `_x3` は必要な個数 |
| [`3mf/`](3mf/) | Bambu Studio 用。A1 mini(0.4 mm ノズル)の板に並べ、設定も入れてある |
| [`images/`](images/) | 完成イメージと部品の絵 |

GitHub で STL の名前を押すと、その場で立体を回して見られます。

## 印刷のしかた
1. **最初に [はめ合いの試し](stl/0_fit_test/00_fit_test.stl) だけを印刷します。** 柱を 3 つの穴に差し、軽くパチッと入り、引いても簡単に抜けない穴を探します。穴の横の点が 1 つ = きつい、2 つ = 中間、3 つ = ゆるい。
2. **点 1 の穴がちょうどよければ、そのまま残りを印刷できます。** 公開している部品は、点 1 のすき間に合わせてあります。点 2 か点 3 が合う場合は、残りの部品がきつすぎるので、まだ印刷しないでください。プリンターの調整か、材料の変更が必要です。
3. 重箱(黒)、重箱(金)、提灯と頭の順に印刷します。

| 設定 | 値 |
|---|---|
| 積層 | 0.2 mm |
| 壁 | 4 周 |
| 充填 | 15% |
| 材料 | 黒: Bambu PLA マット、金: PLA。合わせて約 0.9 kg |
| サポート | `08_drawer_pull` と `17_joint_camera_arm` だけ。ほかは爪のすき間に入って取れなくなるので付けない |
| ブリム | `11_column_lower` と `12_column_upper` に付ける |
| 穴の水平補正 | 0 |

3mf には印刷用の G コードも入っています。ほかのプリンターで使う場合や設定を変えた場合は、必ずスライスし直してください。

## 部品一覧

### はめ合いの試し / Fit test

| 絵 | 部品 | Part | 個数 | 大きさ (mm) | STL |
|---|---|---|---|---|---|
| <img src="images/parts/00_fit_test.png" width="120" alt="はめ合いの試し"> | **はめ合いの試し**<br>最初に印刷して、爪のきつさを確かめる | Fit test | 1 | 98 × 57 × 13 | [00_fit_test.stl](stl/0_fit_test/00_fit_test.stl) |

### 重箱(黒) / Stacked box, black

| 絵 | 部品 | Part | 個数 | 大きさ (mm) | STL |
|---|---|---|---|---|---|
| <img src="images/parts/01_base_box.png" width="120" alt="一の重"> | **一の重**<br>いちばん下の箱。モーターと電池が入る | Base box (motors, battery) | 1 | 138 × 138 × 55 | [01_base_box.stl](stl/1_jubako_black/01_base_box.stl) |
| <img src="images/parts/02_common_tier_x2.png" width="120" alt="共通段"> | **共通段**<br>基板を入れる段。同じ物を2つ重ねる | Common tier | 2 | 138 × 138 × 49 | [02_common_tier_x2.stl](stl/1_jubako_black/02_common_tier_x2.stl) |
| <img src="images/parts/04_lid.png" width="120" alt="蓋"> | **蓋**<br>重箱のふた。上に提灯が載る | Lid | 1 | 138 × 138 × 15 | [04_lid.stl](stl/1_jubako_black/04_lid.stl) |
| <img src="images/parts/06_motor_mount_L.png" width="120" alt="モーター受け 左"> | **モーター受け 左**<br>左の車輪のモーターを留める | Motor mount, left | 1 | 55 × 34 × 34 | [06_motor_mount_L.stl](stl/1_jubako_black/06_motor_mount_L.stl) |
| <img src="images/parts/06_motor_mount_R.png" width="120" alt="モーター受け 右"> | **モーター受け 右**<br>右の車輪のモーターを留める | Motor mount, right | 1 | 55 × 34 × 34 | [06_motor_mount_R.stl](stl/1_jubako_black/06_motor_mount_R.stl) |
| <img src="images/parts/07_battery_drawer.png" width="120" alt="電池の引き出し"> | **電池の引き出し**<br>背面から電池を出し入れする | Battery drawer | 1 | 39 × 54 × 101 | [07_battery_drawer.stl](stl/1_jubako_black/07_battery_drawer.stl) |
| <img src="images/parts/20_anti_tip_foot_x4.png" width="120" alt="転び止め"> | **転び止め**<br>底の四隅に付け、傾きすぎを防ぐ | Anti-tip foot | 4 | 11 × 11 × 12 | [20_anti_tip_foot_x4.stl](stl/1_jubako_black/20_anti_tip_foot_x4.stl) |
| <img src="images/parts/22_panel_kimusuko_x3.png" width="120" alt="絵柄の板 木虫籠"> | **絵柄の板 木虫籠**<br>茶屋街の格子。一の段の左右と二の段の後ろ | Panel, kimusuko lattice | 3 | 36 × 104 × 2 | [22_panel_kimusuko_x3.stl](stl/1_jubako_black/22_panel_kimusuko_x3.stl) |
| <img src="images/parts/22_panel_rear_x1.png" width="120" alt="絵柄の板 後ろ"> | **絵柄の板 後ろ**<br>一の段の後ろ。線の差し口が開いている | Panel, rear ports | 1 | 36 × 104 × 2 | [22_panel_rear_x1.stl](stl/1_jubako_black/22_panel_rear_x1.stl) |
| <img src="images/parts/22_panel_kikko_x2.png" width="120" alt="絵柄の板 亀甲"> | **絵柄の板 亀甲**<br>二の段の左右 | Panel, kikko hexagons | 2 | 36 × 104 × 2 | [22_panel_kikko_x2.stl](stl/1_jubako_black/22_panel_kikko_x2.stl) |
| <img src="images/parts/22_panel_flower_x1.png" width="120" alt="絵柄の板 花"> | **絵柄の板 花**<br>一の段の前。金の梅が付く | Panel for plum flowers | 1 | 36 × 104 × 2 | [22_panel_flower_x1.stl](stl/1_jubako_black/22_panel_flower_x1.stl) |
| <img src="images/parts/23_opencr_tray.png" width="120" alt="OpenCR台"> | **OpenCR台**<br>車輪を動かす基板を載せる | OpenCR tray | 1 | 116 × 94 × 14 | [23_opencr_tray.stl](stl/1_jubako_black/23_opencr_tray.stl) |
| <img src="images/parts/24_raspberry_pi_tray.png" width="120" alt="ラズパイ台"> | **ラズパイ台**<br>ラズベリーパイを載せる | Raspberry Pi tray | 1 | 108 × 108 × 14 | [24_raspberry_pi_tray.stl](stl/1_jubako_black/24_raspberry_pi_tray.stl) |

### 重箱(金) / Stacked box, gold

| 絵 | 部品 | Part | 個数 | 大きさ (mm) | STL |
|---|---|---|---|---|---|
| <img src="images/parts/05_gold_trim_x3.png" width="120" alt="金縁"> | **金縁**<br>段の継ぎ目にはさむ金の線 | Gold trim ring | 3 | 139 × 139 × 2 | [05_gold_trim_x3.stl](stl/2_jubako_gold/05_gold_trim_x3.stl) |
| <img src="images/parts/08_drawer_pull.png" width="120" alt="引き出しの金具"> | **引き出しの金具**<br>引き出しの取っ手 | Drawer pull (needs support) | 1 | 17 × 30 × 14 | [08_drawer_pull.stl](stl/2_jubako_gold/08_drawer_pull.stl) |
| <img src="images/parts/21_corner_fitting_x4.png" width="120" alt="隅金具"> | **隅金具**<br>蓋の四隅のかざり | Corner fitting | 4 | 28 × 28 × 8 | [21_corner_fitting_x4.stl](stl/2_jubako_gold/21_corner_fitting_x4.stl) |
| <img src="images/parts/22_panel_shippo_x1.png" width="120" alt="絵柄の板 七宝"> | **絵柄の板 七宝**<br>二の段の前 | Panel, shippo circles | 1 | 36 × 104 × 2 | [22_panel_shippo_x1.stl](stl/2_jubako_gold/22_panel_shippo_x1.stl) |
| <img src="images/parts/25_plum_large_x1.png" width="120" alt="梅 大"> | **梅 大**<br>花の板に付ける | Plum flower, large | 1 | 27 × 28 × 7 | [25_plum_large_x1.stl](stl/2_jubako_gold/25_plum_large_x1.stl) |
| <img src="images/parts/25_plum_small_x2.png" width="120" alt="梅 小"> | **梅 小**<br>花の板に付ける | Plum flower, small | 2 | 20 × 21 × 7 | [25_plum_small_x2.stl](stl/2_jubako_gold/25_plum_small_x2.stl) |

### 提灯と頭(黒) / Lantern and head, black

| 絵 | 部品 | Part | 個数 | 大きさ (mm) | STL |
|---|---|---|---|---|---|
| <img src="images/parts/09_neck_base.png" width="120" alt="首(台座)"> | **首(台座)**<br>蓋に付き、提灯と支柱を支える | Neck base | 1 | 104 × 104 × 17 | [09_neck_base.stl](stl/3_lantern_head_black/09_neck_base.stl) |
| <img src="images/parts/10_clamp_ring.png" width="120" alt="押さえ輪"> | **押さえ輪**<br>提灯の下の口をはさむ | Lantern clamp ring | 1 | 62 × 62 × 16 | [10_clamp_ring.stl](stl/3_lantern_head_black/10_clamp_ring.stl) |
| <img src="images/parts/11_column_lower.png" width="120" alt="支柱 下"> | **支柱 下**<br>提灯の中の棒。灯りのテープを巻く | Column, lower | 1 | 28 × 28 × 104 | [11_column_lower.stl](stl/3_lantern_head_black/11_column_lower.stl) |
| <img src="images/parts/12_column_upper.png" width="120" alt="支柱 上"> | **支柱 上**<br>提灯の中の棒。灯りのテープを巻く | Column, upper | 1 | 28 × 28 × 140 | [12_column_upper.stl](stl/3_lantern_head_black/12_column_upper.stl) |
| <img src="images/parts/13_upper_catch.png" width="120" alt="上の受け"> | **上の受け**<br>提灯の上の口を掛けて、紙を張る | Upper lantern catch | 1 | 82 × 54 × 16 | [13_upper_catch.stl](stl/3_lantern_head_black/13_upper_catch.stl) |
| <img src="images/parts/14_upper_ring.png" width="120" alt="上輪"> | **上輪**<br>雪吊りの土台 | Upper ring | 1 | 90 × 90 × 11 | [14_upper_ring.stl](stl/3_lantern_head_black/14_upper_ring.stl) |
| <img src="images/parts/16_lidar_mount.png" width="120" alt="LiDAR台"> | **LiDAR台**<br>LDS-03をねじで留める | LiDAR mount (LDS-03) | 1 | 66 × 66 × 10 | [16_lidar_mount.stl](stl/3_lantern_head_black/16_lidar_mount.stl) |
| <img src="images/parts/17_joint_camera_arm.png" width="120" alt="継手とカメラ腕"> | **継手とカメラ腕**<br>支柱の上下をつなぎ、カメラを持つ | Joint and camera arm (needs support) | 1 | 108 × 49 × 41 | [17_joint_camera_arm.stl](stl/3_lantern_head_black/17_joint_camera_arm.stl) |
| <img src="images/parts/18_eye_ring.png" width="120" alt="目の輪"> | **目の輪**<br>カメラのまわりの丸い枠 | Eye ring | 1 | 76 × 76 × 21 | [18_eye_ring.stl](stl/3_lantern_head_black/18_eye_ring.stl) |

### 提灯と頭(金) / Lantern and head, gold

| 絵 | 部品 | Part | 個数 | 大きさ (mm) | STL |
|---|---|---|---|---|---|
| <img src="images/parts/15_yukitsuri_cone.png" width="120" alt="雪吊り"> | **雪吊り**<br>兼六園の雪吊りをかたどった頭 | Yukitsuri cone | 1 | 86 × 86 × 22 | [15_yukitsuri_cone.stl](stl/4_lantern_head_gold/15_yukitsuri_cone.stl) |
| <img src="images/parts/19_petal_x5.png" width="120" alt="梅鉢の花弁"> | **梅鉢の花弁**<br>目の輪に付ける5枚 | Umebachi petal | 5 | 19 × 19 × 3 | [19_petal_x5.stl](stl/4_lantern_head_gold/19_petal_x5.stl) |
## 組み立ての形
<p align="center"><img src="images/exploded.jpg" width="48%" alt="分解図"> <img src="images/snap_fit.jpg" width="48%" alt="はめ合わせのしくみ"></p>

重箱は、138 mm 角・高さ 42 mm の段を重ねる共通の規格です。段は四隅の柱でつながり、90 度ずつ回しても合います。

## 印刷以外に使うもの
- TurtleBot3 Burger の部品: XL430-W250-T ×2、OpenCR 1.0、Raspberry Pi 4、LDS-03、USB2LDS、LB-012、車輪、ボールキャスター
- 提灯: 横幅 185 mm、口の間隔 185 mm、口の内径は上 74 mm・下 52 mm
- IMX219 カメラと、50 cm の FFC ケーブル(15 ピン)
- LED テープ SK6812 RGBW(5 V、60 個/m、幅 10 mm)を約 35 cm

**灯りには必ず LED を使ってください。** ろうそくや白熱電球は紙が燃えるので使えません。

## 確認の状況(2026-12-30)
| 項目 | 状況 |
|---|---|
| はめ合いの試し、蓋の四隅の爪 | 印刷して、ちょうどよくはまることを確認 |
| 重箱(黒)のうち共通段 1 個、蓋、絵柄の板、ラズパイ台 | Bambu Lab A1 mini で印刷済み |
| 上のほかの部品 | 実物での確認はこれから |
| 部品どうしのぶつかり(CAD 上) | 支柱まわりに 0.003 mm³ 以下の接触が 2 か所。ほかはなし |
| 強度、LiDAR とカメラの取り付け、組み立てた実機 | 未確認 |

CAD の元データとソフトウェア(ROS 2)は、まだ入れていません。

## English
A lantern-shaped mobile robot built around TurtleBot3 Burger electronics. The body is a stack of snap-fit boxes inspired by *jubako*, with Kanazawa motifs: plum-blossom eye, *yukitsuri* cone and *kimusuko* lattice panels.

**Status: work in progress.** Only some parts have been test-printed, and no complete robot has been assembled yet. The robot pictures are renders.

1. **Print [`00_fit_test.stl`](stl/0_fit_test/00_fit_test.stl) first.** Push the peg into the three holes, marked with one dot (tight), two (medium) and three (loose).
2. **The published parts match the one-dot hole.** If a looser hole fits better on your printer, the other parts will be too tight. Tune your printer before printing them.
3. Print at 0.2 mm layers, 4 walls and 15% infill. Use supports only for `08_drawer_pull` and `17_joint_camera_arm`, and a brim for the two columns.

STL units are millimetres, and `_x3` in a file name is the quantity to print. All parts fit a 180 × 180 mm bed. The `3mf/` files are Bambu Studio projects for the A1 mini; re-slice them for any other printer. CAD sources and ROS 2 software are not included yet. Use LED lighting only: the lantern is made of paper.

## ライセンス / License
Copyright © 2026 ATSU3

This source describes Open Hardware and is licensed under the CERN-OHL-S v2. You may redistribute and modify this source and make products using it under the terms of the [CERN-OHL-S v2](LICENSE). This source is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE. Please see the CERN-OHL-S v2 for applicable conditions.

誰でも作る・直す・売ることができます。直したものや、それを使った製品を配るときは、同じライセンスで元データも公開する条件です(正確な条件は [LICENSE](LICENSE) の英文によります)。

TurtleBot3 は ROBOTIS の製品です。このプロジェクトは ROBOTIS の公式のものではありません。 / TurtleBot3 is a product of ROBOTIS. This project is not affiliated with ROBOTIS.
