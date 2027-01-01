#!/usr/bin/env python3
"""xacro から himori.urdf (標準版) と himori_speaker.urdf (スピーカーあり版) を書き出す。直すのは xacro だけで、この 2 つは手で直さない。

  pip install xacro
  python3 tools/build_urdf.py          書き出す
  python3 tools/build_urdf.py --check  xacro と書き出したものがずれていないかだけ調べる

ROS 2 が入っていないパソコンでも動く。"""
import pathlib, sys, tempfile
import xacro

URDF = pathlib.Path(__file__).resolve().parent.parent / "ros2/himori_description/urdf"
OUT = {"false": URDF / "himori.urdf", "true": URDF / "himori_speaker.urdf"}      # speaker の値ごと


def build(speaker, sim="false"):
    with tempfile.TemporaryDirectory() as t:
        d = pathlib.Path(t) / "urdf"; d.mkdir()
        for f in URDF.glob("*.xacro"):
            (d / f.name).write_text(f.read_text(encoding="utf-8").replace("$(find himori_description)", t), encoding="utf-8")
        doc = xacro.process_file(str(d / "himori.urdf.xacro"), mappings={"sim": sim, "speaker": speaker})
    body = doc.documentElement.toprettyxml(indent="  ")
    return ('<?xml version="1.0"?>\n<!-- 自動生成。直すときは *.xacro を直し、python3 tools/build_urdf.py を実行する -->\n'
            + "\n".join(l for l in body.splitlines() if l.strip()) + "\n")


if __name__ == "__main__":
    bad = 0
    for speaker, out in OUT.items():
        text = build(speaker); build(speaker, "true")      # Gazebo 用も変換できることを確かめる
        if "--check" in sys.argv:
            ok = out.exists() and out.read_text(encoding="utf-8") == text; bad += not ok
            print("一致" if ok else "ずれあり: python3 tools/build_urdf.py を実行してください", out.name)
        else:
            out.write_text(text, encoding="utf-8"); print("書き出し:", out)
    sys.exit(bad > 0)
