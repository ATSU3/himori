"""畳の縁・敷居を越える。道すじは与えられる (Nav2 の役)。灯守は自分の揺れだけを感じて、速さと向きを直す (反射)。"""
from __future__ import annotations

import isaaclab.sim as sim_utils
from isaaclab.assets import ArticulationCfg, AssetBaseCfg, RigidObjectCfg
from isaaclab.envs import DirectRLEnvCfg
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.sim import SimulationCfg
from isaaclab.utils import configclass
from isaaclab_physx.physics import PhysxCfg

from himori_nav.env_cfg import HIMORI_CFG, YUKA

DAN_D = 0.08  # 段の厚み。薄いと車輪がめり込んで、はじかれる


def _dan(name, width, color):
    """高さを台ごとに変えられる段 (動かない剛体)。角は落としていない = 厳しめの条件。"""
    return RigidObjectCfg(
        prim_path=f"{{ENV_REGEX_NS}}/{name}",
        spawn=sim_utils.CuboidCfg(size=(width, 1.8, DAN_D), physics_material=YUKA, collision_props=sim_utils.UsdPhysicsCollisionCfg(),
                                  rigid_props=[sim_utils.UsdPhysicsRigidBodyCfg(kinematic_enabled=True)],
                                  visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=color)),
        init_state=RigidObjectCfg.InitialStateCfg(pos=(0.5, 0.0, -1.0)),
    )


@configclass
class ShikiiSceneCfg(InteractiveSceneCfg):
    ground = AssetBaseCfg(prim_path="/World/ground", spawn=sim_utils.GroundPlaneCfg(physics_material=YUKA))
    light = AssetBaseCfg(prim_path="/World/Light", spawn=sim_utils.DomeLightCfg(intensity=2000.0))
    robot: ArticulationCfg = HIMORI_CFG
    heri = _dan("Heri", 0.03, (0.05, 0.08, 0.06))
    shikii = _dan("Shikii", 0.09, (0.45, 0.30, 0.17))


@configclass
class ShikiiEnvCfg(DirectRLEnvCfg):
    decimation = 4  # 物理 200 Hz、反射 50 Hz
    episode_length_s = 24.0
    action_space = 2
    frames = 4
    observation_space = 16 * 4 + 16 * 6 + 3   # 直前4回 + この約1秒の体の動き + 次の段まで(予告ありのときだけ)
    know = False         # True = 地図から、次の段までの距離と角度を教わる
    act_v, act_w, smooth = 0.12, 1.0, 0.35   # 足し引きの大きさ、なめらかさ
    state_space = 0
    sim: SimulationCfg = SimulationCfg(dt=1 / 200, render_interval=4, physics=PhysxCfg())
    scene: ShikiiSceneCfg = ShikiiSceneCfg(num_envs=2048, env_spacing=4.0, replicate_physics=True)
    wheel_radius, wheel_separation = 0.033, 0.160
    max_lin_vel, max_ang_vel = 0.22, 2.0
    x_heri, x_shikii, x_goal = 0.45, 0.95, 1.45
    settle_steps = 25
    h_heri, h_shikii, psi, v_cmd = (0.0005, 0.003), (0.001, 0.004), 0.785, (0.12, 0.12)
    delay_steps = (0, 1)
    mu_wheel, mu_caster, mu_body = (0.6, 1.2), (0.03, 0.15), (0.2, 0.5)
    motor_gain = (0.93, 1.05)
    upright_min = 0.8
    grid = False     # 検査用: 高さ・角度・速さを総当たり

    # 点数 (0.02 秒ごと)
    rew_progress = 10.0      # 1 m 進むと
    rew_time = -0.004
    rew_stuck = -15.0        # 時間内に越えられない
    rew_goal = 5.0
    rew_fail = -10.0         # 倒れる・道から外れる
    rew_sway = -0.030        # 灯りの加速度^2
    rew_tilt_rate = -0.03
    rew_path = -0.10         # 道すじからのずれ^2 [0.1 m] と向き^2
    rew_action_rate = -0.02


@configclass
class ShikiiYokokuEnvCfg(ShikiiEnvCfg):
    know = True


from himori_nav.agents.rsl_rl_ppo_cfg import HimoriPPORunnerCfg  # noqa: E402


@configclass
class ShikiiPPOCfg(HimoriPPORunnerCfg):
    num_steps_per_env = 48
    experiment_name = "himori_shikii"

    def __post_init__(self):
        self.algorithm.gamma = 0.997
        self.algorithm.entropy_coef = 0.001
        self.actor.distribution_cfg.init_std = 0.3
