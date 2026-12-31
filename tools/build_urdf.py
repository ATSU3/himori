#!/usr/bin/env python3
"""xacro から himori.urdf を書き出す。直すのは xacro だけで、himori.urdf は手で直さない。

  pip install xacro
  python3 tools/build_urdf.py          書き出す
  python3 tools/build_urdf.py --check  xacro と himori.urdf がずれていないかだけ調べる

ROS 2 が入っていないパソコンでも動く。"""
import pathlib, sys, tempfile
import xacro

URDF = pathlib.Path(__file__).resolve().parent.parent / "ros2/himori_description/urdf"
OUT = URDF / "himori.urdf"


def build(sim="false"):
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t) / "urdf"; d.mkdir()
        for f in URDF.glob("*.xacro"):
            (d / f.name).write_text(f.read_text(encoding="utf-8").replace("$(find himori_description)", t), encoding="utf-8")
        doc = xacro.process_file(str(d / "himori.urdf.xacro"), mappings={"sim": sim})
    body = doc.documentElement.toprettyxml(indent="  ")
    return ('<?xml version="1.0"?>\n<!-- 自動生成。直すときは *.xacro を直し、python3 tools/build_urdf.py を実行する -->\n'
            + "\n".join(l for l in body.splitlines() if l.strip()) + "\n")


if __name__ == "__main__":
    text = build(); build("true")      # Gazebo 用も変換できることを確かめる
    if "--check" in sys.argv:
        ok = OUT.read_text(encoding="utf-8") == text
        print("一致" if ok else "ずれあり: python3 tools/build_urdf.py を実行してください"); sys.exit(not ok)
    OUT.write_text(text, encoding="utf-8"); print("書き出し:", OUT)
