# 襖を開ける装置(仮の設計)

**まだ作っていない仮の設計です。** 襖を測り、寸法を直してから印刷してください。説明: https://atsu3.github.io/himori/docs/fusuma.html

| ファイル | 中身 |
|---|---|
| `stl/` | 印刷する 7 部品。印刷する向きに置いてある。支えは不要 |
| `make_fusuma.py` | 形を作る。測ったら `REC`(奥行き)、`KAMOI`(鴨居の高さ)、`TRAVEL`(開ける幅)を直す |
| `check_fusuma.py` | 組み立てたときのぶつかり、すき間、強さを調べる |

```bash
uv run --with trimesh --with numpy --with shapely --with mapbox-earcut --with manifold3d --with scipy --with networkx --with rtree python make_fusuma.py
```

モーターの寸法は ROBOTIS の公式図面 XL-430 (24-Mar-18) から取りました。メーカーの CAD データは含みません。

*Provisional, unbuilt design of a belt-and-magnet sliding door opener driven by a DYNAMIXEL XL430. Measure your door first.*
