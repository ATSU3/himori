"""灯守を呼んだ人の前まで運転し、静かに止める。LiDAR と傾きセンサーだけを見る。"""
from __future__ import annotations

import math

import torch

from isaaclab.envs import DirectRLEnv
from isaaclab.utils.math import wrap_to_pi

FAR = 100.0


class HimoriEnv(DirectRLEnv):
    def __init__(self, cfg, render_mode=None, **kw):
        super().__init__(cfg, render_mode, **kw)
        self.robot, self.goal_obj = self.scene["robot"], self.scene["goal"]
        self.obstacles = [self.scene[f"obstacle_{i}"] for i in range(len(cfg.obstacle_radii))]
        l, _ = self.robot.find_joints("wheel_left_joint")
        r, _ = self.robot.find_joints("wheel_right_joint")
        self._wheel_ids = torch.tensor(l + r, device=self.device)
        self._lan = self.robot.find_bodies("chochin_link")[0][0]
        n, k, dev = self.num_envs, len(self.obstacles), self.device
        z = lambda *s: torch.zeros(n, *s, device=dev)  # noqa: E731
        self.radii = torch.tensor(cfg.obstacle_radii, device=dev)
        self.obs_xy = torch.full((n, k, 2), FAR, device=dev)
        self.goal_xy, self.actions, self.prev_actions, self.prev_dist = z(2), z(2), z(2), z()
        self.act_hist = z(4, 2)
        self.delay = torch.zeros(n, dtype=torch.long, device=dev)
        self.gain = torch.ones(n, 2, device=dev)
        self.hold = torch.zeros(n, dtype=torch.long, device=dev)
        self.next_push = z()
        self.v_lan = z(3)
        self.a_lan = z()
        self.fresh = torch.ones(n, dtype=torch.bool, device=dev)
        self.ep_sway2, self.ep_tilt, self.ep_path, self.ep_peak = z(), z(), z(), z()
        m = cfg.num_lidar_beams * cfg.rays_per_beam
        self._rays = (torch.arange(m, device=dev) - (cfg.rays_per_beam - 1) / 2) * (2 * math.pi / m)
        self._ok = torch.zeros(n, dtype=torch.bool, device=dev)
        self._hit = torch.zeros(n, dtype=torch.bool, device=dev)
        self._fell = torch.zeros(n, dtype=torch.bool, device=dev)
        self._friction()
        self.finished = None  # 評価用: 終わった回の記録を入れるリスト

    def _friction(self):
        """摩擦。URDF の変換では引き継がれないので、ここで台ごとに少しずつ変えて入れる。"""
        v = self.robot.root_view
        cnt = [self.robot._physics_sim_view.create_rigid_body_view(p).max_shapes for p in v.link_paths[0]]
        names = [p.rsplit("/", 1)[-1] for p in v.link_paths[0]]
        import warp as wp
        raw = v.get_material_properties()
        m = (wp.to_torch(raw) if isinstance(raw, wp.array) else raw).clone()
        i, n = 0, self.num_envs
        for name, k in zip(names, cnt):
            lo, hi = self.cfg.mu_wheel if "wheel" in name else self.cfg.mu_caster if "caster" in name else self.cfg.mu_body
            f = lo + torch.rand(n, 1, device=m.device) * (hi - lo)
            m[:, i:i + k, 0], m[:, i:i + k, 1], m[:, i:i + k, 2] = f, f * .95, 0.0
            i += k
        assert i == m.shape[1], (i, m.shape)
        ids = torch.arange(n, device="cpu", dtype=torch.int32)
        if isinstance(raw, wp.array):
            v.set_material_properties(wp.from_torch(m.contiguous(), dtype=raw.dtype), wp.from_torch(ids))
        else:
            v.set_material_properties(m, ids)

    # ---------------------------------------------------------------- 状態
    def _pose(self):
        """灯りと重箱の中心の位置と、向き。"""
        yaw = self.robot.data.heading_w.torch
        p = self.robot.data.root_pos_w.torch[:, :2] - self.scene.env_origins[:, :2]
        return p + self.cfg.body_x * torch.stack((torch.cos(yaw), torch.sin(yaw)), -1), yaw

    def _scan(self, p, yaw):
        c = self.cfg
        a = yaw[:, None] + self._rays[None]
        d = torch.stack((torch.cos(a), torch.sin(a)), -1)
        q, h, e = p[:, None], c.arena_half, 1e-6
        tx = torch.where(d[..., 0] > 0, (h - q[..., 0]) / (d[..., 0] + e), (-h - q[..., 0]) / (d[..., 0] - e))
        ty = torch.where(d[..., 1] > 0, (h - q[..., 1]) / (d[..., 1] + e), (-h - q[..., 1]) / (d[..., 1] - e))
        t = torch.minimum(tx.abs(), ty.abs())
        cen = torch.cat((self.obs_xy, self.goal_xy[:, None]), 1)
        rad = torch.cat((self.radii, torch.tensor([c.caller_radius], device=self.device)))
        m = q[:, :, None] - cen[:, None]
        b = (m * d[:, :, None]).sum(-1)
        disc = b.square() - (m * m).sum(-1) + rad.square()
        hit = -b - disc.clamp(min=0).sqrt()
        t = torch.minimum(t, torch.where((disc > 0) & (hit > 0), hit, torch.full_like(hit, FAR)).min(-1).values)
        t = t + torch.randn_like(t) * c.lidar_noise
        t = torch.where(torch.rand_like(t) < c.lidar_drop, torch.full_like(t, c.lidar_max_range), t).clamp(0, c.lidar_max_range)
        return t.view(len(p), c.num_lidar_beams, c.rays_per_beam).min(-1).values

    def _k(self):
        """練習の進み具合 0〜1。はじめは「少し止まれば合格、揺れは大目に見る」。"""
        return min(1.0, self.common_step_counter / (32 * self.cfg.ramp_iters)) if self.cfg.curriculum else 1.0

    # ---------------------------------------------------------------- 1 歩
    def _pre_physics_step(self, actions):
        c = self.cfg
        self.prev_actions = self.actions.clone()
        self.actions = actions.clamp(-1, 1)
        self.act_hist = torch.roll(self.act_hist, 1, 1)
        self.act_hist[:, 0] = self.actions
        a = self.act_hist[torch.arange(self.num_envs, device=self.device), self.delay]
        v, w, half = a[:, 0] * c.max_lin_vel, a[:, 1] * c.max_ang_vel, c.wheel_separation / 2
        self._wheel = torch.stack((v - w * half, v + w * half), -1) / c.wheel_radius * self.gain
        # ときどき、軽く押される
        self.next_push -= self.step_dt
        ids = (self.next_push <= 0).nonzero().squeeze(-1)
        if len(ids) and c.push_v > 0:
            vel = self.robot.data.root_com_vel_w.torch[ids].clone()
            vel[:, :2] += (torch.rand(len(ids), 2, device=self.device) * 2 - 1) * c.push_v
            vel[:, 3:5] += (torch.rand(len(ids), 2, device=self.device) * 2 - 1) * c.push_w
            self.robot.write_root_velocity_to_sim_index(root_velocity=vel, env_ids=ids)
            self.next_push[ids] = c.push_every_s[0] + torch.rand(len(ids), device=self.device) * (c.push_every_s[1] - c.push_every_s[0])

    def _apply_action(self):
        self.robot.set_joint_velocity_target_index(target=self._wheel, joint_ids=self._wheel_ids)

    def _get_dones(self):
        c, d = self.cfg, self.robot.data
        p, yaw = self._pose()
        self._p = p
        g = self.goal_xy - p
        self._dist = g.norm(dim=-1)
        # 顔(カメラ)が人のほうを向いているか。1 = 正面、-1 = 背中
        self._face = (g[:, 0] * torch.cos(yaw) + g[:, 1] * torch.sin(yaw)) / self._dist.clamp(min=1e-3)
        v, w = d.root_lin_vel_b.torch[:, 0], d.root_ang_vel_b.torch[:, 2]
        still = (v.abs() < c.stop_v) & (w.abs() < c.stop_w) & (self._dist > c.arrive_min) & (self._dist < c.arrive_max)
        still &= self._face > c.face_start + (c.face_cos - c.face_start) * (self._k() if c.curriculum else 1.0)
        self.hold = torch.where(still, self.hold + 1, torch.zeros_like(self.hold))
        self._in = (self._dist > c.arrive_min) & (self._dist < c.arrive_max)
        self._ok = self.hold >= (2 + round((c.hold_steps - 2) * self._k()) if c.curriculum else c.hold_steps)
        gap = (p[:, None] - self.obs_xy).norm(dim=-1) - self.radii - c.robot_radius
        self._gap = torch.minimum(gap.min(-1).values, (c.arena_half - c.robot_radius) - p.abs().max(-1).values)
        up = -d.projected_gravity_b.torch[:, 2]
        self._fell = up < c.upright_min
        self._hit = (self._gap < 0) | (self._dist < c.caller_radius + c.robot_radius)
        # 灯りの動き
        vl = d.body_lin_vel_w.torch[:, self._lan]
        a = (vl - self.v_lan) / self.step_dt
        self.a_lan = torch.where(self.fresh, torch.zeros_like(self.a_lan), a[:, :2].norm(dim=-1))
        self.v_lan, self.fresh = vl.clone(), torch.zeros_like(self.fresh)
        self.tilt = torch.rad2deg(torch.acos(up.clamp(-1, 1)))
        self.ep_sway2 += self.a_lan.square()
        self.ep_peak = torch.maximum(self.ep_peak, self.a_lan)
        self.ep_tilt = torch.maximum(self.ep_tilt, self.tilt)
        self.ep_path += v.abs() * self.step_dt
        return self._ok | self._hit | self._fell, self.episode_length_buf >= self.max_episode_length - 1

    def _get_rewards(self):
        c, d = self.cfg, self.robot.data
        prog = self.prev_dist - self._dist
        # 止まる場所より奥へ詰めても得をしない
        prog = torch.where(self._dist < 0.42, torch.zeros_like(prog), prog)
        self.prev_dist = self._dist.clone()
        sway = self.a_lan.square().clamp(max=25.0)
        rate = d.root_ang_vel_b.torch[:, :2].square().sum(-1).clamp(max=9.0)
        r = (prog * c.rew_progress + c.rew_time + (self._gap < c.near_dist).float() * c.rew_near
             + (self.actions - self.prev_actions).square().sum(-1) * c.rew_action_rate
             + (sway * c.rew_sway + rate * c.rew_tilt_rate) * (.1 + .9 * self._k())
             + self._in.float() * c.rew_slow * (.5 + .5 * self._face) ** 2 * torch.exp(-d.root_lin_vel_b.torch[:, 0].abs() / .05 - d.root_ang_vel_b.torch[:, 2].abs() / .5)
             + (-d.root_lin_vel_b.torch[:, 0] / c.max_lin_vel).clamp(0, 1) * c.rew_back
             + self._ok.float() * c.rew_arrive + (self._hit | self._fell).float() * c.rew_collision)
        self.extras.setdefault("log", {})["Metrics/sway_rms"] = self.a_lan.square().mean().sqrt()
        return r

    def _get_observations(self):
        c, d = self.cfg, self.robot.data
        p, yaw = self._pose()
        self.lidar = self._scan(p, yaw)
        g = self.goal_xy + torch.randn_like(self.goal_xy) * c.goal_noise - p
        b = wrap_to_pi(torch.atan2(g[:, 1], g[:, 0]) - yaw)
        n = lambda x, s: x + torch.randn_like(x) * s  # noqa: E731
        obs = torch.cat((
            self.lidar / c.lidar_max_range, (g.norm(dim=-1) / 4).clamp(max=1)[:, None], torch.cos(b)[:, None], torch.sin(b)[:, None],
            n(d.root_lin_vel_b.torch[:, :1] / c.max_lin_vel, .03), n(d.root_ang_vel_b.torch[:, 2:3] / c.max_ang_vel, .03),
            n(d.projected_gravity_b.torch[:, :2] * 5, .05), n(d.root_ang_vel_b.torch[:, :2], .05), self.actions), -1)
        return {"policy": obs}

    # ---------------------------------------------------------------- はじめの配置
    def _reset_idx(self, env_ids):
        ids = self.robot._ALL_INDICES if env_ids is None else env_ids
        ids = torch.as_tensor(ids, device=self.device).long()
        c, dev, n = self.cfg, self.device, len(ids)
        steps = self.episode_length_buf[ids].clamp(min=1).float()
        done = self.reset_terminated[ids] | self.reset_time_outs[ids]
        if done.any():
            log = self.extras.setdefault("log", {})
            log["Metrics/arrive"], log["Metrics/hit"] = self._ok[ids].float().mean(), self._hit[ids].float().mean()
            log["Metrics/fell"], log["Metrics/timeout"] = self._fell[ids].float().mean(), self.reset_time_outs[ids].float().mean()
            if self.finished is not None:
                self.finished.append(torch.stack((self._ok[ids].float(), self._hit[ids].float(), self._fell[ids].float(), steps * self.step_dt,
                                                  (self.ep_sway2[ids] / steps).sqrt(), self.ep_peak[ids], self.ep_tilt[ids], self.ep_path[ids]), -1)[done].cpu())
        super()._reset_idx(ids)
        R = lambda *s: torch.rand(n, *s, device=dev)  # noqa: E731
        start, yaw = (R(2) * 2 - 1) * c.spawn_half, (R() * 2 - 1) * math.pi
        cand = (R(12, 2) * 2 - 1) * c.spawn_half
        far = (cand - start[:, None]).norm(dim=-1)
        goal = cand[torch.arange(n, device=dev), torch.where(far > c.min_goal_dist, torch.rand_like(far) + 9, far).argmax(1)]
        obs = torch.full((n, len(self.obstacles), 2), FAR, device=dev)
        if c.use_obstacles:
            for k, r in enumerate(c.obstacle_radii):
                cd = (R(16, 2) * 2 - 1) * (c.arena_half - r)
                ok = (cd - start[:, None]).norm(dim=-1) > r + c.robot_radius + .2
                ok &= (cd - goal[:, None]).norm(dim=-1) > r + c.arrive_max + c.robot_radius + .1
                for j in range(k):
                    ok &= (cd - obs[:, j:j + 1]).norm(dim=-1) > r + c.obstacle_radii[j] + .36  # 通れるすき間を残す
                pick = cd[torch.arange(n, device=dev), ok.float().argmax(1)]
                obs[:, k] = torch.where(ok.any(1)[:, None], pick, torch.full_like(pick, FAR))
        self.obs_xy[ids], self.goal_xy[ids] = obs, goal
        o = self.scene.env_origins[ids]
        root = self.robot.data.default_root_pose.torch[ids].clone()
        root[:, :2] = o[:, :2] + start - c.body_x * torch.stack((torch.cos(yaw), torch.sin(yaw)), -1)
        root[:, 2] = o[:, 2] + .0125  # 縁(1.2 mm)の上でもめり込まない
        root[:, 3:7] = 0.0
        root[:, 5], root[:, 6] = torch.sin(yaw / 2), torch.cos(yaw / 2)
        self.robot.write_root_pose_to_sim_index(root_pose=root, env_ids=ids)
        self.robot.write_root_velocity_to_sim_index(root_velocity=torch.zeros(n, 6, device=dev), env_ids=ids)
        jp = self.robot.data.default_joint_pos.torch[ids].clone()
        self.robot.write_joint_position_to_sim_index(position=jp, env_ids=ids)
        self.robot.write_joint_velocity_to_sim_index(velocity=torch.zeros_like(jp), env_ids=ids)
        self._put(self.goal_obj, o, goal, c.caller_z, ids, torch.atan2(*(start - goal).flip(-1).unbind(-1)) if c.face_caller else None)
        for k, ob in enumerate(self.obstacles):
            self._put(ob, o, obs[:, k], .3, ids)
        self.prev_dist[ids] = (goal - start).norm(dim=-1)
        for t in (self.actions, self.prev_actions, self.act_hist, self.hold, self.ep_sway2, self.ep_tilt, self.ep_path, self.ep_peak, self.v_lan):
            t[ids] = 0
        self.fresh[ids] = True
        self.delay[ids] = torch.randint(c.delay_steps[0], c.delay_steps[1] + 1, (n,), device=dev)
        self.gain[ids] = c.motor_gain[0] + R(2) * (c.motor_gain[1] - c.motor_gain[0])
        self.next_push[ids] = 1.5 + R() * c.push_every_s[1]

    def _put(self, obj, o, xy, z, ids, yaw=None):
        q = torch.zeros(len(ids), 7, device=self.device)
        q[:, :2] = o[:, :2] + xy
        q[:, 2] = torch.where(xy[:, 0] >= FAR, torch.full_like(xy[:, 0], -5.0), torch.full_like(xy[:, 0], z))
        q[:, 6] = 1.0
        if yaw is not None:
            q[:, 5], q[:, 6] = torch.sin(yaw / 2), torch.cos(yaw / 2)
        obj.write_root_pose_to_sim_index(root_pose=q, env_ids=ids)
