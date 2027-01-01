"""成績表。どの運転も、同じ乱数の同じ部屋で、各台の最初の1回だけを数える。
使い方: TASK=Himori-Hakobu python eval.py <チェックポイント.pt | rule | rule_soft> [台数]
rule      決まりどおり: 人へ向いて進み、0.42 m で止まる。指令をすぐ変える
rule_soft 同じ運転に、いまの加速度制限 (0.6 m/s^2, 3 rad/s^2) を付けたもの"""
import argparse, json, os, sys
import warp as wp
wp.config.enable_backward = False
sys.path.insert(0, "/project")
import gymnasium as gym, torch
import himori_nav  # noqa
from isaaclab.app import add_launcher_args, launch_simulation
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper, check_rsl_rl_version, create_rsl_rl_runner, handle_deprecated_rsl_rl_cfg
from isaaclab_tasks.utils import resolve_task_config
TASK = os.environ.get("TASK", "Himori-Hakobu"); who = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 1024; sys.argv = sys.argv[:1]
ap = argparse.ArgumentParser(); add_launcher_args(ap); args = ap.parse_args([])
cfg, acfg = resolve_task_config(TASK, "rsl_rl_cfg_entry_point")
cfg.scene.num_envs = N; cfg.seed = 7; cfg.curriculum = False; cfg.push_v = 0.0 if os.environ.get("NOPUSH") else cfg.push_v; args.device = cfg.sim.device
if os.environ.get("NOHERI"):
    for k in ("heri_x0", "heri_x1", "heri_x2", "heri_y0"): h = getattr(cfg.scene, k); h.init_state.pos = (*h.init_state.pos[:2], -1.0)
if os.environ.get("DEPEN"):
    from isaaclab_physx.sim.schemas import PhysxRigidBodyCfg
    cfg.scene.robot.spawn.rigid_props = [PhysxRigidBodyCfg(max_depenetration_velocity=float(os.environ["DEPEN"]))]
if os.environ.get("ARM"): cfg.scene.robot.actuators["wheels"].armature = float(os.environ["ARM"])
if os.environ.get("DT"): cfg.sim.dt = 1 / float(os.environ["DT"]); cfg.decimation = cfg.sim.render_interval = int(float(os.environ["DT"]) / 20)
if os.environ.get("ITER"): cfg.scene.robot.spawn.articulation_props[0].solver_position_iteration_count = int(os.environ["ITER"]); cfg.scene.robot.spawn.articulation_props[0].solver_velocity_iteration_count = 4
with launch_simulation(cfg, args):
    acfg = handle_deprecated_rsl_rl_cfg(acfg, check_rsl_rl_version())
    env = RslRlVecEnvWrapper(gym.make(TASK, cfg=cfg), clip_actions=acfg.clip_actions); u = env.unwrapped
    if not who.startswith("rule"):
        run = create_rsl_rl_runner(env, acfg); run.load(who); pol = run.get_inference_policy(device=u.device)
    torch.manual_seed(7); obs = env.reset()[0]
    dev, c = u.device, u.cfg; last = torch.zeros(N, 2, device=dev); rec = torch.zeros(N, 10, device=dev); done = torch.zeros(N, dtype=torch.bool, device=dev); u.finished = []
    W = 10; ac = torch.zeros(N, 4, device=dev); hist = []; fall = []   # 最初の 0.5 秒 (床に落ち着くまで) は数えない
    with torch.inference_mode():
        for t in range(int(c.episode_length_s * 20) + 2):
            if who.startswith("rule"):
                o = obs["policy"]; dist, b = o[:, 24] * 4, torch.atan2(o[:, 26], o[:, 25])
                v = (1.2 * (dist - .42)).clamp(-.22, .22) * (torch.cos(b).clamp(min=0) ** 2); w = (2.5 * b).clamp(-2, 2) * (dist > .5).float()
                v = torch.where((dist - .42).abs() < .05, torch.zeros_like(v), v)
                a = torch.stack((v, w), -1)
                if who == "rule_soft": a = last + (a - last).clamp(-torch.tensor([.03, .15], device=dev), torch.tensor([.03, .15], device=dev))
                last = a; a = a / torch.tensor([c.max_lin_vel, c.max_ang_vel], device=dev)
            else: a = pol(obs)
            snap = torch.stack((u.ep_sway2, u.ep_peak, u.ep_tilt, u.ep_path), -1).clone()
            u._snap_len = u.episode_length_buf.clone()
            if t == 0: a_prev = a.clone()
            obs, _, dn, _ = env.step(a); dn = dn.bool(); new = dn & ~done
            live = ~done & (u._snap_len >= W)
            ac[:, 0] += u.a_lan.square() * live; ac[:, 1] = torch.where(live, torch.maximum(ac[:, 1], u.a_lan), ac[:, 1]); ac[:, 2] = torch.where(live, torch.maximum(ac[:, 2], u.tilt), ac[:, 2]); ac[:, 3] += live; big = big + ((u.a_lan > 8) & live).sum().item() if t else 0
            hist.append(u.a_lan[~done].square().mean().sqrt().item() if t < 20 else 0)
            if (new & u._fell).any(): fall += [(round(float(a) * .05, 2), round(float(b_), 2), round(float(d_), 2), round(float(k0), 2), round(float(k1), 2), round(float(k2), 2), round(float(px), 2), round(float(py), 2)) for a, b_, d_, k0, k1, k2, px, py in zip(u._snap_len[new & u._fell], u._gap[new & u._fell], u._dist[new & u._fell], a_prev[new & u._fell][:, 0], a[new & u._fell][:, 0], a[new & u._fell][:, 1], u._p[new & u._fell][:, 0], u._p[new & u._fell][:, 1])]
            a_prev = a.clone()
            if new.any():
                # 終わった一歩は記録がリセットされるので、直前までの値を使う
                L = (u._snap_len[new] + 1).float()
                rec[new] = torch.stack((u._ok[new].float(), u._hit[new].float(), u._fell[new].float(), L * .05, (snap[new, 0] / L).sqrt(), snap[new, 1], snap[new, 2], snap[new, 3], torch.ones_like(L), u._face[new]), -1)
                done |= new
            last[dn] = 0
            if done.all(): break
    r = rec[done]; ok = r[:, 0] > 0; m = lambda x: round(float(x), 4)
    q = ac[done][ok]; rms = (q[:, 0] / q[:, 3].clamp(min=1)).sqrt()
    print("[START]", [round(x, 2) for x in hist[:20]]); print("[FALL] 秒, すき間, 人まで, 前の前進, 前進, 回転, x, y", sorted(fall)[:40])
    print("[BIG] 8 m/s2 をこえた回数 /1000歩:", round(big / float(ac[:, 3].sum()) * 1000, 2)); print("[CLEAN]", json.dumps(dict(sway_rms=m(rms.median()), sway_rms95=m(rms.quantile(.95)), sway_peak=m(q[:, 1].median()), sway_peak95=m(q[:, 1].quantile(.95)), tilt=m(q[:, 2].median()), tilt95=m(q[:, 2].quantile(.95)))))
    print("[EVAL]", json.dumps(dict(task=TASK, who=who.split("/")[-2] if "/" in who else who, n=int(done.sum()), arrive=m(r[:, 0].mean()), hit=m(r[:, 1].mean()), fell=m(r[:, 2].mean()), face20=m((r[ok, 9] > .94).float().mean()), behind=m((r[ok, 9] < 0).float().mean()), timeout=m(1 - r[:, :3].amax(1).mean()),
          time_s=m(r[ok, 3].median()), speed=m((r[ok, 7] / r[ok, 3]).median()), sway_rms=m(r[ok, 4].median()), sway_peak=m(r[ok, 5].median()), sway_peak95=m(r[ok, 5].quantile(.95)), tilt=m(r[ok, 6].median()), tilt95=m(r[ok, 6].quantile(.95))), ensure_ascii=False), flush=True)
    env.close()
