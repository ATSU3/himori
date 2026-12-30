#!/bin/bash
# Gazebo + SLAM + Nav2 で 2 か所のゴールへ行けるか確かめる
D=$(cd "$(dirname "$0")" && pwd); L=${LOG_DIR:-/tmp/himori_test}; mkdir -p "$L"
ros2 launch himori_bringup gazebo.launch.py headless:=true > "$L/gz.log" 2>&1 & A=$!
sleep 10; ros2 launch himori_bringup nav2.launch.py slam:=True use_sim_time:=true > "$L/nav.log" 2>&1 & B=$!
sleep 18; timeout 240 python3 "$D/nav_check.py"; R=$?
kill -INT $B $A; sleep 5; exit $R
