#!/usr/bin/env bash
# 公開している himori.urdf を、Isaac Sim で使う USD に変換する (最初に 1 回だけ)
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p logs out assets/usd; chmod a+rwx logs out assets/usd 2>/dev/null || true   # コンテナの利用者番号が違っても書けるように
docker compose run --rm -T lab -lc "./isaaclab.sh -p scripts/tools/convert_urdf.py /himori_description/urdf/himori.urdf /project/assets/usd --ros_package_path himori_description /himori_description --joint_target_type velocity --joint_stiffness 0 --joint_damping 5"
test -f assets/usd/himori/himori.usda && echo "できました: assets/usd/himori/himori.usda"
