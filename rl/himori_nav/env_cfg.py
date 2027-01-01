"""設定。機体は公開中の himori.urdf を変換した USD。

Himori-Hakobu  灯りの揺れも採点する (本命)
Himori-Isogu   揺れを採点しない (比べる相手)
Himori-Open    障害物なし (決まりどおりの運転と比べるとき)
"""
from __future__ import annotations

import os

from isaaclab_physx.physics import PhysxCfg
from isaaclab_physx.sim.schemas import PhysxArticulationCfg, PhysxRigidBodyCfg

import isaaclab.sim as sim_utils
from isaaclab.actuators import ImplicitActuatorCfg
from isaaclab.assets import ArticulationCfg, AssetBaseCfg, RigidObjectCfg
from isaaclab.envs import DirectRLEnvCfg
from isaaclab.scene import InteractiveSceneCfg
from isaaclab.sim import SimulationCfg
from isaaclab.utils import configclass
from isaaclab.visualizers import VisualizerCfg

USD = os.environ.get("HIMORI_USD", "/project/assets/usd/himori/himori.usda")
# 床は「掛け算」で 1.0。ロボット側の摩擦がそのまま効く
YUKA = sim_utils.RigidBodyMaterialCfg(static_friction=1.0, dynamic_friction=1.0, restitution=0.0, friction_combine_mode="multiply", restitution_combine_mode="multiply")
OBSTACLE_RADII = (0.06, 0.06, 0.15, 0.18, 0.22)  # 柱・柱・火鉢・屏風・たんす の代わりの円柱
OBST_H = 0.6  # LiDAR の高さ (約 0.42 m) より高い物だけ。座卓のような低い物は見えないので入れない

HIMORI_CFG = ArticulationCfg(
    prim_path="{ENV_REGEX_NS}/Robot",
    spawn=sim_utils.UsdFileCfg(
        usd_path=USD,
        variants={"Physics": "physx"},
        # めり込みを戻す速さを抑える。既定のままだと、畳の縁で車輪がはじかれて倒れることがあった
        rigid_props=[PhysxRigidBodyCfg(max_depenetration_velocity=0.3)],
        articulation_props=[PhysxArticulationCfg(enabled_self_collisions=False)],
    ),
    init_state=ArticulationCfg.InitialStateCfg(pos=(0.0, 0.0, 0.01)),
    actuators={
        # XL430 の速度制御。力の上限は 1.4 N·m (12 V の停動トルク相当)
        "wheels": ImplicitActuatorCfg(joint_names_expr=["wheel_.*_joint"], stiffness=0.0, damping=5.0, actuator_effort_limit=1.4),
    },
)


def _cyl(name, r, h, color):
    return RigidObjectCfg(
        prim_path=f"{{ENV_REGEX_NS}}/{name}",
        spawn=sim_utils.CylinderCfg(
            radius=r, height=h, axis="Z",
            visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=color),
            rigid_props=[sim_utils.UsdPhysicsRigidBodyCfg(kinematic_enabled=True)],
            collision_props=sim_utils.UsdPhysicsCollisionCfg(collision_enabled=False),
        ),
        init_state=RigidObjectCfg.InitialStateCfg(pos=(0.0, 0.0, h / 2)),
    )


HERI_H, HERI_D = 0.0012, float(os.environ.get("HERI_D", "0.08"))


def _heri(name, size, pos):
    """畳の縁: 高さ 1.2 mm の段差。厚さ 3 mm の薄い板で作ると車輪がめり込み、はじかれて倒れるので、床の下へ 80 mm の厚みを持たせる。"""
    return AssetBaseCfg(
        prim_path=f"{{ENV_REGEX_NS}}/{name}",
        spawn=sim_utils.CuboidCfg(size=(*size, HERI_D), physics_material=YUKA, collision_props=sim_utils.UsdPhysicsCollisionCfg(),
                                  visual_material=sim_utils.PreviewSurfaceCfg(diffuse_color=(0.05, 0.08, 0.06))),
        init_state=AssetBaseCfg.InitialStateCfg(pos=(*pos, HERI_H - HERI_D / 2)),
    )


@configclass
class HimoriSceneCfg(InteractiveSceneCfg):
    ground = AssetBaseCfg(prim_path="/World/ground", spawn=sim_utils.GroundPlaneCfg(physics_material=YUKA))
    light = AssetBaseCfg(prim_path="/World/Light", spawn=sim_utils.DomeLightCfg(intensity=2000.0))
    robot: ArticulationCfg = HIMORI_CFG
    goal = _cyl("Caller", 0.13, 0.9, (0.18, 0.24, 0.55))
    obstacle_0 = _cyl("Obstacle0", OBSTACLE_RADII[0], OBST_H, (0.35, 0.22, 0.14))
    obstacle_1 = _cyl("Obstacle1", OBSTACLE_RADII[1], OBST_H, (0.35, 0.22, 0.14))
    obstacle_2 = _cyl("Obstacle2", OBSTACLE_RADII[2], OBST_H, (0.35, 0.22, 0.14))
    obstacle_3 = _cyl("Obstacle3", OBSTACLE_RADII[3], OBST_H, (0.35, 0.22, 0.14))
    obstacle_4 = _cyl("Obstacle4", OBSTACLE_RADII[4], OBST_H, (0.35, 0.22, 0.14))
    heri_x0 = _heri("HeriX0", (4.0, 0.03), (0.0, -0.9))
    heri_x1 = _heri("HeriX1", (4.0, 0.03), (0.0, 0.0))
    heri_x2 = _heri("HeriX2", (4.0, 0.03), (0.0, 0.9))
    heri_y0 = _heri("HeriY0", (0.03, 4.0), (0.0, 0.0))


@configclass
class HimoriEnvCfg(DirectRLEnvCfg):
    decimation = 10  # 物理 200 Hz、頭脳 20 Hz
    episode_length_s = 30.0
    num_lidar_beams = 24
    rays_per_beam = 3  # 実機では 400 点を 24 方向の最小値にまとめる
    action_space = 2
    # LiDAR 24 + 呼んだ人(距離, cos, sin) + 速度2 + 傾き2 + 傾く速さ2 + 前の指令2
    observation_space = 24 + 3 + 2 + 2 + 2 + 2
    state_space = 0
    sim: SimulationCfg = SimulationCfg(dt=1 / 200, render_interval=10, physics=PhysxCfg())
    scene: HimoriSceneCfg = HimoriSceneCfg(num_envs=1024, env_spacing=5.0, replicate_physics=True)

    wheel_radius = 0.033
    wheel_separation = 0.160
    max_lin_vel = 0.22
    max_ang_vel = 2.0
    body_x = -0.032      # 灯りと重箱の中心 (車軸から後ろへ)
    robot_radius = 0.115
    arena_half = 2.0
    spawn_half = 1.6
    min_goal_dist = 1.5
    lidar_max_range = 3.5
    caller_radius = 0.13
    obstacle_radii = OBSTACLE_RADII
    use_obstacles = True

    # 到着 = 人の中心から 0.33〜0.52 m で、0.5 秒止まっていること
    arrive_min, arrive_max = 0.33, 0.52
    stop_v, stop_w, hold_steps = 0.03, 0.25, 10

    face_cos, face_start = 0.94, 0.5   # 正面から 20 度以内で合格 (練習のはじめは 60 度)

    rew_progress = 8.0
    rew_arrive = 12.0
    rew_collision = -20.0
    rew_time = -0.04
    rew_slow = 0.05      # 人の前で速さを落とすほど少しもらえる
    rew_back = -0.04     # 後ろ向きに走ると少し引かれる
    curriculum = True
    ramp_iters = 300
    rew_near = -0.15
    near_dist = 0.12
    rew_action_rate = -0.02
    rew_sway = -0.080       # 灯りの横向きの加速度^2 [m/s^2]^2
    rew_tilt_rate = -0.10   # 傾く速さ^2 [rad/s]^2
    upright_min = 0.8

    # 現実とのずれに強くする
    delay_steps = (0, 2)
    lidar_noise = 0.02
    lidar_drop = 0.02
    goal_noise = 0.04
    push_every_s = (4.0, 9.0)
    push_v, push_w = 0.10, 0.5   # 人や座布団に軽く当たった程度
    mu_wheel, mu_caster, mu_body = (0.6, 1.2), (0.03, 0.15), (0.2, 0.5)
    motor_gain = (0.93, 1.05)

    caller_z = 0.45
    face_caller = False

    def __post_init__(self):
        v = os.environ.get("HIMORI_VIEW", "")
        self.sim.default_visualizer_cfg = VisualizerCfg(eye=(0.0, -14.0, 9.0), lookat=(0.0, -1.0, 0.0)) if v == "wide" else VisualizerCfg(eye=(1.9, -2.9, 1.5), lookat=(0.0, 0.1, 0.2))


@configclass
class HimoriIsoguEnvCfg(HimoriEnvCfg):
    # 本命との違いは、揺れの採点があるかどうかだけ
    rew_sway = 0.0
    rew_tilt_rate = 0.0


@configclass
class HimoriOpenEnvCfg(HimoriEnvCfg):
    use_obstacles = False
