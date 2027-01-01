#!/usr/bin/env bash
# 使い方: ./train.sh <Himori-Isogu|Himori-Hakobu|Himori-Shikii|Himori-Shikii-Yokoku> [台数] [回数]
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p logs out assets/usd; chmod a+rwx logs out assets/usd 2>/dev/null || true   # コンテナの利用者番号が違っても書けるように
docker compose run --rm -T --name "himori-train-$1" lab -lc "exec ./isaaclab.sh -p /project/scripts/train.py --rl_library rsl_rl --task $1 --num_envs ${2:-2048} --max_iterations ${3:-700} --run_name ${1#Himori-}"
