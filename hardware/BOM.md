# 部品表(BOM)

<!-- tools/build_docs.py が bom.json から作る -->
灯守 HIMORI を 1 台作るのに必要な市販の部品です。頭脳には **Raspberry Pi 4** を使っています。価格は 2026-12-31 に見た税込の値段です。買う前に、型番、長さ、在庫を商品ページで確かめてください。印刷する部品は [部品の一覧](README.md) にあります。

## 本体(TurtleBot3 Burger)

2 行目からの 9 点は、TurtleBot3 Burger のセットに入っています。セットを買えば、単品で買う必要はありません。

| もの | 数 | 補足 | 買える場所 |
|---|---|---|---|
| **TurtleBot3 Burger RPi4 4GB(ACアダプター付き)** | 1 | 品番 901-0118-501。LiDAR が LDS-03 の版かを、買う前に店へ確認する。94,875円 | [ROBOTIS 日本](https://e-shop.robotis.co.jp/product.php?id=352)<br>[ROBOTIS 海外](https://en.robotis.com/shop_en/item.php?it_id=901-0118-201) |
| **Raspberry Pi 4 Model B(4GB)** | セットに1 | 頭脳。ROS 2、カメラ、灯りを動かす。Pi 5 はカメラの端子が違うので、この設計には合わない | [スイッチサイエンス](https://www.switch-science.com/products/5680)<br>[秋月電子](https://akizukidenshi.com/catalog/g/g116834/) |
| **OpenCR 1.0** | セットに1 | モーターの制御と電源の基板。傾きセンサー(IMU)も載っている。33,000円 | [ROBOTIS 日本](https://e-shop.robotis.co.jp/product.php?id=155)<br>[ROBOTIS 海外](https://en.robotis.com/shop_en/item.php?it_id=903-0257-000) |
| **DYNAMIXEL XL430-W250-T** | セットに2 | 左右の車輪のモーター。1 個 4,070円 | [ROBOTIS 日本](https://e-shop.robotis.co.jp/product.php?id=40)<br>[ROBOTIS 海外](https://en.robotis.com/shop_en/item.php?it_id=902-0135-000) |
| **LiDAR LDS-03** | セットに1 | 周りの壁までの距離を測る。単品の国内ページは見つかっていない。旧型の LDS-02 は、この LiDAR 台に合わない | [仕様(公式)](https://emanual.robotis.com/docs/en/platform/turtlebot3/appendix_lds_03/) |
| **USB2LDS(LiDAR の変換基板)** | セットに1 | LiDAR をラズパイの USB につなぐ。LDS-03 用のものを使う。古い版は互換性がない | [仕様(公式)](https://emanual.robotis.com/docs/en/platform/turtlebot3/appendix_lds_03/) |
| **電池 LB-012(11.1V 1800mAh)** | セットに1 | 引き出しの大きさをこの電池に合わせている。7,656円 | [ROBOTIS 日本](https://e-shop.robotis.co.jp/product.php?id=169)<br>[ROBOTIS 海外](https://en.robotis.com/shop_en/item.php?it_id=903-0210-000) |
| **車輪とタイヤ ISW-01** | セットに1組 | 2 個入り 1,122円 | [ROBOTIS 日本](https://e-shop.robotis.co.jp/product.php?id=9) |
| **ボールキャスター A01** | セットに1 | 後ろの支え。363円 | [ROBOTIS 日本](https://e-shop.robotis.co.jp/product.php?id=7) |
| **充電器(LBC-010 など)** | セットに1 | LB-012 に対応した専用の充電器だけを使う | [充電器の一覧](https://e-shop.robotis.co.jp/list.php?c_id=119) |

## センサー・灯り・音

TurtleBot3 のセットとは別に用意します。

| もの | 数 | 補足 | 買える場所 |
|---|---|---|---|
| **Arducam IMX219 カメラ** | 1 | ロボットの目。25 × 24 mm の基板と、小さな標準レンズのもの | [Amazon](https://www.amazon.co.jp/dp/B09V576TFN) |
| **M5Stack SK6812 LEDテープ 50cm(A093)** | 1 | 提灯の灯り。5V。使うのは LED 10 個分、約 17.5 cm | [スイッチサイエンス](https://www.switch-science.com/products/6914)<br>[Amazon](https://www.amazon.co.jp/dp/B0D77Z3RVN) |
| **USB接続ミニマイク(ADA-3367)** | 任意 1 | 声の聞き取り用。この型番での動作は未確認。1,265円 | [スイッチサイエンス](https://www.switch-science.com/products/3151) |
| **USB接続ミニステレオスピーカー(ADA-3369)** | 任意 1 | スピーカーあり版(オプション)だけで使う。標準のスピーカーなし版には要らない。84 × 43 × 32 mm。重箱の部品 6 個を「スピーカーあり版」に替えると前の板の裏に収まる。実物での動作は未確認。形が似た別の商品は厚みが違うことがあり、腕に合わない | [スイッチサイエンス](https://www.switch-science.com/products/3152) |

## 配線・ケーブル

| もの | 数 | 補足 | 買える場所 |
|---|---|---|---|
| **カメラ用 FFC ケーブル 50 cm(両端 15 ピン、1 mm 間隔)** | 1 | カメラからラズパイまで約 33 cm。付属に多い 15 cm では届かない | [Amazon](https://www.amazon.co.jp/dp/B00POUXQRU)<br>[Amazon 別の候補](https://www.amazon.co.jp/dp/B07SM6JTTM) |
| **Grove 4 ピン → メスのジャンパー線 20 cm** | 1 | LED テープとラズパイをつなぐ。5 本組のうち 1 本を使う | [Amazon](https://www.amazon.co.jp/dp/B08KXQYJDH) |
| **L 型 micro-USB 変換アダプタ** | 1 | OpenCR の後ろのすき間が 24 mm しかないため。データ通信に対応したもの。左右の向きは実物で確かめる | [エレコム](https://www.elecom.co.jp/products/TB-MBFMBR01BK.html) |
| **LiDAR の延長線** | 必要なら 1 | LiDAR から変換基板まで約 35 cm。付属の線の長さと端子を測ってから選ぶので、リンクは載せていない | — |
| **microSD カード(32GB 以上)** | 1 | セットに無い場合だけ。容量は商品ページで確かめる | [秋月電子](https://akizukidenshi.com/catalog/g/g115181/) |
| **細い結束バンド、絶縁テープ** | 少し | 変換基板と LED テープの固定。幅 2.5 mm 前後 | — |

## ねじ

長さは図面からの計算です。TurtleBot3 のセットに余りがあれば使えます。実物で確かめてから買ってください。

| もの | 数 | 補足 | 買える場所 |
|---|---|---|---|
| **M2.5 × 8 mm** | 8 | モーター XL430 用 | [モノタロウで探す](https://www.monotaro.com/s/q-M2.5%20%E3%81%AA%E3%81%B9%E5%B0%8F%E3%81%AD%E3%81%98%208mm/) |
| **M3 × 10 mm とナット** | 各 4 | ボールキャスター用 | [モノタロウで探す](https://www.monotaro.com/s/q-M3%20%E3%81%AA%E3%81%B9%E5%B0%8F%E3%81%AD%E3%81%98%2010mm/) |
| **M2 × 12 mm とナット** | 各 4 | カメラ用 | [モノタロウで探す](https://www.monotaro.com/s/q-M2%20%E3%81%AA%E3%81%B9%E5%B0%8F%E3%81%AD%E3%81%98%2012mm/) |
| **M2 用スペーサ 5 mm(中空)** | 4 | カメラと腕の間に入れる | [モノタロウで探す](https://www.monotaro.com/s/attr_f2-M2/q-%E3%82%B9%E3%83%9A%E3%83%BC%E3%82%B5%E3%83%BC%205mm/) |
| **M2.5 とナット** | 各 4 | LiDAR 用。長さは LiDAR の耳の厚みを測って決める | [モノタロウで探す](https://www.monotaro.com/s/q-M2.5%20%E3%81%AA%E3%81%B9%E5%B0%8F%E3%81%AD%E3%81%98%208mm/) |

## 提灯と材料

| もの | 数 | 補足 | 買える場所 |
|---|---|---|---|
| **紙の提灯** | 1 | 横幅 185 mm、口の間隔 185 mm、口の内径は上 74 mm・下 52 mm。右の商品は近い大きさの候補で、口の寸法は未確認。合わないと口の部品が付かない | [Amazon(20 cm の候補)](https://www.amazon.co.jp/dp/B09SZ3YR3V) |
| **PLA マット 黒 1 kg** | 1 | 黒と金を合わせて約 0.9 kg。Bambu Lab のマットの黒ではめ合いを確認した | [Bambu Lab 日本](https://jp.store.bambulab.com/products/pla-matte-filament) |
| **PLA 金 1 kg** | 1 | ゴールドの在庫は商品ページで確かめる | [Bambu Lab 日本](https://jp.store.bambulab.com/products/pla-basic-filament) |
| **薄い和紙かテープ** | 少し | 提灯の穴の角を裏から補強する | — |
