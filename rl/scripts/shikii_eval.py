"""縁と敷居の成績表。どの運転も、同じ 2048 通りの道を1回ずつ。
使い方: python shikii_eval.py 名前=model.pt ... [v0.10 v0.15 v0.22 cmd retry]
v0.10 = ずっとその速さ / cmd = 頼まれた速さのまま / retry = 0.10 で進み、0.4 秒進まなければ 0.22 で押し、だめなら下がって勢いをつけ直す"""
import argparse, json, os, sys
import warp as wp
wp.config.enable_backward = False
sys.path.insert(0, "/project"); W = sys.argv[1:]; sys.argv = sys.argv[:1]
import gymnasium as gym, torch
import himori_shikii  # noqa
from isaaclab.app import add_launcher_args, launch_simulation
from isaaclab_rl.rsl_rl import RslRlVecEnvWrapper, check_rsl_rl_version, create_rsl_rl_runner, handle_deprecated_rsl_rl_cfg
from isaaclab_tasks.utils import resolve_task_config
N = 2048
ap = argparse.ArgumentParser(); add_launcher_args(ap); args = ap.parse_args([])
cfg, acfg = resolve_task_config("Himori-Shikii", "rsl_rl_cfg_entry_point")
cfg.scene.num_envs = N; cfg.seed = 11; args.device = cfg.sim.device
with launch_simulation(cfg, args):
    acfg = handle_deprecated_rsl_rl_cfg(acfg, check_rsl_rl_version())
    env = RslRlVecEnvWrapper(gym.make("Himori-Shikii", cfg=cfg), clip_actions=acfg.clip_actions); u = env.unwrapped; dev, c = u.device, u.cfg
    out = []; keep = {}
    for who in W:
        name, _, path = who.partition("="); c.know = name.startswith("K")
        if path: run = create_rsl_rl_runner(env, acfg); run.load(path); pol = run.get_inference_policy(device=dev)
        torch.manual_seed(11); torch.cuda.manual_seed_all(11)
        with torch.inference_mode(): u.reset(seed=11); obs = env.get_observations()
        h, psi, vc = u.h.clone(), u.psi.clone(), u.v_cmd.clone()
        done = torch.zeros(N, dtype=torch.bool, device=dev); r = torch.zeros(N, 5, device=dev); ac = torch.zeros(N, 5, device=dev)
        xb = torch.zeros(N, device=dev); still = torch.zeros(N, device=dev); mode = torch.zeros(N, device=dev); push = torch.zeros(N, device=dev); hitx = torch.full((N,), -9., device=dev)
        with torch.inference_mode():
            for t in range(int(c.episode_length_s * 50) + 2):
                a = torch.zeros(N, 2, device=dev); u.override = None
                if path:
                    a = pol(obs)
                    if name.endswith("R"):   # 止まったときだけ、勢いをつけ直す
                        u._state(); mv = u.x > xb + .0005; xb = torch.maximum(xb, u.x); still = torch.where(mv | (u.episode_length_buf < 60) | (mode != 0), 0., still + 1)
                        go = still > 20; back = mode == 1
                        mode = torch.where(go, 40., torch.where(mode > 0, mode - 1, torch.where(mode < 0, mode + 1, mode)))
                        mode = torch.where(back & ~mv, -50., mode); mode = torch.where((mode == -1), 60., mode)
                        u.override = torch.where(mode > 0, .22, torch.where(mode < 0, -.06, torch.nan)); push[~done] += (mode[~done] > 0).float()
                elif name.startswith("v0"): u.override = torch.full((N,), float(name[1:]), device=dev)
                elif name.startswith("retry"):
                    u._state(); mv = u.x > xb + .0005; xb = torch.maximum(xb, u.x); still = torch.where(mv | (u.episode_length_buf < 60) | (mode != 0), 0., still + 1)
                    go = still > 20; back = mode == 1
                    mode = torch.where(go, 40., torch.where(mode > 0, mode - 1, torch.where(mode < 0, mode + 1, mode)))
                    mode = torch.where(back & ~mv, -50., mode); mode = torch.where((mode == -1), 60., mode)
                    u.override = torch.where(mode > 0, .22, torch.where(mode < 0, -.06, float(name[5:] or .10))); push[~done] += (mode[~done] > 0).float()
                elif name.startswith("temae"):
                    # temae段の近く_ほか: 地図で段の場所を知っていて、近くだけゆっくり。止まったら勢いをつけ直す。速さは 0.6 m/s^2 で変える
                    vn, vf = (float(q) for q in name[5:].split("_"))
                    u._state(); mv = u.x > xb + .0005; xb = torch.maximum(xb, u.x); still = torch.where(mv | (u.episode_length_buf < 60) | (mode != 0), 0., still + 1)
                    go = still > 20; back = mode == 1
                    mode = torch.where(go, 40., torch.where(mode > 0, mode - 1, torch.where(mode < 0, mode + 1, mode)))
                    mode = torch.where(back & ~mv, -50., mode); mode = torch.where((mode == -1), 60., mode)
                    nz = torch.randn(N, device=dev) * .01; g1, g2 = c.x_heri - u.x + nz, c.x_shikii - u.x + nz
                    nr = ((g1 < .13) & (g1 > -.20)) | ((g2 < .16) & (g2 > -.23)); tgt = torch.where(nr, vn, vf)
                    hitx = torch.where(hitx < -1, 0., hitx); hitx = hitx + (tgt - hitx).clamp(-.012, .012)
                    u.override = torch.where(mode > 0, .22, torch.where(mode < 0, -.06, hitx)); push[~done] += (mode[~done] > 0).float()
                elif name.startswith("hansha"):
                    # hansha速さ_しきい値_押す速さ: ガタッ(前後に傾く速さ)を感じたら、3〜12 cm 進む間だけ押す。止まったら retry と同じ
                    v0, th, vp = (float(q) for q in name[6:].split("_"))
                    u._state(); mv = u.x > xb + .0005; xb = torch.maximum(xb, u.x); still = torch.where(mv | (u.episode_length_buf < 60) | (mode != 0), 0., still + 1)
                    gy = u.robot.data.root_ang_vel_b.torch[:, 1].abs(); hitx = torch.where((gy > th) & (u.x > hitx + .12) & (u.episode_length_buf > 60), u.x, hitx)
                    go = still > 20; back = mode == 1
                    mode = torch.where(go, 40., torch.where(mode > 0, mode - 1, torch.where(mode < 0, mode + 1, mode)))
                    mode = torch.where(back & ~mv, -50., mode); mode = torch.where((mode == -1), 60., mode)
                    q = u.x - hitx; kick = (q > .03) & (q < .12); push[~done] += kick[~done].float()
                    u.override = torch.where(mode > 0, .22, torch.where(mode < 0, -.06, torch.where(kick, vp, v0)))
                live = ~done & (u.episode_length_buf > 50)
                obs, _, dn, ex = env.step(a); dn = dn.bool(); new = dn & ~done; live &= ~new
                x = u.x; near = live & (((x - c.x_heri).abs() < .2) | ((x - c.x_shikii).abs() < .2))
                ac[:, 0] += u.a_lan.square() * near; ac[:, 1] += near; ac[:, 2] = torch.where(near, torch.maximum(ac[:, 2], u.a_lan), ac[:, 2])
                ac[:, 3] = torch.where(live, torch.maximum(ac[:, 3], u.y.abs()), ac[:, 3]); ac[:, 4] = torch.where(live, torch.maximum(ac[:, 4], u.tilt), ac[:, 4])
                if new.any(): r[new] = torch.stack((u._ok, u._fell, u._off, ~u._ok & ~u._fell & ~u._off, torch.full_like(u._ok, 1)), -1)[new].float(); r[new, 4] = t * .02; done |= new
                if done.all(): break
        ok = r[:, 0] > 0; rms = (ac[:, 0] / ac[:, 1].clamp(min=1)).sqrt(); en = ac[:, 0] * .02; m = lambda q: round(float(q), 3)
        hard = h[:, 1] > .003; d = dict(who=name, ok=m(ok.float().mean()), stuck=m(r[:, 3].mean()), fell=m(r[:, 1].mean()), off=m(r[:, 2].mean()), ok_hard=m(ok[hard].float().mean()), ok_45=m(ok[psi.abs().amax(1) > .52].float().mean()),
             time=m(r[ok, 4].median()), rms=m(rms[ok].median()), energy=m(en[ok].median()), peak=m(ac[ok, 2].median()), peak95=m(ac[ok, 2].quantile(.95)), dev_cm=m(ac[ok, 3].median() * 100), pushed=m((push > 0).float().mean()), road=m(h.sum() * 1000))
        keep[name] = (ok.cpu(), r[:, 4].cpu(), rms.cpu(), ac[:, 2].cpu()); torch.save(dict(h=h.cpu(), psi=psi.cpu(), keep=keep), os.environ.get("OUT", "/project/out/shikii_runs.pt"))
        out.append(d); print("[SHIKII]", json.dumps(d), flush=True)
    env.close()
