"""決まりどおりの運転で、段の高さ x 角度 x 速さ x 幅 を総当たり。段は1つだけ。"""
import argparse, itertools, json, os, sys
import warp as wp
wp.config.enable_backward = False
sys.path.insert(0, "/project"); sys.argv = sys.argv[:1]
import gymnasium as gym, torch
import himori_shikii  # noqa
from isaaclab.app import add_launcher_args, launch_simulation
from isaaclab_tasks.utils import resolve_task_config
H = [0., 1., 2., 3., 4., 5., 6.]; A = [0, 15, 30, 45]; V = [.05, .10, .15, .22]; B = [0, 1]; R = 12
G = list(itertools.product(B, H, A, V)); N = len(G) * R
ap = argparse.ArgumentParser(); add_launcher_args(ap); args = ap.parse_args([])
cfg, _ = resolve_task_config("Himori-Shikii", "rsl_rl_cfg_entry_point")
cfg.scene.num_envs = N; cfg.seed = 7; cfg.grid = True; cfg.episode_length_s = 18.; cfg.x_heri = cfg.x_shikii = .35; cfg.x_goal = .70; args.device = cfg.sim.device
with launch_simulation(cfg, args):
    env = gym.make("Himori-Shikii", cfg=cfg); u = env.unwrapped; dev = u.device
    g = torch.tensor(G, device=dev).repeat_interleave(R, 0); i = torch.arange(N, device=dev); b = g[:, 0].long()
    u.h[i, b] = g[:, 1] / 1000; u.psi[:] = torch.deg2rad(g[:, 2])[:, None]; u.v_cmd[:] = g[:, 3]
    env.reset()
    done = torch.zeros(N, dtype=torch.bool, device=dev); r = torch.zeros(N, 7, device=dev); ac = torch.zeros(N, 5, device=dev)
    xs = torch.tensor([u.cfg.x_heri, u.cfg.x_shikii], device=dev)[b]; z = torch.zeros(N, 2, device=dev)
    with torch.inference_mode():
        for t in range(905):
            _, _, a, c_, _ = env.step(z); new = (a | c_) & ~done; live = ~done & ~new & (u.episode_length_buf > 50)
            near = live & ((u.x - xs).abs() < .25)     # 段の前後 25 cm だけを数える
            ac[:, 0] += u.a_lan.square() * near; ac[:, 1] += near
            ac[:, 2] = torch.where(near, torch.maximum(ac[:, 2], u.a_lan), ac[:, 2]); ac[:, 3] = torch.where(near, torch.maximum(ac[:, 3], u.tilt), ac[:, 3])
            ac[:, 4] = torch.where(live, torch.maximum(ac[:, 4], u.yaw.abs()), ac[:, 4])
            r[new] = torch.stack((u._ok, u._fell, u._off, c_), -1)[new].float() @ torch.eye(4, 7, device=dev); done |= new
            if done.all(): break
    out = []
    for k, (bb, h, a, v) in enumerate(G):
        s = slice(k * R, k * R + R); q = ac[s]
        out.append(dict(b=bb, h=h, a=a, v=v, ok=r[s, 0].mean().item(), fell=r[s, 1].mean().item(), off=r[s, 2].mean().item(), stuck=r[s, 3].mean().item(),
                        rms=(q[:, 0] / q[:, 1].clamp(min=1)).sqrt().median().item(), peak=q[:, 2].median().item(), tilt=q[:, 3].median().item(), yaw=q[:, 4].rad2deg().median().item()))
    os.makedirs("/project/out", exist_ok=True); json.dump(out, open("/project/out/shikii_grid.json", "w")); print("[GRID] ok", t, flush=True)
    env.close()
