"""灯守 HIMORI: 転ばず、灯りを揺らさず、早く着く。"""
import gymnasium as gym

from . import agents

for _id, _cfg in (("Himori-Hakobu", "HimoriEnvCfg"), ("Himori-Isogu", "HimoriIsoguEnvCfg"), ("Himori-Open", "HimoriOpenEnvCfg")):
    gym.register(
        id=_id,
        entry_point=f"{__name__}.env:HimoriEnv",
        disable_env_checker=True,
        kwargs={
            "env_cfg_entry_point": f"{__name__}.env_cfg:{_cfg}",
            "rsl_rl_cfg_entry_point": f"{agents.__name__}.rsl_rl_ppo_cfg:HimoriPPORunnerCfg",
            "default_agent": "rsl_rl",
        },
    )
