#!/bin/bash
# Gazebo で走行・停止・旋回・センサを確かめる。先に colcon build と source install/setup.bash を済ませる
#   スピーカーあり版の形で試すとき: bash sim_test.sh speaker:=true
D=$(cd "$(dirname "$0")" && pwd); L=${LOG_DIR:-/tmp/himori_test}; mkdir -p "$L"
ros2 launch himori_bringup gazebo.launch.py headless:=true "$@" > "$L/gz.log" 2>&1 & P=$!
sleep 12; timeout 120 python3 "$D/sim_check.py" "$L"; R=$?
kill -INT $P; sleep 4; exit $R
