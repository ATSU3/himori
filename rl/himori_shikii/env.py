"""道すじ (x 軸) に沿って走り、とちゅうの縁と敷居を越える。"""
from __future__ import annotations

import math

import torch

from isaaclab.envs import DirectRLEnv
from himori_nav.env import HimoriEnv

from .env_cfg import DAN_D


class ShikiiEnv(DirectRLEnv):
    _friction = HimoriEnv._friction

    def __init__(self, cfg, render_mode=None, **kw):
        super().__init__(cfg, render_mode, **kw)
        self.robot, self.dans = self.scene["robot"], (self.scene["heri"], self.scene["shikii"])
        l, _ = self.robot.find_joints("wheel_left_joint"); r, _ = self.robot.find_joints("wheel_right_joint")
        self._wheel_ids = torch.tensor(l + r, device=self.device)
        self._lan = self.robot.find_bodies("chochin_link")[0][0]
        n, dev = self.num_envs, self.device
        z = lambda *s: torch.zeros(n, *s, device=dev)  # noqa: E731
        self.actions, self.prev_actions, self.cmd, self.cmd_hist = z(2), z(2), z(2), z(2, 2)
        self.h, self.psi, self.v_cmd = z(2), z(2), z()          # [縁, 敷居] の高さと角度、頼まれた速さ
        self.v_lan, self.a3, self.a_lan, self.v_root, self.a_imu = z(3), z(3), z(), z(3), z(3)
        self.gain, self.delay = torch.ones(n, 2, device=dev), torch.zeros(n, dtype=torch.long, device=dev)
        self.buf, self.long, self.smooth, self.override = z(cfg.frames, 16), z(48, 6), z(2), None
        self.prev_x, self.ep_y, self.ep_yaw = z(), z(), z()
        self._ok = self._fell = self._off = torch.zeros(n, dtype=torch.bool, device=dev)
        self._friction()

    # 決まりどおりの運転: 道すじへ戻りながら、頼まれた速さで進む
    def base(self):
        w = (-2.5 * self.yaw - 4.0 * self.y).clamp(-1.0, 1.0)
        return torch.stack((self.v_cmd, w), -1)

    def _state(self):
        d = self.robot.data
        q = d.root_pos_w.torch[:, :2] - self.scene.env_origins[:, :2]
        self.x, self.y, self.yaw = q[:, 0], q[:, 1], d.heading_w.torch

    def _pre_physics_step(self, actions):
        """actions = 決まりどおりの運転への足し引き。"""
        c = self.cfg
        self._state()
        self.prev_actions = self.actions.clone(); self.actions = actions.clamp(-1, 1)
        self.smooth += c.smooth * (self.actions - self.smooth)
        u = self.base() + self.smooth * torch.tensor([c.act_v, c.act_w], device=self.device)
        if self.override is not None:   # 決まりどおりの運転を試すとき (NaN の台は学習した運転のまま)
            b = self.base(); b[:, 0] = self.override; u = torch.where(torch.isnan(self.override)[:, None], u, b)
        u[:, 0] = u[:, 0].clamp(-.08, c.max_lin_vel); u[:, 1] = u[:, 1].clamp(-c.max_ang_vel, c.max_ang_vel)
        # 動き出しは 0.6 m/s^2 まで
        t = self.episode_length_buf
        ramp = ((t - c.settle_steps).clamp(min=0) * self.step_dt * .6)
        u[:, 0] = torch.minimum(u[:, 0], ramp); u[:, 1] *= (t > c.settle_steps)
        self.cmd = u
        self.cmd_hist = torch.stack((u, self.cmd_hist[:, 0]), 1)
        a = self.cmd_hist[torch.arange(self.num_envs, device=self.device), self.delay]
        half = c.wheel_separation / 2
        self._wheel = torch.stack((a[:, 0] - a[:, 1] * half, a[:, 0] + a[:, 1] * half), -1) / c.wheel_radius * self.gain

    def _apply_action(self):
        self.robot.set_joint_velocity_target_index(target=self._wheel, joint_ids=self._wheel_ids)

    def _get_dones(self):
        c, d = self.cfg, self.robot.data
        self._state()
        up = -d.projected_gravity_b.torch[:, 2]
        self.tilt = torch.rad2deg(torch.acos(up.clamp(-1, 1)))
        v = d.body_lin_vel_w.torch[:, self._lan]
        early = self.episode_length_buf < c.settle_steps
        self.a3 = torch.where(early[:, None], 0., (v - self.v_lan) / self.step_dt); self.v_lan = v.clone()
        self.a_lan = self.a3.norm(dim=-1)
        vr = d.root_lin_vel_b.torch
        self.a_imu = torch.where(early[:, None], 0., (vr - self.v_root) / self.step_dt); self.v_root = vr.clone()
        self._ok = self.x > c.x_goal
        self._fell = up < c.upright_min
        self._off = (self.y.abs() > .35) | (self.yaw.abs() > 1.4)
        return self._ok | self._fell | self._off, self.episode_length_buf >= self.max_episode_length - 1

    def _get_rewards(self):
        c, d = self.cfg, self.robot.data
        prog = self.x - self.prev_x; self.prev_x = self.x.clone()
        rate = d.root_ang_vel_b.torch[:, :2].square().sum(-1).clamp(max=9.)
        r = (prog * c.rew_progress + c.rew_time + self._ok.float() * c.rew_goal + (self._fell | self._off).float() * c.rew_fail + (self.reset_time_outs & ~self._ok).float() * c.rew_stuck
             + self.a_lan.square().clamp(max=100.) * c.rew_sway + rate * c.rew_tilt_rate
             + (100 * self.y.square() * .2 + self.yaw.square()) * c.rew_path + (self.actions - self.prev_actions).square().sum(-1) * c.rew_action_rate)
        log = self.extras.setdefault("log", {}); log["Metrics/sway"] = self.a_lan.square().mean().sqrt()
        return r

    def _get_observations(self):
        d, c = self.robot.data, self.cfg
        self._state()
        n = lambda x, s: x + torch.randn_like(x) * s  # noqa: E731
        jv = d.joint_vel.torch[:, self._wheel_ids] * c.wheel_radius / c.max_lin_vel
        o = torch.cat((n(jv, .03), n(d.root_ang_vel_b.torch, .03), n(d.projected_gravity_b.torch[:, :2] * 5, .04), n(self.a_imu / 5, .05).clamp(-3, 3),
                       n(self.yaw[:, None], .02), n(self.y[:, None] * 5, .05), (self.v_cmd / c.max_lin_vel)[:, None], self.actions, (self.cmd[:, :1] / c.max_lin_vel)), -1)
        self.buf = torch.cat((o[:, None], self.buf[:, :-1]), 1)
        s = torch.cat((o[:, 3:4], o[:, 5:6], o[:, 7:8], o[:, 9:10], o[:, :2].mean(-1, keepdim=True), o[:, 15:16]), -1)   # 前後の傾く速さ・傾き・前後と上下の加速度・車輪の速さ・指令
        self.long = torch.cat((s[:, None], self.long[:, :-1]), 1)
        k = torch.zeros(self.num_envs, 3, device=self.device)
        if c.know:
            g = torch.stack((c.x_heri - self.x, c.x_shikii - self.x), -1); i = (g[:, 0] < -.13).long(); r = torch.arange(len(i), device=self.device)
            k = torch.stack((n(g[r, i], .01).clamp(-.3, .3) * 5, self.psi[r, i], torch.ones_like(self.x)), -1)
        return {"policy": torch.cat((self.buf.flatten(1), self.long.view(-1, 16, 3, 6).mean(2).flatten(1), k), -1)}

    def _reset_idx(self, env_ids):
        ids = torch.as_tensor(self.robot._ALL_INDICES if env_ids is None else env_ids, device=self.device).long()
        dn = self.reset_terminated[ids] | self.reset_time_outs[ids]
        if dn.any():
            log = self.extras.setdefault("log", {})
            k = ids[dn]
            log["Metrics/ok"], log["Metrics/stuck"], log["Metrics/fell"], log["Metrics/off"] = self._ok[k].float().mean(), (self.reset_time_outs[k] & ~self._ok[k]).float().mean(), self._fell[k].float().mean(), self._off[k].float().mean()
        super()._reset_idx(ids)
        c, dev, n = self.cfg, self.device, len(ids)
        U = lambda lo, hi, *s: lo + torch.rand(n, *s, device=dev) * (hi - lo)  # noqa: E731
        if not c.grid:
            self.h[ids] = torch.stack((U(*c.h_heri), U(*c.h_shikii)), -1)
            self.psi[ids] = U(-c.psi, c.psi, 2)
            self.v_cmd[ids] = U(*c.v_cmd)
        o = self.scene.env_origins[ids]
        for k, (b, x) in enumerate(zip(self.dans, (c.x_heri, c.x_shikii))):
            p = torch.zeros(n, 7, device=dev)
            p[:, 0], p[:, 1] = o[:, 0] + x, o[:, 1]
            hh = self.h[ids, k]
            p[:, 2] = o[:, 2] + torch.where(hh > 0, hh - DAN_D / 2, torch.full_like(hh, -1.))
            p[:, 5], p[:, 6] = torch.sin(self.psi[ids, k] / 2), torch.cos(self.psi[ids, k] / 2)
            b.write_root_pose_to_sim_index(root_pose=p, env_ids=ids)
        root = self.robot.data.default_root_pose.torch[ids].clone()
        yaw = torch.zeros(n, device=dev) if c.grid else U(-.15, .15)
        root[:, :2] = o[:, :2]; root[:, 2] = o[:, 2] + .0105
        root[:, 3:7] = 0.; root[:, 5], root[:, 6] = torch.sin(yaw / 2), torch.cos(yaw / 2)
        self.robot.write_root_pose_to_sim_index(root_pose=root, env_ids=ids)
        self.robot.write_root_velocity_to_sim_index(root_velocity=torch.zeros(n, 6, device=dev), env_ids=ids)
        jp = self.robot.data.default_joint_pos.torch[ids].clone()
        self.robot.write_joint_position_to_sim_index(position=jp, env_ids=ids)
        self.robot.write_joint_velocity_to_sim_index(velocity=torch.zeros_like(jp), env_ids=ids)
        self.actions[ids] = 0; self.prev_actions[ids] = 0; self.cmd[ids] = 0; self.cmd_hist[ids] = 0; self.buf[ids] = 0; self.long[ids] = 0; self.smooth[ids] = 0
        self.v_lan[ids] = 0; self.v_root[ids] = 0; self.a_imu[ids] = 0; self.prev_x[ids] = 0
        self.gain[ids] = U(*c.motor_gain, 2)
        self.delay[ids] = torch.randint(c.delay_steps[0], c.delay_steps[1] + 1, (n,), device=dev)
