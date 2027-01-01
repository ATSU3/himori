"""灯守 HIMORI: 畳の縁と敷居を、倒れず揺らさず越える。"""
import gymnasium as gym

for _id, _c in (("Himori-Shikii", "ShikiiEnvCfg"), ("Himori-Shikii-Yokoku", "ShikiiYokokuEnvCfg")):
    gym.register(id=_id, entry_point=f"{__name__}.env:ShikiiEnv", disable_env_checker=True,
                 kwargs={"env_cfg_entry_point": f"{__name__}.env_cfg:{_c}", "rsl_rl_cfg_entry_point": f"{__name__}.env_cfg:ShikiiPPOCfg", "default_agent": "rsl_rl"})
