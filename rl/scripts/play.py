"""Isaac Lab play entry point with the himori task registered."""

import sys

import warp as wp

wp.config.enable_backward = False

sys.path.insert(0, "/project")
import himori_nav  # noqa: E402,F401
import himori_shikii  # noqa: E402,F401

from isaaclab_rl.entrypoints import run_play_cli  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(run_play_cli(sys.argv[1:]))
