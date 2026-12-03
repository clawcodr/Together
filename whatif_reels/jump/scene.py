"""Blender (bpy) shot direction + renderer for the 'twice as high' jump reel.

python3 scene.py --beat 5 --out frames/            render every frame of beat 5
python3 scene.py --beat 5 --still 0.5 --out x.png  render one frame (fraction of the beat)
Each beat's `shot` names a set + camera move + gag (see SHOTS below).
"""
import argparse, math, os, random, sys
import bpy
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lib
from lib import (mat, srgb, box_mesh, empty, ico, cone, sun, world_gradient, dof, camera, rod, point, emit_mat, glass_mat,
                 smooth, lerp, wob, shake, orbit, facing)
from chars import Char, GUY, FRIEND, NEIGH, ASTRO, PILOT, DIVER1, DIVER2, hold_ball, basketball, pigeon, paraglider, balloon
import sets
from sets import RIM
from beats import BEATS, FPS, R, height, hang_time

STREET = {"intro", "street_wide", "street_low", "rim", "window", "pigeon", "land", "reveal_city", "filming", "topdown",
          "bird", "crater", "reveal_sky", "boom", "night", "epilogue"}
SKY = {"paraglider", "skydivers", "plane", "balloon", "fire"}
SPACE = {"reveal_space", "space", "iss", "snack", "bored", "selfie", "call", "sats", "moon_near"}
HIGH = {"reveal_city", "topdown", "bird", "reveal_sky"}
GUYPOS = (1.9, 2.6, .08)


def jz(t, t0, h, t_air):
    """Parabolic jump height; returns (z, u) with u<0 before takeoff, u>1 after landing."""
    u = (t - t0) / t_air
    if u < 0 or u > 1:
        return 0.0, u
    return 4 * h * u * (1 - u), u


def flail(t, k=1.0, amp=1.0):
    return dict(arm_side=2.2 + .5 * amp * math.sin(t * 22 * k), arm_fwd=.4 * amp * math.sin(t * 17 * k),
                legs=(.6 * amp * math.sin(t * 19 * k), -.6 * amp * math.sin(t * 19 * k)), mouth=2.2, eyes=1.45, brow=1.0)


def talk(t, a, b, base=1.0, open_=1.9):
    """Mouth value for a line spoken between a and b."""
    if a <= t <= b:
        return open_ if int(t * 9) % 2 else base + .2
    return base


def blink(t, seed=0.0):
    return .1 if ((t + seed) % 2.6) < .09 else 1.0


class Shot:
    def __init__(self, beat, rng):
        self.b, self.rng, self.kind = beat, rng, beat["shot"]
        self.cuts = []

    # ------------------------------------------------------------ helpers
    def cam_set(self, pos, tgt, lens=None, focus=None):
        self.cam.location = pos
        self.tgt.location = tgt
        if lens: self.cam.data.lens = lens
        self.focus.location = focus if focus is not None else tgt

    def new_cam(self, lens=35, fstop=4.0):
        self.cam, self.tgt = camera(lens)
        self.focus = empty("focus")
        dof(self.cam, self.focus, fstop)

    def guy(self, loc=GUYPOS, rotz=-1.3, ball=True):
        g = Char("guy", GUY, loc, rotz=rotz)
        if ball: hold_ball(g)
        self.g = g
        return g

    def space_env(self, h, rr=3000.0):
        world_gradient((0, 0, 0), (0, 0, 0), 1.0, stars=True)
        sun((-0.6, -0.6, 0.5), 5.0)
        fill = bpy.data.lights.new("fill", "SUN"); fill.energy = .45; fill.color = (.6, .7, 1)
        fo = bpy.data.objects.new("fill", fill); bpy.context.scene.collection.objects.link(fo)
        fo.rotation_euler = Euler((math.radians(-60), 0, math.radians(30)))
        dist = rr * (R + h) / R
        u = min(1, max(0, math.log(h / 131e3) / math.log(30000e3 / 131e3)))
        lo, hi = Vector((0.15, 0.45, -1)).normalized(), Vector((0.5, 0.85, -0.42)).normalized()
        d = lo.lerp(hi, u).normalized()
        self.edir = d
        self.earth = sets.earth(rr, tuple(d * dist))
        self.earth.rotation_euler = (0.3, 0.2, (self.b["n"] or 0) * .15)

    def sky_env(self, h, clouds_z=(1800, 3200)):
        t = min(1, math.log2(h / 1000) / 6)
        hor = [srgb("#d6e6f5"), srgb("#9cc0e6"), srgb("#6c8fc0")]
        zen = [srgb("#4f8fdc"), srgb("#1d3f8f"), srgb("#02040d")]
        hz = lerp(hor[0], hor[1], t * 2) if t < .5 else lerp(hor[1], hor[2], (t - .5) * 2)
        zn = lerp(zen[0], zen[1], t * 2) if t < .5 else lerp(zen[1], zen[2], (t - .5) * 2)
        lib.HAZE = (hz, 300, 6000, .55) if h < 3000 else None
        world_gradient(hz, zn, 1.2, stars=t > .7)
        sun((-0.35, -0.75, 0.55), 5.5, (1, .92, .8), 2.0)
        sets.ground_far()
        sets.clouds(self.rng, 140, 30000, clouds_z)

    # ------------------------------------------------------------ setup
    def setup(self):
        k, b, rng = self.kind, self.b, self.rng
        lib.HAZE = None
        if k in STREET:
            mode = "night" if k == "night" else "dawn" if k == "epilogue" else "day"
            if k in HIGH:
                lib.HAZE = (srgb("#e3e9ef"), 80, 2500, .62) if k != "reveal_sky" else (srgb("#dde7f1"), 150, 4500, .72)
            elif mode == "night":
                lib.HAZE = (srgb("#1b2440"), 40, 500, .6)
            elif mode == "dawn":
                lib.HAZE = (srgb("#f3c9a8"), 40, 450, .55)
            else:
                lib.HAZE = (srgb("#e6e9ec"), 35, 420, .55)
            self.hoop = sets.build_street(rng, mode, peds=k not in ("night", "epilogue"), city=k in HIGH or k == "filming")
            if k in HIGH:
                sets.ground_far()
            if k == "reveal_sky":
                sets.clouds(rng, 70, 7000, (650, 1150))
        elif k in SKY:
            self.sky_env(b["h"])
        elif k in SPACE:
            self.space_env(b["h"])
        getattr(self, "setup_" + k)()

    # ------------------------------------------------------------ STREET SHOTS
    def setup_intro(self):
        self.guy()
        self.friend = Char("fr", FRIEND, (0.4, 3.7, .08), rotz=-0.9)
        self.new_cam(28, 2.2)
        self.cuts = [2.1]

    def upd_intro(self, t):
        g, f = self.g, self.friend
        g.pose(arm_side=.12, mouth=talk(t, 2.35, 2.85), smile=.5, eyes=.8 if t > 2.1 else blink(t), brow_ang=-.2, brow=.2)
        f.pose(arm_side=.12, arm_fwd=1.0 if .4 < t < 1.6 else .15, arm_fwd_l=.1, mouth=talk(t, .25, 1.85), brow=.6,
               brow_ang=-.15, smile=.4, eyes=blink(t, 1), head_turn=.25, look=(.6, 0))
        if t < 2.1:
            u = t / 2.1
            face = Vector((0.4, 3.7, 2.04))
            gh = Vector((1.9, 2.6, 1.95))
            self.cam_set(Vector((-1.25, 3.0, 2.0)).lerp(Vector((-.95, 3.1, 2.02)), u) + Vector(wob(t, .015)),
                         face.lerp(gh, .3), 28, face)
        else:
            u = (t - 2.1) / 1.5
            fd = Vector((math.sin(-1.3), -math.cos(-1.3), 0))
            face = Vector((1.9, 2.6, 2.0))
            pos = face + fd * (1.55 - .35 * smooth(u)) + Vector((0, 0, -.5)) + Vector((-fd.y, fd.x, 0)) * .25
            self.cam_set(pos + Vector(wob(t, .01)), face + Vector((0, 0, .25)), 30, face)

    def setup_street_wide(self):
        self.guy()
        self.friend = Char("fr", FRIEND, (0.4, 3.7, .08), rotz=-0.9)
        self.new_cam(32, 3.5)

    def street_jump(self, t, t0=.3):
        b, g = self.b, self.g
        h = b["h"]
        t_air = b["hang"]
        z, u = jz(t, t0, h, t_air)
        g.root.location = (GUYPOS[0], GUYPOS[1], GUYPOS[2] + z)
        if u < 0:
            c = smooth(t / t0)
            g.pose(arm_side=.12 - .5 * c, arm_fwd=-.6 * c, squash=1 - .18 * c, lean=.1 * c, eyes=.9, brow_ang=-.2)
        elif u <= 1:
            g.pose(arm_side=2.6 if u < .6 else 1.6, legs=(.3, -.2), squash=1.05, mouth=1.4, smile=.6, eyes=1.1)
        else:
            k = min(1, (u - 1) * t_air / .25)
            g.pose(arm_side=1.0 - .8 * smooth(k), squash=.85 + .15 * smooth(k), smile=.6, eyes=blink(t))
        return z, u

    def upd_street_wide(self, t):
        self.street_jump(t)
        self.friend.pose(arm_side=-.35, arm_fwd=1.35, arm_fwd_l=1.35, brow=-.3, mouth=.8, eyes=.85, head_turn=.2)
        u = t / self.b["dur"]
        self.cam_set((-6.6 + .5 * u, -.1 + .2 * u, 1.45), (2.0, 2.9, 1.55), 32, (1.9, 2.6, 1.6))

    def setup_street_low(self):
        self.guy()
        self.friend = Char("fr", FRIEND, (0.4, 3.7, .08), rotz=-0.9)
        self.new_cam(22, 2.8)

    def upd_street_low(self, t):
        z, u = self.street_jump(t)
        self.friend.pose(arm_side=-.35, arm_fwd=1.35, arm_fwd_l=1.35, brow=.3, mouth=1.1, eyes=1.0, head_turn=.3,
                         head_tilt=-.2 * (0 < u < 1))
        self.cam_set((0.0 + .25 * t, -0.4, .32), (2.1, 2.7, 1.7 + .3 * z), 22, (1.9, 2.6, 1.6 + z))

    def setup_rim(self):
        self.guy((2.6, 2.98, .08), rotz=math.pi / 2)
        self.friend = Char("fr", FRIEND, (0.4, 3.7, .08), rotz=facing(2.2, -.72))
        self.new_cam(26, 3.2)
        self.cuts = [1.5]

    def upd_rim(self, t):
        g, f = self.g, self.friend
        j = t if t < .45 else (.45 + .3 * (t - .45) if t < 1.5 else .765 + (t - 1.5))
        t_air = hang_time(2.0)
        z, u = jz(j, .05, 2.0, t_air)
        hang0, hang1 = 1.92, 2.45
        if hang0 <= t < hang1:   # hanging off the rim
            sw = math.sin((t - hang0) * 9) * math.exp(-(t - hang0) * 3)
            g.root.location = (2.6, 2.98, .8 + .04 * sw)
            g.pose(arm_fwd_l=3.0, arm_side=.4 + .2 * sw, legs=(.3 * sw, -.3 * sw), mouth=1.6, smile=.8, eyes=1.1, brow=.6)
            self.hoop["piv"].rotation_euler = (0, -.05 - .04 * sw, 0)
        else:
            zz = z if t < hang0 else max(0.0, .8 - 4.9 * (t - hang1) ** 2)
            g.root.location = (2.6, 2.98, .08 + zz)
            g.pose(arm_fwd_l=2.9, arm_side=.3, legs=(.35, -.25), squash=1.05, mouth=1.5, smile=.7, eyes=1.2, brow=.5)
            self.hoop["piv"].rotation_euler = (0, 0, 0)
        if t < 1.5:
            u2 = smooth(t / 1.5)
            self.cam_set((1.45 + .2 * u2, -1.5, 2.3 + .7 * u2), (2.5, 2.9, 3.0 + .9 * u2), 26, (2.6, 2.98, 3.6))
        else:
            k = t - 1.5
            f.pose(arm_side=.15, arm_fwd=.3 + .9 * smooth(k / .3), arm_fwd_l=.2, mouth=talk(t, 1.55, 2.6, 2.0, 2.4),
                   eyes=1.55, brow=1.1, head_tilt=-.35, look=(.5, .6))
            face = Vector((0.4, 3.7, 2.02))
            self.cam_set((1.62 - .08 * k, 3.05 + .03 * k, 1.85), face + Vector((0, 0, .05)), 32, face)

    def setup_window(self):
        self.WX = 8.0
        sets.window_bay(self.WX, 5.7)
        self.nb = Char("nb", NEIGH, (self.WX, 5.08, 3.97), rotz=.15, long_hair=True)
        self.mug = box_mesh("mug", [(0, -.06, -.85, .14, .14, .18)], mat("mugw", srgb("#f4f4f4"), .4), self.nb.arms[0])
        self.guy((self.WX - .15, 2.85, .08), rotz=math.pi)
        self.new_cam(30, 4.5)

    def upd_window(self, t):
        g, nb = self.g, self.nb
        z, u = jz(t, .3, 4.0, self.b["hang"])
        g.root.location = (self.WX - .15, 2.85, .08 + z)
        if u < 0:
            g.pose(squash=.85, arm_side=-.3)
        elif u <= 1:
            wave = 2.5 + .35 * math.sin(t * 13)
            g.pose(arm_side=.5, arm_side_l=wave, legs=(.25, -.15), smile=1.0, eyes=1.1, brow=.6, head_turn=-.15)
        else:
            g.pose(squash=.85)
        sip = t < .85
        shock = t > .9
        nb.pose(arm_fwd=1.9 if sip else .5, arm_side=.1, arm_fwd_l=.1, mouth=talk(t, 1.15, 1.75, 1.0, 2.6) if shock else 1.0,
                eyes=1.65 if shock else blink(t), brow=1.0 if shock else 0, brow_ang=-.35 if t > 1.15 else 0,
                head_tilt=-.12 if shock else .1, look=(0, .3) if shock else (0, -.3))
        uu = smooth(min(1, t / 1.3))
        self.cam_set((10.3 - .4 * uu, -0.3 + .5 * uu, 4.7 + .9 * uu), (8.0, 4.6, 5.25 + .4 * uu), 30, (self.WX, 5.08, 5.95))

    def setup_pigeon(self):
        self.pg, self.pgh, self.pgw = pigeon("pg", (1.0, 5.6, 9.0), -math.pi / 2, 1.15)
        self.guy((1.9, 2.4, .08), rotz=math.pi)
        self.new_cam(40, 3.2)

    def upd_pigeon(self, t):
        g = self.g
        z, u = jz(t, -.35, 8.0, self.b["hang"])
        g.root.location = (1.9, 2.4, .08 + z)
        g.pose(arm_side=.6 + .2 * math.sin(t * 3), legs=(.2, -.1), eyes=.85 if t < 1.3 else 1.2, mouth=1.0, head_turn=.35,
               brow=-.2, look=(-.6, 0))
        # pigeon tracks him, then turns to camera
        head_z = .08 + z + 1.9
        look_guy = -1.15 + .15 * max(-1, min(1, (head_z - 9.5)))
        if t < 1.9:
            self.pgh.rotation_euler = (.3 * max(-1, min(1, (head_z - 9.6) / 2)), 0, look_guy + .06 * math.sin(t * 20) * (t > 1.0))
        else:
            k = smooth((t - 1.9) / .2)
            self.pgh.rotation_euler = (0, 0, lerp(look_guy, 1.35, k))
        self.pg.location = (1.0, 5.6, 9.0 + .01 * abs(math.sin(t * 6)))
        uu = smooth(max(0, (t - 1.85) / .75))
        pos = Vector((-0.2, 7.4, 9.5)).lerp(Vector((0.15, 7.05, 9.42)), uu)
        tgt = Vector((1.45, 3.3, 9.85)).lerp(Vector((1.0, 5.6, 9.35)), uu)
        foc = Vector((1.0, 5.6, 9.35)) if (t > 1.8 or t < .2) else Vector((1.9, 2.4, head_z))
        self.cam_set(pos, tgt, lerp(32, 50, uu), foc)

    def setup_land(self):
        self.guy()
        self.friend = Char("fr", FRIEND, (0.4, 3.7, .08), rotz=-0.9)
        crk = mat("crack", srgb("#1e1f24"))
        self.cracks = box_mesh("cracks", [(math.cos(a) * 1.0, math.sin(a) * 1.0, 0, 2.0, .07, .006) for a in [k * 1.07 for k in range(6)]],
                               crk, loc=(1.9, 2.6, .083))
        for i, p in enumerate(self.cracks.data.vertices): pass
        self.cracks.rotation_euler = (0, 0, 0)
        for p in self.cracks.data.polygons: pass
        self.dust = [box_mesh(f"d{k}", [(0, 0, 0, 1, 1, 1)], mat("dust", srgb("#cfc8b8"), 1.0)) for k in range(14)]
        self.new_cam(22, 3.2)

    def upd_land(self, t):
        g, ti = self.g, .45
        if t < ti:
            dt = ti - t
            z = 17.7 * dt + 4.9 * dt * dt
            g.pose(arm_side=2.8, legs=(.3, -.2), mouth=2.2, eyes=1.5, brow=1)
        else:
            z = 0
            k = t - ti
            wob_ = .18 * math.sin(k * 38) * math.exp(-k * .8)
            if t < 1.45:
                g.pose(arm_side=1.3 + .4 * math.sin(k * 7), squash=.62 + .25 * smooth(k / .6), legs=(wob_, -wob_), mouth=1.8,
                       eyes=1.5 if k < .4 else 1.25, brow_ang=.45, brow=.6, lean=.15)
            else:
                g.pose(arm_side=.3, arm_fwd=1.3, squash=.9 + .05 * math.sin(k * 30), legs=(wob_, -wob_), mouth=talk(t, 1.5, 2.45, 1.0, 1.6),
                       smile=.6, eyes=1.25 + .25 * (int(t * 5) % 2), brow_ang=.4, brow=.4, lean=.1)
        g.root.location = (GUYPOS[0], GUYPOS[1], GUYPOS[2] + z)
        self.cracks.scale = (1, 1, 1) if t >= ti else (.001, .001, .001)
        for i, d in enumerate(self.dust):
            a = i / len(self.dust) * 6.283
            if t < ti:
                d.location = (0, 0, -20)
            else:
                k = t - ti
                r = .5 + 2.6 * (1 - math.exp(-k * 3))
                d.location = (1.9 + math.cos(a) * r, 2.6 + math.sin(a) * r, .15 + .5 * k * math.exp(-k))
                s = .35 * max(0, 1 - k / 1.8) * (1 + .3 * (i % 3))
                d.scale = (s, s, s * .7)
        self.friend.pose(arm_side=.15, arm_fwd=.4, mouth=2.0 if t > ti else 1, eyes=1.5 if t > ti else 1, brow=1, head_tilt=-.3 if t < ti else 0)
        sh = shake(t, ti, .12, 5)
        uu = smooth(max(0, (t - .6) / 2))
        pos = Vector((-1.35, 0.55, .3)).lerp(Vector((-.6, 1.0, .45)), uu) + Vector(sh)
        tgt = Vector((1.9, 2.6, 1.0 + (3.0 if t < ti else 0) * (1 - t / ti)))
        self.cam_set(pos, tgt, 22, (1.9, 2.6, 1.0))

    def apex(self, t, tm):
        """Height near apex of current jump (real gravity), centred at time tm."""
        return self.b["h"] - 4.9 * (t - tm) ** 2

    def setup_reveal_city(self):
        self.guy()
        self.friend = Char("fr", FRIEND, (0.4, 3.7, .08), rotz=facing(1.5, -1.1))
        self.new_cam(28, 5.6)

    def upd_reveal_city(self, t):
        g = self.g
        z = self.apex(t, 1.0)
        g.root.location = (1.9, 2.6, z)
        if t < .9:
            g.pose(**flail(t, .6, .6))
        else:
            g.pose(arm_side=1.6 + .2 * math.sin(t * 5), arm_fwd=.3, legs=(.2, -.2), head_tilt=.55, eyes=1.6, look=(0, -1),
                   mouth=1.9, brow=1.0, brow_ang=.35)
        self.friend.pose(arm_side=.15, arm_fwd=.9, head_tilt=-.8, mouth=2.0, eyes=1.4)
        face = Vector((1.9, 2.6, z + 1.95))
        yaw0 = math.atan2(-math.cos(-1.3), math.sin(-1.3))  # direction he faces
        u = smooth((t - .55) / 1.7)
        d = 1.45 * (42 / 1.45) ** u
        pos = orbit(face, d, yaw0 + .55 * u, .05 + .5 * u)
        tgt = face.lerp(Vector((1.9, 2.6, z * .45)), u * .3)
        self.cam_set(Vector(pos) + Vector(wob(t, .02)), tgt, 28, face)

    def setup_filming(self):
        self.guy(rotz=facing(-15.9, -10.6))
        self.new_cam(16, 32)
        self.cam.data.dof.use_dof = False

    def upd_filming(self, t):
        g = self.g
        z = self.apex(t, 1.1)
        g.root.location = (1.9, 2.6, z)
        if t < 1.1:
            g.pose(**flail(t, .6, .7))
        else:
            g.pose(arm_side=.4, arm_side_l=2.5 + .35 * math.sin(t * 12), head_tilt=.6, lean=.25, smile=1, eyes=1.1, brow=.5,
                   legs=(.2, -.1))
        zoom = smooth((t - .35) / .9)
        lens = 16 * (190 / 16) ** zoom
        base = Vector((-14, -8, 1.6))
        aim = Vector((1.9, 2.6, z + 1.0))
        d = (aim - base).length
        jit = Vector(wob(t * 2.5, .0022 * d * min(1, lens / 60)))
        self.cam_set(base + Vector(wob(t, .02)), lerp(Vector((-4, -2, 30)), aim, smooth(t / .5)) + jit, lens)

    def setup_topdown(self):
        self.guy()
        self.friend = Char("fr", FRIEND, (0.4, 3.7, .08), rotz=facing(1.5, -1.1))
        self.new_cam(24, 11)

    def upd_topdown(self, t):
        g = self.g
        z = self.apex(t, 1.0)
        g.root.location = (1.9, 2.6, z)
        p = flail(t, .7)
        p.update(lean=-1.25, head_tilt=-.3)
        g.pose(**p)
        self.friend.pose(arm_side=2.6 + .4 * math.sin(t * 14), head_tilt=-.9, mouth=talk(t, .3, 1.3, 1.2, 2.3), eyes=1.4)
        c = Vector((1.9, 2.6, z + 1.0))
        pos = orbit(c, 4.8, .3 + .35 * t, 1.25)
        self.cam_set(Vector(pos), c + Vector((0, 0, -1.0)), 24, c)

    def setup_bird(self):
        self.guy(rotz=-1.3)
        self.pg, self.pgh, self.pgw = pigeon("bird", (0, 0, 0), -1.3, 1.25)
        self.new_cam(30, 5.6)

    def upd_bird(self, t):
        g = self.g
        z = self.apex(t, 1.1)
        g.root.location = (1.9, 2.6, z)
        g.pose(arm_side=1.5 + .15 * math.sin(t * 4), arm_side_l=1.5 + .15 * math.sin(t * 4 + 1), legs=(.15, -.1), head_turn=.5,
               eyes=1.15, smile=.6, brow=.3, look=(.8, 0))
        flap = t < 1.55
        bp = Vector((1.9 - .96, 2.6 + 1.14, z + 1.25))
        if not flap:
            k = t - 1.55
            bp += Vector((0, 0, -4.9 * k * k))
        self.pg.location = bp
        self.pg.rotation_euler = (0 if flap else .5 * (t - 1.55), 0, -1.3 + .9)
        for i, w in enumerate(self.pgw):
            w.rotation_euler = (0, (1 if i == 0 else -1) * (.9 * math.sin(t * 26) if flap else .05), 0)
        self.pgh.rotation_euler = (0, 0, -1.2 if t < .9 else (1.2 if t < 1.35 else 0.0))
        c = Vector((1.9, 2.6, z + 1.5)).lerp(bp, .3)
        pos = orbit(c, 4.2, -2.45 + .25 * t, -.12)
        self.cam_set(Vector(pos) + Vector(wob(t, .03)), c, 30, c)

    def setup_crater(self):
        self.guy()
        self.friend = Char("fr", FRIEND, (-1.2, 4.2, .08), rotz=facing(1, -.4))
        rng = self.rng
        self.crater = cone("crater", .5, .5, 1.0, mat("craterm", srgb("#2a2622"), 1.0), 18, cap=True)
        self.crater.location = (1.9, 2.6, .09)
        rub = [(math.cos(a) * 3.0, math.sin(a) * 3.0, .25, rng.uniform(.3, .9), rng.uniform(.3, .9), rng.uniform(.25, .6))
               for a in [k / 22 * 6.283 for k in range(22)]]
        self.rubble = box_mesh("rubble", rub, mat("sidewalk", (0, 0, 0)), loc=(1.9, 2.6, 0), bevel=.04)
        self.cracks = box_mesh("cracks", [(math.cos(a) * 4.5, math.sin(a) * 4.5, 0, 5.0, .1, .02) for a in [k * .9 for k in range(7)]],
                               mat("crack", srgb("#1e1f24")), loc=(1.9, 2.6, .1))
        dm = mat("dust", srgb("#cfc8b8"), 1.0)
        self.dust = [(box_mesh(f"dust{k}", [(0, 0, 0, 1, 1, 1)], dm), k / 26 * 6.283, rng.uniform(.6, 1.2)) for k in range(26)]
        self.trail = cone("trail", .5, .05, 1.0, emit_mat("trailm", srgb("#ff7a1a"), 3.5), 8)
        self.new_cam(24, 4)
        self.cuts = [1.25]

    def upd_crater(self, t):
        g, ti = self.g, .7
        if t < ti:
            z = 70 * (1 - t / ti)
            g.root.location = (1.9, 2.6, .08 + z)
            g.root.rotation_euler = (0, 0, -1.3)
            g.pose(arm_side=2.9, legs=(.1, -.1), mouth=2.4, eyes=1.7, brow=1.2, squash=1.1)
            self.trail.location = (1.9, 2.6, .08 + z + 3.3)
            self.trail.scale = (1.2, 1.2, 5)
        else:
            k = t - ti
            g.root.location = (1.9, 2.6, -.55)
            self.trail.location = (0, 0, -50)
            thumbs = t > 1.75
            g.pose(arm_side=.4, arm_fwd=2.7 if thumbs else .4, squash=.75 + .25 * smooth(k / .5), mouth=1.3, smile=.7,
                   eyes=.6 if not thumbs else .75, brow_ang=.3, head_tilt=-.2)
        sz = 0.001 if t < ti else 5.2
        self.crater.scale = (sz, sz, .06)
        self.rubble.scale = (1, 1, 0.001 if t < ti else 1)
        self.cracks.scale = (1, 1, 1) if t >= ti else (.001, .001, .001)
        for ob, a, sp in self.dust:
            if t < ti:
                ob.location = (0, 0, -50)
            else:
                k = t - ti
                r = 2 + 9 * sp * (1 - math.exp(-k * 3))
                ob.location = (1.9 + math.cos(a) * r, 2.6 + math.sin(a) * r * .7, .4 + 2.2 * sp * k * math.exp(-k))
                s = (.5 + .9 * k) * sp * max(0, 1 - k / 2.5)
                ob.scale = (s, s, s * .7)
        self.hoop["piv"].rotation_euler = (0, .08 * math.sin((t - ti) * 14) * math.exp(-(t - ti) * 2) if t > ti else 0, 0)
        self.friend.pose(arm_side=2.7 if t > ti else .2, mouth=2.3 if t > ti else 1, eyes=1.6 if t > ti else 1, brow=1,
                         lean=-.25 if t > ti else 0)
        sh = shake(t, ti, .45, 4)
        if t < 1.25:
            u = smooth(t / ti)
            self.cam_set(Vector((-9.5, -1.5, 1.3)) + Vector(sh), Vector((1.9, 2.6, 26 * (1 - u) + 1.0)), 24, (1.9, 2.6, 1.5))
        else:
            k = t - 1.25
            self.cam_set(Vector((-2.2 + .2 * k, .7, 1.5)) + Vector(sh) * .3, Vector((1.9, 2.6, .5)), 30, (1.9, 2.6, .6))

    def setup_reveal_sky(self):
        self.guy()
        self.new_cam(28, 4)

    def upd_reveal_sky(self, t):
        g = self.g
        z = self.apex(t, 1.2)
        g.root.location = (1.9, 2.6, z)
        if t < 1.35:
            g.pose(arm_side=.2, arm_fwd=.2, arm_fwd_l=2.0, head_tilt=.35, mouth=talk(t, .25, 1.3, 1.2, 2.2), smile=1, eyes=1.35,
                   brow=.8, look=(0, -.6))
        else:
            g.pose(arm_side=1.4 + .2 * math.sin(t * 6), legs=(.2, -.2), smile=.8, eyes=1.1)
        face = Vector((1.9, 2.6, z + 1.95))
        yaw0 = math.atan2(-math.cos(-1.3), math.sin(-1.3))
        u = smooth((t - 1.2) / 1.6)
        d = 1.5 * (55 / 1.5) ** u
        pos = orbit(face, d, yaw0 - .1 + .5 * u, .02 + .3 * u)
        self.cam_set(Vector(pos) + Vector(wob(t, .015)), face + Vector((0, 0, -.12 * d * u)), 28, face)

    def setup_boom(self):
        self.guy(rotz=facing(-1.5, 1.1))
        self.friend = Char("fr", FRIEND, (0.4, 3.7, .08), rotz=facing(1.5, -1.1))
        vm = glass_mat("vapor", (1, 1, 1), .45)
        ring = [(math.cos(a), math.sin(a), 0, .35, .35, .3) for a in [k / 32 * 6.283 for k in range(32)]]
        self.ring = box_mesh("ring", ring, vm, loc=(1.9, 2.6, .3), bevel=.1)
        self.vcone = cone("vcone", .1, 1.6, 2.6, vm, 16)
        self.trail = cone("vtrail", .8, .8, 1.0, glass_mat("trailv", (1, 1, 1), .75), 12)
        dm = mat("dust", srgb("#cfc8b8"), 1.0)
        self.dust = [box_mesh(f"bd{k}", [(0, 0, 0, 1, 1, 1)], dm) for k in range(18)]
        self.new_cam(26, 3.2)

    def upd_boom(self, t):
        g, f, tl = self.g, self.friend, .7
        if t < tl:
            c = smooth(t / tl)
            g.root.location = GUYPOS
            g.pose(arm_side=.12 - .6 * c, arm_fwd=-.7 * c, squash=1 - .25 * c, lean=.15 * c, eyes=.7, brow_ang=-.45, brow=-.3,
                   mouth=.8)
            g.body.location = (.02 * math.sin(t * 80) * c, 0, 0)
        else:
            g.root.location = (1.9, 2.6, 343 * (t - tl))
        k = t - tl
        self.ring.scale = (0.001,) * 3 if k < 0 else (1.2 + 26 * k, 1.2 + 26 * k, 1 + 2 * k)
        self.ring.location = (1.9, 2.6, .3 + .4 * max(0, k))
        self.vcone.location = (1.9, 2.6, 1.0) if 0 <= k < .12 else (0, 0, -99)
        self.vcone.rotation_euler = (math.pi, 0, 0)
        if k >= 0:
            L = min(400, 343 * k)
            self.trail.location = (1.9, 2.6, L / 2)
            self.trail.scale = (1 + 2 * k, 1 + 2 * k, L)
        else:
            self.trail.location = (0, 0, -99)
        for i, d in enumerate(self.dust):
            a = i / len(self.dust) * 6.283
            if k < 0:
                d.location = (0, 0, -50)
            else:
                r = 1 + 7 * (1 - math.exp(-k * 2.5))
                d.location = (1.9 + math.cos(a) * r, 2.6 + math.sin(a) * r, .3 + .8 * k)
                s = (.6 + 1.2 * k) * max(0, 1 - k / 2.2)
                d.scale = (s, s, s * .6)
        blown = smooth(k / .25) if k > 0 else 0
        f.root.location = (0.4 - 1.7 * blown, 3.7 + .25 * blown, .08)
        f.pose(arm_side=.15 + 2.6 * blown, arm_fwd=.3, lean=-.9 * blown, mouth=1 + 1.4 * blown, eyes=1 + .7 * blown, brow=blown,
               head_tilt=-.3 * blown, squash=1)
        sh = shake(t, tl, .25, 3)
        if k < 0:
            pos = Vector((-3.2 + .4 * t, .3, 1.35)) + Vector(wob(t, .01))
            self.cam_set(pos, Vector((1.3, 3.0, 1.55)), 26, (1.9, 2.6, 1.5))
        else:
            u = smooth(k / .7)
            pos = Vector((-2.92 - .8 * u, .3 - .4 * u, 1.35 - .6 * u)) + Vector(sh)
            self.cam_set(pos, Vector((1.3 + 6 * u, 3.0 - .5 * u, 1.55 + 50 * u)), 26 - 6 * u, (1.9, 2.6, 30))

    def setup_night(self):
        self.friend = Char("fr", FRIEND, (1.5, -1.0, -.6), rotz=0.0)
        self.pizza = box_mesh("pizza", [(2.5, -1.0, .2, .7, .7, .08)], mat("pizzabox", srgb("#e9dcc0"), .8))
        box_mesh("pizzalogo", [(2.5, -1.0, .245, .3, .3, .01)], mat("pizzared", srgb("#d64545"), .6))
        self.moonl = ico("skymoon", 40, emit_mat("moonglow", srgb("#f2efe2"), 3), 3, (-300, 700, 520))
        self.new_cam(30, 3.2)

    def upd_night(self, t):
        f = self.friend
        look = t > 1.95
        f.pose(arm_fwd=1.0, arm_fwd_l=1.0, arm_side=-.1, legs=(-1.3, -1.25), lean=.35, head_tilt=-.55 if look else .25,
               mouth=talk(t, .5, 1.85, .8, 1.5), eyes=.7 if not look else 1.0, brow_ang=.35, brow=.2)
        u = smooth(t / 2.7)
        self.cam_set((-.6 + .3 * u, -6.0 + .6 * u, .65), (2.0, -.6, 2.3 + .2 * u), 24, (1.5, -1.0, 1.2))

    def setup_epilogue(self):
        self.friend = Char("fr", FRIEND, (0.9, 3.0, -.38), rotz=facing(-.35, -1))
        sets.folding_chair((0.9, 3.0, 0), facing(-.35, -1))
        self.ball = basketball("eball")
        self.fire = cone("efire", .2, .02, 1.6, emit_mat("efirem", srgb("#ff6a1a"), 4), 8)
        self.new_cam(26, 3.2)
        self.cuts = [2.8]

    def upd_epilogue(self, t):
        f, b = self.friend, self.ball
        T = 2.0
        rx, ry, rz = RIM
        foot = Vector((0.75, 2.4, .2))
        if t < T + .18:
            z = rz + 55 * (T - t) if t < T else rz - 10 * (t - T)
            b.location = (rx, ry, z)
            self.fire.location = (rx, ry, z + 1.0) if t < T else (0, 0, -99)
        else:
            self.fire.location = (0, 0, -99)
            k = t - (T + .18)
            if k < .5:
                p0 = Vector((rx, ry, .2)); p1 = Vector((rx - .9, ry - .2, .2))
                p = p0.lerp(p1, k / .5); p.z = .2 + 1.6 * (k / .5) * (1 - k / .5)
            elif k < .85:
                kk = (k - .5) / .35
                p0 = Vector((rx - .9, ry - .2, .2)); p = p0.lerp(foot, kk); p.z = .2 + .5 * kk * (1 - kk)
            else:
                p = foot
            b.location = p
        b.rotation_euler = (t * 7, t * 3, 0)
        net = self.hoop["net"]
        if T - .02 < t < T + .6:
            k = t - T
            net.scale = (1 - .12 * math.sin(k * 25) * math.exp(-k * 5), 1, 1 + .25 * math.exp(-k * 6))
        else:
            net.scale = (1, 1, 1)
        awake = t > 2.95
        f.pose(arm_side=.35, arm_fwd=.15, legs=(-1.45, -1.35), lean=-.25 if not awake else .05,
               head_tilt=-.45 if not awake else (.35 if t < 3.5 else .05), eyes=.08 if not awake else (1.4 if t < 3.5 else .75),
               mouth=1.7 if not awake else talk(t, 3.6, 4.3, .9, 1.4), brow=.6 if 2.95 < t < 3.5 else 0, brow_ang=-.25 if t > 3.5 else 0,
               look=(0, -.7) if 2.95 < t < 3.5 else (0, 0), smile=.3 if t > 3.6 else 0)
        if t < 2.8:
            u = smooth(t / 2.8)
            self.cam_set((-0.9 + .3 * u, -1.6, .6), (2.3, 2.7, 2.6 + .3 * u), 26, (rx, ry, 2.4))
        else:
            k = t - 2.8
            face = Vector((0.9, 3.0, 1.55))
            fd = Vector((-.35, -1, 0)).normalized()
            pos = face + fd * (2.0 - .3 * smooth(k / 2)) + Vector((-fd.y, fd.x, 0)) * .5 + Vector((0, 0, -.25))
            self.cam_set(pos, face.lerp(foot, .25), 32, face)

    # ------------------------------------------------------------ SKY SHOTS
    def setup_paraglider(self):
        self.guy((0, 0, 0), rotz=math.pi / 2)
        self.pgl, self.pilot = paraglider("pgl", (0, 0, 0))
        self.new_cam(28, 5.6)

    def upd_paraglider(self, t):
        h = self.b["h"]
        y = -3.0 * t
        gl = Vector((2.3, y, h - 1.0))
        self.pgl.location = gl
        self.pgl.rotation_euler = (.05 * math.sin(t * 2), 0, 0)
        z = h - 1.3 + 1.3 * smooth(t / 1.2)
        self.g.root.location = (0, y - .3, z)
        self.g.pose(arm_side=.3, arm_side_l=2.4 + .3 * math.sin(t * 11) if t > .9 else .3, smile=.8, eyes=1.0, brow=.5,
                    head_turn=-.3, legs=(.15, -.1))
        self.pilot.pose(arm_fwd=2.6, arm_fwd_l=2.6, arm_side=.25, legs=(-1.4, -1.3), head_turn=-1.1 if t > .6 else 0, eyes=1.7 if t > .6 else 1,
                        mouth=2.1 if t > .75 else 1, brow=1.1 if t > .6 else 0)
        c = Vector((1.1, y, h + .2))
        pos = orbit(c, 8.5, -1.95 + .2 * t, .02)
        self.cam_set(Vector(pos) + Vector(wob(t, .03)), c + Vector((0, 0, .6)), 28, c)

    def setup_skydivers(self):
        self.guy((0, 0, 0), rotz=-.5)
        self.divers = []
        for k, col in enumerate((DIVER1, DIVER2)):
            d = Char(f"dv{k}", col, style="diver"); d.goggles()
            self.divers.append(d)
        self.new_cam(26, 5.6)

    def upd_skydivers(self, t):
        h = self.b["h"]
        z = h - .6 * (t - 1.1) ** 2
        self.g.root.location = (0, 0, z)
        look_up = t < 1.5
        self.g.pose(arm_side=.4, arm_side_l=2.3 + .3 * math.sin(t * 12) if .8 < t < 1.5 else .5, head_tilt=-.5 if look_up else 0,
                    eyes=1.1, smile=.7, brow=.4, legs=(.1, -.1), head_turn=0 if look_up else .4)
        for k, d in enumerate(self.divers):
            dz = z + 9 + 4 * k - 8.5 * t
            d.root.location = (1.4 + 1.6 * k, 1.0 + 1.5 * k, dz)
            d.root.rotation_euler = (math.pi / 2, 0, 2.5 - .3 * k)
            d.pose(arm_side=1.3, arm_fwd=.6, legs=(.5, .5), head_tilt=-.7 + (.9 if (k == 0 and dz < z + 3) else 0),
                   head_turn=(-.7 if (k == 0 and dz < z + 3) else 0), eyes=1.7 if (k == 0 and dz < z + 3) else 1, mouth=2.2 if k == 0 else 1.4)
        c = Vector((0, 0, z + 1.6))
        self.cam_set(c + Vector((-2.6, -3.4, -1.0)) + Vector(wob(t, .03)), c + Vector((.5, .5, .7)), 26, c)

    def setup_plane(self):
        h = self.b["h"]
        self.plane = sets.airliner((0, 0, h))
        self.pilot = Char("pilot", PILOT, (18.3, -0.75, h - 1.33), rotz=math.pi / 2, style="pilot")
        self.pilot.cap(); self.pilot.headset()
        self.guy((16.0, -4.4, h), rotz=facing(1.6, 1))
        self.new_cam(45, 3.5)

    def upd_plane(self, t):
        h = self.b["h"]
        z = h - 3.6 + 3.6 * smooth((t - .9) / 1.1) + .15 * math.sin(t * 2)
        self.g.root.location = (16.0, -4.4, z)
        self.g.pose(arm_side=.3, arm_side_l=2.5 + .35 * math.sin(t * 12), smile=1, eyes=1.1, brow=.6, legs=(.15, -.15), head_turn=.1)
        look = t > .25
        self.pilot.pose(arm_fwd=1.2, arm_fwd_l=.9, arm_side=.1, legs=(-1.45, -1.45), head_turn=-1.35 if look else 0,
                        mouth=talk(t, .35, 3.1, 1.0, 1.7), eyes=1.15, brow=.3 if t < 1.8 else .8, brow_ang=0)
        u = smooth((t - 1.4) / 1.6)
        pos = Vector((18.5, -3.55, h + .72)).lerp(Vector((12.6, -12.5, h + 1.6)), u)
        tgt = Vector((18.3, -.75, h + .6)).lerp(Vector((16.6, -2.4, h + .4)), u)
        foc = Vector((18.3, -.75, h + .6)) if u < .5 else Vector((16.0, -4.4, z + 1.9))
        self.cam_set(pos + Vector(wob(t, .02)), tgt, lerp(45, 30, u), foc)

    def setup_balloon(self):
        self.guy((0, 0, 0), rotz=facing(1, .3))
        self.bal, self.balb = balloon("bal", (0, 0, 0))
        sm = mat("shred", srgb("#f4efe6"), .5)
        self.shreds = [box_mesh(f"sh{k}", [(0, 0, 0, .6, .4, .05)], sm) for k in range(14)]
        self.new_cam(28, 5.6)

    def upd_balloon(self, t):
        h = self.b["h"]
        z = h - .5 * (t - 1.2) ** 2
        g = self.g
        g.root.location = (0, 0, z)
        pop = 1.0
        bc = Vector((2.2, 1.0, h + 3.4))
        if t < pop:
            g.pose(arm_side=.3, arm_fwd_l=1.4 * smooth((t - .4) / .5), arm_side_l=.3, eyes=1.0, mouth=1.0, smile=.4, brow=.2, look=(.7, .3))
            self.bal.location = bc
            for s in self.shreds: s.location = (0, 0, -99)
        else:
            k = t - pop
            g.pose(arm_side=1.6, arm_side_l=1.6, squash=1.05, eyes=1.6, mouth=2.2, brow=1.1, look=(.7, .3))
            self.bal.location = (0, 0, -999)
            for i, s in enumerate(self.shreds):
                a = i * 2.4; e = (i % 5 - 2) * .3
                dirv = Vector((math.cos(a), math.sin(a), e)).normalized()
                s.location = bc + dirv * (3.2 + 9 * (1 - math.exp(-k * 4))) + Vector((0, 0, -2 * k * k))
                s.rotation_euler = (k * 9 + i, k * 7, i)
        c = Vector((1.0, .5, h + 2.2))
        self.cam_set(Vector(orbit(c, 12.5, -2.3 + .15 * t, -.05)) + Vector(shake(t, pop, .15, 6)), c, 28, Vector((0, 0, z + 1.9)))

    def setup_fire(self):
        self.guy((0, 0, 0), rotz=-.6)
        fm = emit_mat("fire", srgb("#ff5a0a"), 4)
        fm2 = emit_mat("fire2", srgb("#ffb020"), 5)
        self.fire = []
        for i in range(2):
            for k, (r1, d, m) in enumerate([(.2, .9, fm), (.12, .55, fm2)]):
                c = cone(f"fire{i}{k}", r1, .02, d, m, 7)
                c.parent = self.g.legs[i]
                c.location = (0, -.05, -1.35 - .1 * k)
                c.rotation_euler = (math.pi, 0, 0)
                self.fire.append(c)
        self.flame_light = point("flamel", (0, 0, 0), 120, (1, .5, .15), .3)
        self.new_cam(35, 3.2)

    def upd_fire(self, t):
        h = self.b["h"]
        z = h - .8 * (t - 1.0) ** 2
        g = self.g
        g.root.location = (0, 0, z)
        notice = t > .95
        g.pose(arm_side=.6 + (1.4 if notice else 0), legs=(.25 * math.sin(t * 9), -.25 * math.sin(t * 9)), head_tilt=.55 if notice else 0,
               eyes=1.75 if notice else 1.0, mouth=2.3 if notice else 1.0, brow=1.2 if notice else 0, look=(0, -1) if notice else (0, 0),
               brow_ang=.3 if notice else 0)
        for i, c in enumerate(self.fire):
            c.scale = (1, 1, 1 + .35 * math.sin(t * 40 + i * 1.7))
        self.flame_light.location = (0, 0, z - .3)
        u = smooth((t - .55) / .8)
        feet = Vector((0, 0, z + .1)); face = Vector((0, 0, z + 1.9))
        pos = (feet + Vector((-1.3, -1.25, .15))).lerp(face + Vector((-1.6, -1.6, -.15)), u)
        self.cam_set(pos + Vector(wob(t, .02)), feet.lerp(face + Vector((0, 0, -.25)), u), 35, feet.lerp(face, u))

    # ------------------------------------------------------------ SPACE SHOTS
    def float_z(self, t, tm, k=2.0):
        return -k / (self.b["dur"] * .55) ** 2 * (t - tm) ** 2

    def face_away_from_earth(self):
        d = self.edir
        return facing(-d.x, -d.y)

    def setup_reveal_space(self):
        self.guy((0, 0, 0), rotz=self.face_away_from_earth())
        self.new_cam(28, 4)

    def upd_reveal_space(self, t):
        g = self.g
        z = self.float_z(t, 1.3)
        g.root.location = (0, 0, z)
        g.root.rotation_euler = (.15 * math.sin(t), 0, self.face_away_from_earth())
        g.pose(arm_side=1.2, arm_fwd=.3, legs=(.2, -.2), eyes=1.35, mouth=1.6, brow=.6, look=(.5 * math.sin(t * 2), .2))
        face = Vector((0, 0, z + 1.9))
        e = self.edir
        side = e.cross(Vector((0, 0, 1))).normalized()
        u = smooth((t - .5) / 1.9)
        dist = 1.5 * (34 / 1.5) ** u
        fwd = Vector((-e.x, -e.y, 0)).normalized()
        dirc = (fwd * (1 - u) + (side * .95 + e * .12) * u).normalized()
        pos = face + dirc * dist
        self.cam_set(pos, face - e * (dist * .14 * u), 28, face)

    def setup_space(self):
        self.guy((0, 0, 0), rotz=0)
        self.new_cam(35, 5.6)

    def upd_space(self, t):
        g = self.g
        g.root.location = (0, 0, self.float_z(t, .7))
        g.root.rotation_euler = (.6 * t, .2, .7)
        g.pose(arm_side=1.7, arm_fwd=.2, legs=(.4, -.3), eyes=1.0, smile=.7)
        c = Vector((0, 0, 1.0))
        e = self.edir
        side = e.cross(Vector((0, 0, 1))).normalized()
        pos = c + side * 6.0 + e * 1.6 + Vector((0, 0, 0)) + side.cross(e) * (.6 * t)
        self.cam_set(pos, c + e * 1.2, 30, c)

    def setup_iss(self):
        self.astro = Char("astro", ASTRO, (0, 0, 0), rotz=facing(1.2, 4.4), style="astro")
        self.astro.helmet()
        self.wrench = box_mesh("wrench", [(0, 0, 0, .06, .4, .04), (0, -.2, 0, .14, .06, .04)], mat("wrenchm", srgb("#9aa0a6"), .3, metal=.8))
        self.station = sets.iss((-4, 40, -12))
        self.station.rotation_euler = (.2, .1, .5)
        self.guy((1.2, 4.4, 0), rotz=facing(-1, -4))
        self.new_cam(30, 4)

    def upd_iss(self, t):
        a, g = self.astro, self.g
        surprised = t > 1.0
        a.root.location = (0, 0, .05 * math.sin(t))
        a.pose(arm_fwd=1.0 if not surprised else .4, arm_fwd_l=.8, arm_side=.25 + (1.0 if surprised else 0), legs=(.15, -.1),
               head_turn=0, eyes=1.0 if not surprised else 1.7, mouth=talk(t, .4, 2.1, 1.0, 1.8), brow=1.0 if surprised else 0)
        if t < 1.15:
            self.wrench.parent = a.arms[0]; self.wrench.location = (0, -.12, -.82); self.wrench.rotation_euler = (0, 0, 0)
        else:
            k = t - 1.15
            self.wrench.parent = a.root
            self.wrench.location = (-.55 - .5 * k, -.4 - .3 * k, 1.0 + .7 * k)
            self.wrench.rotation_euler = (k * 3, k * 5, k * 2)
        z = -3.2 + 5.2 * smooth(t / 3.1)
        g.root.location = (1.2, 4.4, z)
        g.root.rotation_euler = (.1 * math.sin(t), 0, facing(-1, -4))
        g.pose(arm_side=.4, arm_side_l=2.4 + .35 * math.sin(t * 11), smile=1, eyes=1.1, brow=.5, legs=(.2, -.15))
        pos = Vector((4.5, -2.5, 1.8)) + Vector(wob(t, .02))
        self.cam_set(pos, Vector((1.06, 1.13, 1.4 + .1 * z)), 24, Vector((.6, 2.2, 1.9)))

    def setup_snack(self):
        self.guy((0, 0, 0), rotz=self.face_away_from_earth())
        self.chips = box_mesh("chips", [(0, 0, 0, .3, .12, .4)], mat("chipsb", srgb("#e8302a"), .35), self.g.arms[1], loc=(0, -.12, -.82))
        box_mesh("chipslogo", [(0, -.065, .02, .18, .01, .14)], mat("chipsy", srgb("#f2c230"), .4), self.chips)
        cm = mat("crumb", srgb("#f2c230"), .6)
        self.crumbs = [box_mesh(f"cr{k}", [(0, 0, 0, .05, .04, .02)], cm) for k in range(14)]
        self.new_cam(32, 3.2)

    def upd_snack(self, t):
        g = self.g
        rz = self.face_away_from_earth()
        g.root.location = (0, 0, 0)
        g.root.rotation_euler = (0, 0, rz)
        chew = int(t * 7) % 2
        g.pose(arm_fwd_l=1.9 if (t % .8) < .35 else 1.3, arm_side=.4, mouth=1.4 if chew else .8, eyes=.75, smile=.6, brow=.3,
               legs=(.15, -.1), head_tilt=.08)
        face = Vector((0, 0, 1.9))
        fd = Vector((math.sin(rz), -math.cos(rz), 0))
        for k, c in enumerate(self.crumbs):
            a = k * 2.1 + t * .6
            c.location = face + fd * .45 + Vector((.35 * math.cos(a), .35 * math.sin(a), .25 * math.sin(a * 1.3 + k)))
            c.rotation_euler = (t * 3 + k, t * 2, k)
        pos = face + fd * 1.5 + Vector((-fd.y, fd.x, 0)) * (.5 - .3 * t / 1.8) + Vector((0, 0, -.1))
        self.cam_set(pos, face + Vector((0, 0, -.2)), 32, face)

    def setup_bored(self):
        self.guy((0, 0, 0), rotz=self.face_away_from_earth(), ball=False)
        self.ball = basketball("fball")
        self.new_cam(30, 4)

    def upd_bored(self, t):
        g = self.g
        rz = self.face_away_from_earth()
        g.root.rotation_euler = (0, 0, rz)
        g.root.location = (0, 0, 0)
        glance = t > 1.0
        g.pose(arm_fwd=3.0, arm_fwd_l=3.0, arm_side=-.25, lean=-1.15, legs=(-.15, .12), eyes=.5 if not glance else .55,
               mouth=.7, brow=-.3, head_tilt=-.2 if not glance else .2, look=(0, 0) if not glance else (.9, -.2))
        self.ball.location = (1.0 * math.cos(t * .8), .8 * math.sin(t * .8), 1.6 + .2 * math.sin(t))
        self.ball.rotation_euler = (t, t * .6, 0)
        c = Vector((0, 0, 1.1))
        d = -self.edir
        self.cam_set(Vector(orbit(c, 4.6, math.atan2(d.y, d.x) - .9 + .2 * t, .45)), c, 30, c)

    def setup_selfie(self):
        self.guy((0, 0, 0), rotz=self.face_away_from_earth(), ball=False)
        self.phone = box_mesh("phone", [(0, 0, 0, .09, .03, .18)], mat("phone", srgb("#111111"), .2), self.g.arms[0], loc=(0, -.1, -.8))
        self.ball = basketball("fball")
        self.ball.parent = self.g.arms[1]; self.ball.location = (0, -.04, -.95)
        self.new_cam(22, 4)

    def upd_selfie(self, t):
        g = self.g
        rz = self.face_away_from_earth()
        g.root.rotation_euler = (0, 0, rz)
        snap = 1.1
        g.pose(arm_fwd=1.55, arm_side=.35, arm_side_l=2.5, arm_fwd_l=.4, smile=1.2 if t < snap + .3 else .6, mouth=1.4 if t < snap + .2 else 1.0,
               eyes=1.15 if t < snap + .2 else .8, brow=.7 if t < snap + .2 else 0, head_turn=-.15)
        face = Vector((0, 0, 1.9))
        fd = Vector((math.sin(rz), -math.cos(rz), 0))
        side = Vector((-fd.y, fd.x, 0))
        pos = face + fd * 1.15 + side * .38 + Vector((0, 0, .32))
        self.cam_set(pos + Vector(wob(t, .01)), face + Vector((0, 0, -.1)) - side * .15, 22, face)

    def setup_call(self):
        self.guy((0, 0, 0), rotz=self.face_away_from_earth(), ball=False)
        self.phone = box_mesh("phone", [(0, 0, 0, .1, .03, .2)], mat("phone", srgb("#111111"), .2), self.g.arms[1], loc=(0, -.12, -.8))
        box_mesh("phonescr", [(0, -.017, 0, .085, .005, .18)], emit_mat("phonescr", srgb("#7ee08a"), 3), self.phone)
        point("screenglow", (0, 0, 0), 4, (.6, 1, .7), .05).parent = self.phone
        self.new_cam(34, 3.2)

    def upd_call(self, t):
        g = self.g
        rz = self.face_away_from_earth()
        g.root.rotation_euler = (0, 0, rz)
        at_phone = t < 1.15
        g.pose(arm_fwd_l=1.25, arm_side_l=-.2, arm_fwd=1.0 if .8 < t < 1.1 else .2, arm_side=-.1 if .8 < t < 1.1 else .3,
               head_tilt=.4 if at_phone else 0, look=(0, -.8) if at_phone else (0, 0), eyes=.8 if not at_phone else 1.0,
               brow=-.3 if not at_phone else .2, mouth=.8, legs=(.12, -.1))
        face = Vector((0, 0, 1.9))
        fd = Vector((math.sin(rz), -math.cos(rz), 0))
        pos = face + fd * 2.0 + Vector((-fd.y, fd.x, 0)) * .7 + Vector((0, 0, -.35))
        self.cam_set(pos + Vector(wob(t, .01)), face + Vector((0, 0, -.6)), 32, face)

    def setup_sats(self):
        self.guy((0, 0, 0), rotz=0)
        self.sat = sets.satellite("sat", (0, 0, 0))
        self.sat2 = sets.satellite("sat2", (0, 0, 0))
        self.new_cam(28, 5.6)

    def upd_sats(self, t):
        g = self.g
        g.root.location = (0, 0, self.float_z(t, .9))
        g.root.rotation_euler = (0, 0, -.6 + .2 * t)
        g.pose(arm_side=.3, arm_fwd_l=1.6 if .5 < t < 1.3 else .3, arm_side_l=.2, head_turn=-.7, eyes=1.2, brow=.5, mouth=1.2, look=(-.8, 0))
        self.sat.location = (-1.6 + 2.6 * t, 4.0, 2.4)
        self.sat.rotation_euler = (.3, .2 * t, .8 + .2 * t)
        self.sat2.location = (-30 + 10 * t, 50, -10)
        c = Vector((-.3, 0, 1.2))
        self.cam_set(Vector(orbit(c, 6.0, -2.1, .15)), c, 28, Vector((0, 0, 1.9)))

    def setup_moon_near(self):
        h = self.b["h"]
        md = 384400e3 - h
        mr = 1737e3 / md * 6000 * 5
        self.moon = sets.moon_sphere(mr * 2, (0.45 * 6000, 0.85 * 6000, 0.12 * 6000))
        self.mdir = Vector((.45, .85, .12)).normalized()
        self.guy((0, 0, 0), rotz=facing(self.mdir.x, self.mdir.y))
        self.new_cam(30, 4)

    def upd_moon_near(self, t):
        g = self.g
        n = self.b["n"]
        md = self.mdir
        rz = facing(md.x, md.y)
        g.root.location = (0, 0, 0)
        if n == 30:
            g.root.rotation_euler = (1.15, 0, rz)
            g.pose(arm_fwd=3.0, arm_fwd_l=2.2, arm_side=.15, legs=(.2, .2), eyes=.85, brow_ang=-.4, smile=.6, head_tilt=-1.0)
            c = Vector((0, 0, 1.2))
            pos = c - md * 4.0 + Vector((-md.y, md.x, 0)) * 1.5 + Vector((0, 0, .8))
            self.cam_set(pos + Vector(wob(t, .03)), c + md * 12, 30, c)
        else:
            g.root.rotation_euler = (0, 0, rz)
            g.pose(arm_side=1.0, legs=(.2, -.15), eyes=1.4, mouth=1.6, brow=.8, head_tilt=-.25)
            g.pose(arm_side=1.0, legs=(.2, -.15), eyes=1.4, mouth=1.6, brow=.8, head_tilt=-.1, head_turn=.9 if t > .9 else 0)
            face = Vector((0, 0, 1.9))
            side = Vector((-md.y, md.x, 0)).normalized()
            u = smooth(t / 1.8)
            pos = face - md * (3.6 - .8 * u) + side * 1.3 + Vector((0, 0, .35))
            self.cam_set(pos, face + md * 7, 30, face)

    # ------------------------------------------------------------ NEWS / MOON
    def setup_news(self):
        img = os.environ.get("NEWS_IMG")
        self.anchor = sets.news_studio(img)
        self.new_cam(50, 2.8)

    def upd_news(self, t):
        a = self.anchor
        a.pose(arm_fwd=.9, arm_fwd_l=.9, arm_side=-.15, mouth=talk(t, .3, 2.7, 1.0, 1.6),
               brow=.5 if 1.3 < t < 2.0 else .1, eyes=blink(t) if t < 1.3 else 1.15, head_tilt=.05, head_turn=.08 * math.sin(t))
        u = smooth(t / 3.0)
        self.cam_set((.3 - .1 * u, -4.5 + .6 * u, 2.05), (.55, .1, 1.88), 45, (0, .1, 1.95))

    def moon_env(self):
        world_gradient((0, 0, 0), (0, 0, 0), 1.0, stars=True)
        sun((-0.8, -0.5, 0.35), 5.5, (1, 1, 1), 1.0)
        fill = bpy.data.lights.new("fill", "SUN"); fill.energy = .35; fill.color = (.6, .7, 1)
        fo = bpy.data.objects.new("fill", fill); bpy.context.scene.collection.objects.link(fo)
        fo.rotation_euler = Euler((math.radians(-50), 0, math.radians(200)))
        sets.moon_surface(self.rng)
        self.EPOS = Vector((13000, 40000, 16000))
        self.earth = sets.earth(6000, tuple(self.EPOS))
        self.earth.rotation_euler = (.3, .2, 2.0)
        dm = mat("mdust", srgb("#a9a6a0"), 1.0)
        self.dust = [(box_mesh(f"md{k}", [(0, 0, 0, 1, 1, 1)], dm), k / 30 * 6.283, self.rng.uniform(.6, 1.3)) for k in range(30)]

    def moon_dust(self, t, t0, spread=5.0):
        for ob, a, sp in self.dust:
            if t < t0:
                ob.location = (0, 0, -50)
            else:
                k = t - t0
                r = .6 + spread * sp * (1 - math.exp(-k * 1.5))
                ob.location = (math.cos(a) * r, math.sin(a) * r, .15 + 1.6 * sp * k * math.exp(-k * 1.2))
                s = .18 * sp * max(0, 1 - k / 3)
                ob.scale = (s, s, s)

    def setup_moon_land(self):
        self.moon_env()
        sets.flag((2.4, 1.6, -.1))
        box_mesh("rover_hint", [(-7, 9, .4, 2.4, 1.6, .5)], mat("roverg", srgb("#c9a24a"), .3, metal=.7), bevel=.05)
        self.guy((0, 0, 0), rotz=facing(-.4, -1))
        self.new_cam(30, 4)

    def upd_moon_land(self, t):
        g, ti = self.g, 1.6
        if t < ti:
            z = 25 * (1 - t / ti) ** 1.5
            g.pose(arm_side=2.7, legs=(.2, -.2), mouth=2.2, eyes=1.6, brow=1, squash=1.05)
        else:
            z = 0
            k = t - ti
            look_flag = 1.9 < t < 2.4
            g.pose(arm_side=.4 + 1.3 * math.exp(-k * 2), arm_fwd=.9 if t > 2.4 else 0, squash=.75 + .25 * smooth(k / .7),
                   mouth=talk(t, 2.4, 3.9, 1.0, 1.5), head_turn=.9 if look_flag else 0, eyes=1.3 if look_flag else 1.0,
                   brow=.6 if look_flag else .3, smile=.3)
        g.root.location = (0, 0, .1 + z)
        self.moon_dust(t, ti)
        u = smooth(t / 4.4)
        self.cam_set((-2.6 + .5 * u, -6.6 + 1.2 * u, .9 + .1 * u), (0.5, 0, 2.2 + max(0, 6 * (1 - t / ti))), 30, (0, 0, 1.6))

    def setup_moon_throw(self):
        self.moon_env()
        e = (self.EPOS - Vector((0, 0, 2))).normalized()
        self.edir_m = e
        self.guy((0, 0, 0), rotz=facing(e.x, e.y), ball=False)
        self.ball = basketball("mball")
        self.cuts = []
        self.new_cam(32, 5.6)

    def upd_moon_throw(self, t):
        g, e = self.g, self.edir_m
        rz = facing(e.x, e.y)
        rel = 2.5
        if t < 2.0:
            g.pose(arm_side=.2, mouth=talk(t, .35, 2.0, 1.0, 1.6), head_turn=-.5, smile=.5, eyes=.9, brow=.3, head_tilt=-.25)
        elif t < rel:
            k = (t - 2.0) / .5
            af = -1.2 * smooth(k / .6) if k < .6 else lerp(-1.2, 2.8, smooth((k - .6) / .4))
            g.pose(arm_fwd=af, arm_side=.2, lean=.15 * k, head_tilt=-.35, eyes=.85, brow_ang=-.3)
        elif t < 3.0:
            g.pose(arm_fwd=2.8, arm_side=.2, lean=.2, head_tilt=-.35, eyes=1.0, smile=.6)
        elif t < 3.45:
            c = smooth((t - 3.0) / .45)
            g.pose(arm_side=.2 - .5 * c, arm_fwd=-.6 * c, squash=1 - .25 * c, lean=.1 * c, head_tilt=-.4)
        else:
            g.pose(arm_side=2.9, squash=1.15, head_tilt=-.4, eyes=1.1)
        z = 0 if t < 3.45 else 18 * (t - 3.45) ** 2 + 9 * (t - 3.45)
        g.root.location = (0, 0, .1 + z)
        g.root.rotation_euler = (0, 0, rz)
        hand = Vector((0, 0, 2.9))
        if t < rel:
            self.ball.parent = g.arms[0]; self.ball.location = (0, -.04, -.95)
        else:
            self.ball.parent = None
            k = t - rel
            self.ball.location = hand + e * (30 * k + 60 * k * k) + Vector((0, 0, 4 * k))
        self.ball.rotation_euler = (t * 6, 0, 0)
        self.moon_dust(t, 3.45, 4)
        side = Vector((-e.y, e.x, 0))
        base = Vector((0, 0, 1.6)) - Vector((e.x, e.y, 0)).normalized() * 4.6 + side * 2.0 + Vector((0, 0, .9))
        tgt = Vector((0, 0, 1.7)) + e * 7
        self.cam_set(base + Vector(wob(t, .015)), tgt + Vector((0, 0, 1.2 * smooth((t - 3.4) / 1.2))), 32, Vector((0, 0, 1.9)))


# ---------------------------------------------------------------- motion blur
TRS = ("location", "rotation_euler", "scale")

def snapshot():
    return {ob.name: (tuple(ob.location), tuple(ob.rotation_euler), tuple(ob.scale), ob.parent.name if ob.parent else None)
            for ob in bpy.data.objects}


def keyframe_motion(prev, animated):
    """Keyframe objects that moved between prev (frame 0) and their current state (frame 1)."""
    now = snapshot()
    for name in list(animated):
        ob = bpy.data.objects[name]
        if ob.animation_data: ob.animation_data_clear()
    animated.clear()
    for name, cur in now.items():
        p = prev.get(name)
        if p is None or p == cur or p[3] != cur[3]:
            continue
        ob = bpy.data.objects[name]
        for attr, pv in zip(TRS, p[:3]):
            setattr(ob, attr, pv)
            ob.keyframe_insert(attr, frame=0)
        for attr, cv in zip(TRS, cur[:3]):
            setattr(ob, attr, cv)
            ob.keyframe_insert(attr, frame=1)
        animated.add(name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--beat", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--still", type=float, default=None)
    ap.add_argument("--res", type=int, default=540)
    ap.add_argument("--samples", type=int, default=10)
    ap.add_argument("--noblur", action="store_true")
    a = ap.parse_args(sys.argv[1:])
    s = lib.reset()
    s.cycles.samples = a.samples
    s.cycles.adaptive_threshold = 0.02
    s.render.resolution_x = a.res
    s.render.resolution_y = int(a.res * 16 / 9)
    blur = not a.noblur
    if blur:
        s.render.use_motion_blur = True
        s.render.motion_blur_shutter = .5
        try:
            s.render.motion_blur_position = "END"
        except Exception:
            s.cycles.motion_blur_position = "END"
    b = BEATS[a.beat]
    rng = random.Random(1000 + a.beat)
    shot = Shot(b, rng)
    shot.setup()
    upd = getattr(shot, "upd_" + shot.kind)
    nfr = round(b["dur"] * FPS)
    g0 = round(b["start"] * FPS)
    frames = [int(a.still * (nfr - 1))] if a.still is not None else range(nfr)
    animated = set()
    for i in frames:
        t = i / FPS
        path = a.out if a.still is not None else os.path.join(a.out, f"{g0 + i:05d}.png")
        if a.still is None and os.path.exists(path):
            continue
        tp = t - 1 / FPS
        cut = any(tp < c <= t for c in shot.cuts) or tp < 0
        if blur:
            upd(t if cut else tp)
            prev = snapshot()
            upd(t)
            keyframe_motion(prev, animated)
            s.frame_set(1)
        else:
            upd(t)
        bpy.context.view_layer.update()
        s.render.filepath = path
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
