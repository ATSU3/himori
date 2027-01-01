"""機体の確認: 重さ、走る速さ、急停止での傾き、畳の縁。"""
import argparse, sys
import warp as wp
wp.config.enable_backward = False
sys.path.insert(0, "/project")
import gymnasium as gym
import torch
import himori_nav  # noqa
from isaaclab.app import add_launcher_args, launch_simulation
from isaaclab_tasks.utils import resolve_task_config
T = "Himori-Open"
ap = argparse.ArgumentParser(); add_launcher_args(ap); args = ap.parse_args([])
cfg, _ = resolve_task_config(T, "")
cfg.scene.num_envs = 64; cfg.episode_length_s = 200.0; cfg.push_v = 0.0; cfg.delay_steps = (0, 0); cfg.motor_gain = (1.0, 1.0); cfg.arena_half = 50.0; cfg.hold_steps = 10**9; cfg.caller_radius = -9.0
args.device = cfg.sim.device
with launch_simulation(cfg, args):
    env = gym.make(T, cfg=cfg); env.reset(); u = env.unwrapped; d = u.robot.data
    print("[CHECK] bodies", u.robot.body_names, "joints", u.robot.joint_names)
    print("[CHECK] mass", [round(x, 4) for x in d.body_mass.torch[0].tolist()], "sum", float(d.body_mass.torch[0].sum()))
    def run(name, acts, n):
        p0 = d.root_pos_w.torch[:, :2].clone(); tm = torch.zeros(64, device=u.device); am = tm.clone()
        for i in range(n):
            a = torch.tensor([acts(i)] * 64, device=u.device, dtype=torch.float); env.step(a); tm = torch.maximum(tm, u.tilt); am = torch.maximum(am, u.a_lan)
        q = lambda x: f"中央 {x.median():.2f} 最大 {x.max():.2f}"
        print(f"[CHECK] {name}: 動いた {((d.root_pos_w.torch[:, :2]-p0).norm(dim=-1)).median():.3f} m, v {d.root_lin_vel_b.torch[:,0].median():.3f}, w {d.root_ang_vel_b.torch[:,2].median():.3f}, 傾き[度] {q(tm)}, 灯りの加速度 {q(am)}, 高さ {d.root_pos_w.torch[:,2].median():.4f}")
    run("静止", lambda i: (0, 0), 20); run("急発進", lambda i: (1, 0), 10); run("直進2秒", lambda i: (1, 0), 40); run("急停止", lambda i: (0, 0), 20)
    run("後ろへ", lambda i: (-1, 0), 20); run("後ろから急停止", lambda i: (0, 0), 20); run("前後に切り返し", lambda i: (1 if i // 5 % 2 else -1, 0), 60)
    run("その場で回る", lambda i: (0, 1), 40); run("左右に切り返し", lambda i: (.5, 1 if i // 5 % 2 else -1), 60); print("[CHECK] 転んだ台数", int((u.tilt > 30).sum()))
    env.close()
