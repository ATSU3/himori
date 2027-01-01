#!/usr/bin/env bash
# scripts/ の中を動かす。例: ./run.sh shikii_eval.py retry temae0.10_0.22   TASK=Himori-Isogu ./run.sh eval.py rule_soft
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p logs out assets/usd; chmod a+rwx logs out assets/usd 2>/dev/null || true   # コンテナの利用者番号が違っても書けるように
s=$1; shift
docker compose run --rm -T -e TASK="${TASK:-Himori-Isogu}" -e OUT="${OUT:-/project/out/shikii_runs.pt}" lab -lc "./isaaclab.sh -p /project/scripts/$s $*"
