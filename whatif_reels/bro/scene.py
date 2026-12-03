"""Blender (bpy) shots for the 'every bro makes a bro' reel.

python3 scene.py --beat 3 --out frames/            render every frame of beat 3
python3 scene.py --beat 3 --still 0.5 --out x.png  one frame (fraction of the beat)
"""
import argparse, math, os, random, sys
import numpy as np
import bpy
from mathutils import Vector, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
JUMP = os.path.join(HERE, "..", "jump")
sys.path.insert(0, JUMP)
sys.path.insert(0, HERE)
import lib
from lib import (mat, srgb, box_mesh, empty, ico, cone, sun, world_gradient, dof, camera, rod, point, area, emit_mat,
                 smooth, lerp, wob, shake, facing)
from chars import Char, GUY, FRIEND, ANCHOR, ASTRO, PILOT, P
import sets
import crowd
from crowd import crowd_mesh, crowd_mat, set_amt, grow, pop_curve, spiral, SKINS, HOOD, PANTS
from beats import BEATS, FPS

C = (0.0, -5.2)                    # center of the bro spiral on the road
FPOS = (1.55, -6.15)               # the friend (not a bro... yet)
FIXED = [(0.0, -5.2), (-1.15, -5.85), (-1.05, -4.25), (.95, -4.2)]   # guy, bro 1, 2, 3
FDIR = Vector((-.55, -1, 0)).normalized()   # the friend faces the crowd / camera this way in "friend"
AISLE = Vector((-.15, -1, 0)).normalized()
BRO1 = P("#8d5a3b", "#9ca3af", "#1e3a8a", "#111111")
ROAD, WALK = .03, .08
STREET = {"intro", "two", "circle", "street_fill", "friend", "reveal", "call", "ending"}


def talk(t, a, b, base=1.0, open_=1.9):
    if a <= t <= b:
        return open_ if int(t * 9) % 2 else base + .2
    return base


def blink(t, seed=0.0):
    return .1 if ((t + seed) % 2.6) < .09 else 1.0


def street_points(n_total):
    """First n_total spiral spots around C that are on the street/sidewalks and clear of props."""
    obst = [(lx, -1.1, .5) for lx in range(-20, 200, 22)] + [(hx, -.9, .5) for hx in (-14, 12, 46)]
    obst += [(tx, ty, .7) for tx in range(-40, 200, 14) for ty in (-1.0, -10.4) if not (ty == -1.0 and -34 < tx < 8)]
    obst += [(-6, 4.6, 1.4), (-2.5, 4.9, .6), (15, -1.15, .4), (FPOS[0], FPOS[1], .8)]
    obst += [(x, y, .8) for x, y in FIXED]
    # an aisle in front of the friend so the low camera in "friend" isn't inside a bro
    obst += [(FPOS[0] + FDIR.x * d, FPOS[1] + FDIR.y * d, .75) for d in np.arange(.6, 5.0, .4)]
    # and one south of the guy for the phone-call / ending cameras
    obst += [(.4 + AISLE.x * d, -5.7 + AISLE.y * d, .85) for d in np.arange(.8, 6.5, .4)]
    out = [(x, y, ROAD) for x, y in FIXED]
    start = 0
    while len(out) < n_total:
        pts = spiral(4096, C, start=start)
        start += 4096
        for x, y in pts:
            if not (-14.4 < y < 5.0): continue
            if any((x - ox) ** 2 + (y - oy) ** 2 < r * r for ox, oy, r in obst): continue
            out.append((x, y, ROAD if -10 < y < -1.45 else WALK))
            if len(out) >= n_total: break
    return np.array(out, np.float32)


PTS = None


def pts(n):
    global PTS
    if PTS is None or len(PTS) < n:
        PTS = street_points(max(n, 4096))
    return PTS[:n]


class Shot:
    def __init__(self, beat, rng, idx):
        self.b, self.rng, self.kind, self.idx = beat, rng, beat["shot"], idx
        self.npr = np.random.default_rng(100 + idx)
        self.cuts = []
        self.bros, self.puffs, self.groups = [], [], []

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

    def bro_char(self, tag, loc, rotz, palette=None, cap=None):
        r = self.rng
        c = palette or P(r.choice(SKINS), r.choice(HOOD), r.choice(PANTS), r.choice(["#2a1a10", "#111111", "#5a3a1a"]))
        ch = Char(tag, c, loc, rotz=rotz)
        if cap or (cap is None and r.random() < .3):
            ch.cap(cap if isinstance(cap, str) else r.choice(["#1f2a44", "#d64545", "#111111", "#f4f4f4"]))
        return ch

    def puff(self, loc, t0, n=7, size=1.0):
        pm = mat("puffm", (1, 1, 1), .9, emit=.4)
        obs = []
        for k in range(n):
            a = k / n * 6.283 + self.rng.uniform(-.3, .3)
            d = Vector((math.cos(a), math.sin(a), self.rng.uniform(.2, 1.2))).normalized()
            ob = ico(f"puff{len(self.puffs)}_{k}", .22 * size, pm, 1, (0, 0, -99))
            obs.append((ob, d))
        self.puffs.append((Vector(loc), t0, obs, size))

    def upd_puffs(self, t):
        for loc, t0, obs, size in self.puffs:
            u = (t - t0) / .55
            for ob, d in obs:
                if 0 <= u <= 1:
                    ob.location = loc + d * (.25 + .9 * size * (1 - (1 - u) ** 3)) + Vector((0, 0, .9))
                    sc = (1.6 * math.sin(min(1, u * 2.5) * math.pi / 2)) * (1 - u) ** .7 + .001
                    ob.scale = (sc, sc, sc)
                else:
                    ob.location = (0, 0, -99)

    def spawn(self, ch, t0):
        """Register a full-detail bro that pops in at t0 (scale spring + smoke puff)."""
        self.bros.append((ch, t0))
        if t0 > 0:
            self.puff(Vector(ch.root.location), t0)

    def upd_spawns(self, t):
        for ch, t0 in self.bros:
            s = pop_curve(t, t0) if t0 > 0 else 1.0
            ch.root.scale = (max(s, .001),) * 3

    def group(self, a, b, t0, wave_p=(.72, .18, .1), puffs=20, face=None):
        """Mesh bros for spiral spots a..b, popping in at t0 (t0 <= 0: already there)."""
        p = pts(b)[a:b]
        if face is None:
            face = C
        dx, dy = face[0] - p[:, 0], face[1] - p[:, 1]
        yaw = np.arctan2(dx, -dy) + self.npr.uniform(-.6, .6, len(p))
        wave = self.npr.choice([0, 1, 2], len(p), p=list(wave_p))
        ob = crowd_mesh(f"grp{a}", p, yaw, wave, self.npr, grow=t0 > 0)
        self.groups.append((ob, t0))
        if t0 > 0 and puffs:
            for i in self.npr.choice(len(p), min(puffs, len(p)), replace=False):
                self.puff(Vector(p[i]), t0 + self.rng.uniform(0, .08), n=5)
        return ob

    def upd_groups(self, t):
        for ob, t0 in self.groups:
            if t0 > 0:
                grow(ob, pop_curve(t, t0))

    # ------------------------------------------------------------ environments
    def street(self, mode="day", city=False, keep_cars=False):
        lib.HAZE = (srgb("#e6e9ec"), 35, 420, .55) if mode == "day" else (srgb("#f3c9a8"), 40, 450, .55)
        if city:
            lib.HAZE = (srgb("#e3e9ef"), 120, 5000, .45)
        parts = sets.build_street(self.rng, mode, peds=False, city=city)
        for ob in list(bpy.data.objects):
            if ob.name.startswith("car") and not (keep_cars and abs(ob.location.x) > 14):
                bpy.data.objects.remove(ob, do_unlink=True)
        # the hoop stays (it's his street) but nobody uses it today
        return parts

    def cast(self, n_full=16, spawn_at=None, palette_guy=True):
        """Guy (spot 0), friend, and full-detail bros for spots 1..n_full-1."""
        p = pts(16)
        spawn_at = spawn_at or {}
        self.g = Char("guy", GUY, tuple(p[0]), rotz=facing(FPOS[0] - p[0][0], FPOS[1] - p[0][1]))
        self.f = Char("fr", FRIEND, (FPOS[0], FPOS[1], ROAD), rotz=facing(C[0] - FPOS[0], C[1] - FPOS[1]))
        self.full = [self.g]
        for k in range(1, n_full):
            x, y, z = p[k]
            ch = self.bro_char(f"b{k}", (x, y, z), facing(C[0] - x, C[1] - y) + self.rng.uniform(-.3, .3))
            self.spawn(ch, spawn_at.get(k, 0))
            self.full.append(ch)

    def sky_env(self, h):
        t = min(1, math.log2(h / 1000) / 6)
        hz = lerp(srgb("#d6e6f5"), srgb("#9cc0e6"), t * 2) if t < .5 else lerp(srgb("#9cc0e6"), srgb("#6c8fc0"), (t - .5) * 2)
        zn = lerp(srgb("#4f8fdc"), srgb("#1d3f8f"), t * 2) if t < .5 else lerp(srgb("#1d3f8f"), srgb("#02040d"), (t - .5) * 2)
        lib.HAZE = (hz, 300, 6000, .55) if h < 3000 else None
        world_gradient(hz, zn, 1.2, stars=t > .7)
        sun((-0.35, -0.75, 0.55), 5.5, (1, .92, .8), 2.0)
        sets.ground_far()
        sets.clouds(self.rng, 140, 30000, (1800, 3200))

    def space_env(self, d, dist, rr=3000.0, amt=.5):
        world_gradient((0, 0, 0), (0, 0, 0), 1.0, stars=True)
        sun((-0.6, -0.6, 0.5), 5.0)
        fill = bpy.data.lights.new("fill", "SUN"); fill.energy = .45; fill.color = (.6, .7, 1)
        fo = bpy.data.objects.new("fill", fill); bpy.context.scene.collection.objects.link(fo)
        fo.rotation_euler = Euler((math.radians(-60), 0, math.radians(30)))
        loc = tuple(Vector(d).normalized() * dist)
        self.earth = sets.earth(rr, loc)
        self.earth.rotation_euler = (0.3, 0.2, .4)
        self.emat = crowd_mat("earthbros", .014, masked=True, mask_scale=2.0 / rr)
        set_amt(self.emat, amt)
        eb = ico("earthbros", rr * 1.013, self.emat, 5, loc)
        eb.rotation_euler = self.earth.rotation_euler

    # ------------------------------------------------------------ setup dispatcher
    def setup(self):
        lib.HAZE = None
        getattr(self, "setup_" + self.kind)()

    # ------------------------------------------------------------ 0 intro: "Bro." -> the first new bro
    def setup_intro(self):
        self.street("day", keep_cars=True)
        p = pts(2)
        self.g = Char("guy", GUY, tuple(p[0]), rotz=facing(FPOS[0] - p[0][0], FPOS[1] - p[0][1]))
        self.f = Char("fr", FRIEND, (FPOS[0] + 3.0, FPOS[1] + .3, ROAD), rotz=facing(-1, -.1))
        self.b1 = self.bro_char("b1", tuple(p[1]), facing(.3, -1), palette=BRO1, cap=False)
        self.spawn(self.b1, 2.6)
        self.new_cam(30, 2.8)
        self.cuts = [2.55]

    def upd_intro(self, t):
        g, f, b1 = self.g, self.f, self.b1
        # friend walks in waving
        u = smooth(t / 1.1)
        fx = lerp(FPOS[0] + 3.0, FPOS[0], u)
        f.root.location = (fx, FPOS[1] + .3 * (1 - u), ROAD)
        st = math.sin(t * 11) * (1 - u) * .5
        f.root.rotation_euler = (0, 0, lerp(facing(-1, -.1), facing(C[0] - FPOS[0], C[1] - FPOS[1]), u))
        f.pose(arm_side=2.5 + .3 * math.sin(t * 12) if t < 1.6 else .15, legs=(st, -st), mouth=talk(t, .3, 1.2), smile=.8,
               eyes=1.05 if t < 2.6 else 1.45, brow=.4 if t < 2.6 else 1.0, head_turn=0 if t < 2.7 else -.35)
        g.root.rotation_euler = (0, 0, lerp(facing(1, -.2), facing(FPOS[0], FPOS[1] + 5.2), smooth((t - 1.0) / .5)))
        g.pose(arm_side=.15, mouth=talk(t, 2.05, 2.4, 1.0, 1.6), smile=.5, eyes=blink(t), brow=.2, brow_ang=-.15,
               head_turn=0 if t < 2.75 else .5, look=(0, 0) if t < 2.75 else (-.8, 0))
        b1.pose(arm_side=2.2 if t < 3.0 else .6, arm_side_l=2.2 if t < 3.0 else .6, mouth=1.0, smile=.9, eyes=1.1, brow=.6)
        self.upd_spawns(t); self.upd_puffs(t)
        if t < 2.55:
            u = smooth(t / 2.5)
            pos = Vector((-.1, -10.8 + 1.1 * u, 1.65))
            self.cam_set(pos + Vector(wob(t, .015)), Vector((1.0, -5.6, 1.45)), 28, Vector((0, -5.2, 1.9)))
        else:
            pos = Vector((.4, -11.2, 1.6)) + Vector(shake(t, 2.6, .05))
            self.cam_set(pos, Vector((-.2, -5.3, 1.3)), 26, Vector((0, -5.2, 1.9)))

    # ------------------------------------------------------------ 1 two: "Bro?" "Bro!"
    def setup_two(self):
        self.street("day", keep_cars=True)
        p = pts(4)
        self.g = Char("guy", GUY, tuple(p[0]), rotz=facing(p[1][0] - p[0][0], p[1][1] - p[0][1]))
        self.f = Char("fr", FRIEND, (FPOS[0], FPOS[1], ROAD), rotz=facing(C[0] - FPOS[0], C[1] - FPOS[1]))
        self.b1 = self.bro_char("b1", tuple(p[1]), facing(p[0][0] - p[1][0], p[0][1] - p[1][1]), palette=BRO1, cap=False)
        self.b2 = self.bro_char("b2", tuple(p[2]), facing(C[0] - p[2][0], C[1] - p[2][1]))
        self.b3 = self.bro_char("b3", tuple(p[3]), facing(C[0] - p[3][0], C[1] - p[3][1]))
        self.spawn(self.b1, 0); self.spawn(self.b2, .75); self.spawn(self.b3, 1.9)
        self.new_cam(40, 2.8)
        self.cuts = [1.0]

    def upd_two(self, t):
        g, f, b1, b2, b3 = self.g, self.f, self.b1, self.b2, self.b3
        b1.pose(mouth=talk(t, .25, .55, 1.0, 1.6), brow=.8, brow_ang=.25 if t < .75 else 0, eyes=1.0 if t < .8 else 1.5,
                head_tilt=.15 if t < .75 else 0, head_turn=0 if t < .85 else -.6)
        g.pose(mouth=talk(t, 1.4, 1.7, 1.0, 2.0), smile=.9, eyes=1.1, brow=.6, arm_side=2.4 if 1.35 < t < 1.9 else .2,
               arm_side_l=2.4 if 1.35 < t < 1.9 else .2, head_turn=0 if t < 1.0 else .4)
        b2.pose(arm_side=2.0 if t < 1.5 else .3, mouth=1.4 if t < 1.6 else 1.0, smile=.7, eyes=1.1, brow=.4, head_turn=-.3)
        b3.pose(arm_side=2.6, arm_side_l=2.6, mouth=1.8, smile=.9, eyes=1.15, brow=.8)
        f.pose(arm_side=.15, mouth=1.0 if t < 1.9 else 2.4, eyes=1.25 if t < 1.9 else 1.7, brow=.7 if t < 1.9 else 1.2,
               arm_fwd=0 if t < 2.0 else 1.0, arm_fwd_l=0 if t < 2.0 else 1.0)
        self.upd_spawns(t); self.upd_puffs(t)
        p = pts(4)
        if t < 1.0:   # over-the-shoulder on bro #1's face: "Bro?"
            face = Vector((p[1][0], p[1][1], 1.95))
            gpos = Vector((p[0][0], p[0][1], 1.95))
            d = (face - gpos).normalized()
            pos = gpos - d * .95 + Vector((-d.y, d.x, 0)) * .75 + Vector((0, 0, .05))
            self.cam_set(pos + Vector(wob(t, .01)), face + Vector((0, 0, -.1)), 45, face)
        else:         # wide: four bros and a very confused friend
            u = smooth((t - 1.0) / 2.0)
            c = Vector((C[0] + .5, C[1] + .6, 1.4))
            pos = c + Vector((-1.2 - .4 * u, -5.4 + .8 * u, .5)) + Vector(shake(t, 1.9, .04))
            self.cam_set(pos, c + Vector((0, 0, .1)), 30, Vector((p[0][0], p[0][1], 1.9)))

    # ------------------------------------------------------------ 2 circle: top-down spin, 4 -> 16
    def setup_circle(self):
        self.street("day", keep_cars=True)
        self.cast(16, spawn_at={**{k: .75 for k in range(4, 8)}, **{k: 1.85 for k in range(8, 16)}})
        self.new_cam(24, 6)

    def upd_circle(self, t):
        for k, ch in enumerate(self.full):
            say = talk(t, .35, .6, 1.0, 1.9) if k < 4 else talk(t, 1.45, 1.75, 1.0, 1.9) if k < 8 else 1.0
            ch.pose(arm_side=2.5 if (k < 4 and t < .75) or (4 <= k < 8 and 1.4 < t < 1.85) else .3, mouth=say, smile=.7,
                    eyes=1.1, brow=.5, head_tilt=-.5)
        self.f.pose(arm_side=.15, mouth=2.2, eyes=1.6, brow=1.2, head_tilt=-.4, arm_fwd=.9, arm_fwd_l=.9)
        self.upd_spawns(t); self.upd_puffs(t)
        yaw = -1.2 + t * .5
        r = 1.2
        c = Vector((C[0], C[1], 0))
        pos = c + Vector((r * math.cos(yaw), r * math.sin(yaw), 7.0 + 2.5 * smooth(t / 2.6)))
        self.cam_set(pos, c + Vector((0, 0, 1.5)), 24, c + Vector((0, 0, 1.9)))
        self.cam.rotation_euler = (0, 0, 0)

    # ------------------------------------------------------------ 3 street_fill: 16 -> 512, drone rises
    def setup_street_fill(self):
        self.street("day")
        self.cast(16)
        for (a, b), t0 in zip([(16, 32), (32, 64), (64, 128), (128, 256), (256, 512)], [.45, .9, 1.35, 1.8, 2.25]):
            self.group(a, b, t0)
        self.new_cam(26, 8)

    def upd_street_fill(self, t):
        for k, ch in enumerate(self.full):
            ch.pose(arm_side=2.4 if (k + int(t * 3)) % 3 == 0 else .3, mouth=talk(t, .1 + .03 * k, .5, 1.0, 1.8), smile=.8,
                    eyes=1.1, brow=.5)
        self.f.pose(arm_side=.15, mouth=1.6, eyes=1.5, brow=1.1, head_turn=.6 * math.sin(t * 3), arm_fwd=.6)
        self.upd_spawns(t); self.upd_puffs(t); self.upd_groups(t)
        u = smooth(t / 3.0)
        c = Vector((C[0], C[1], 1.6))
        d = 6.0 * (36.0 / 6.0) ** u
        pos = c + Vector((-1, -.14, 0)).normalized() * d * .8 + Vector((0, 0, .5 + d * .55))
        self.cam_set(pos + Vector(wob(t, .03)), c + Vector((d * .25, 0, -1.2 * u)), 26, c)

    # ------------------------------------------------------------ 4 friend: "Everybody STOP saying—" "Bro?"
    def setup_friend(self):
        self.street("day")
        self.cast(16)
        self.group(16, 512, 0)
        self.group(512, 4096, 2.35, puffs=40)
        self.new_cam(24, 3.5)
        self.cuts = [2.3]

    def upd_friend(self, t):
        f = self.f
        f.pose(arm_side=2.2 + .3 * math.sin(t * 14) if t < 1.7 else .4, arm_side_l=2.2 + .3 * math.sin(t * 13 + 1) if t < 1.7 else .4,
               mouth=talk(t, .2, 1.6, 1.4, 2.4), eyes=1.3 if t < 1.75 else 1.7, brow=1.2 if t < 1.75 else .2, brow_ang=-.4 if t < 1.75 else .3,
               head_turn=0 if t < 1.75 else .4 * math.sin(t * 5))
        f.root.rotation_euler = (0, 0, facing(FDIR.x, FDIR.y))
        for k, ch in enumerate(self.full):
            ch.pose(arm_side=.3, mouth=talk(t, 1.75, 2.05, 1.0, 1.7), head_tilt=.15 if t > 1.75 else 0,
                    brow=.8 if t > 1.75 else 0, brow_ang=.3 if t > 1.75 else 0, eyes=1.05)
            dx, dy = FPOS[0] - ch.root.location.x, FPOS[1] - ch.root.location.y
            ch.root.rotation_euler = (0, 0, facing(dx, dy))
        self.upd_spawns(t); self.upd_puffs(t); self.upd_groups(t)
        face = Vector((FPOS[0], FPOS[1], 1.95))
        fd = FDIR
        if t < 2.3:   # low angle on the friend pleading with the crowd
            pos = face + fd * (2.3 - .4 * smooth(t / 2.3)) + Vector((0, 0, -1.2)) + Vector((-fd.y, fd.x, 0)) * .3
            self.cam_set(pos + Vector(wob(t, .015)), face + Vector((0, 0, .1)), 24, face)
        else:         # crash zoom out as 3,584 bros pop in
            u = smooth((t - 2.3) / .7)
            d = lerp(3.5, 6.5, u)
            pos = face + fd * d + Vector((0, 0, lerp(-.4, 17.0, u))) + Vector(shake(t, 2.35, .25))
            self.cam_set(pos, face + Vector((0, 0, -1.0 * u)), lerp(24, 22, u), face)

    # ------------------------------------------------------------ 5 reveal: the whole city fills with bros
    def setup_reveal(self):
        self.street("day", city=True)
        self.cast(16)
        self.group(16, 4096, 0, puffs=0)
        self.cmat = crowd_mat("citybros", 1.25, masked=True, mask_scale=.004)
        set_amt(self.cmat, .0)
        box_mesh("citybrosplane", [(0, 0, .2, 2400, 2400, .02)], self.cmat)
        r = bpy.data.objects.get("roofs")
        if r:
            rr = r.copy(); rr.data = r.data.copy(); rr.location.z += .35
            rr.data.materials.clear(); rr.data.materials.append(self.cmat)
            bpy.context.scene.collection.objects.link(rr)
        sets.ground_far()
        self.new_cam(24, 8)

    def upd_reveal(self, t):
        for k, ch in enumerate(self.full):
            ch.pose(arm_side=2.6, arm_side_l=2.6 if k % 2 else .3, mouth=talk(t, .2, .8, 1.0, 2.0), smile=.9, head_tilt=-.5,
                    eyes=1.1, brow=.6)
        self.f.pose(arm_side=.15, mouth=2.0, eyes=1.6, brow=1.2, head_tilt=-.5)
        set_amt(self.cmat, .03 + .97 * smooth((t - .6) / 1.7))
        u = smooth(t / 2.8)
        p0 = pts(1)[0]
        face = Vector((p0[0], p0[1], 1.9))
        d = 4.0 * (900.0 / 4.0) ** u
        pos = face + Vector((-.3, -.5, 1.0)).normalized() * d
        self.cam_set(pos + Vector(wob(t, .03)), face + Vector((d * .12, d * .25, -d * .05)), 24, face)

    # ------------------------------------------------------------ 6 news: the anchor says it on air
    def setup_news(self):
        self.anchor = sets.news_studio(os.environ.get("NEWS_IMG"))
        self.nb = self.bro_char("newsbro", (1.25, -.2, -.05), facing(-.5, -1), cap=True)
        self.spawn(self.nb, 3.2)
        self.new_cam(50, 2.8)

    def upd_news(self, t):
        a = self.anchor
        after = t > 3.25
        a.pose(arm_fwd=.9, arm_fwd_l=.9, arm_side=-.15, mouth=talk(t, .2, 3.1, 1.0, 1.6) if t < 3.5 else talk(t, 3.65, 4.1, 1.0, 1.4),
               brow=.1 if not after else 1.0, eyes=blink(t) if not after else 1.5, head_tilt=.05,
               head_turn=.08 * math.sin(t) if t < 3.4 else -.75, look=(0, 0) if t < 3.4 else (.9, 0))
        self.nb.pose(arm_side=2.5, arm_side_l=.3, smile=1, mouth=1.6, eyes=1.1, brow=.6)
        self.upd_spawns(t); self.upd_puffs(t)
        u = smooth(t / 3.2)
        if t < 3.2:
            self.cam_set((.3 - .1 * u, -4.5 + .7 * u, 2.05), (.4, .1, 1.88), 45, (0, .1, 1.95))
        else:
            v = smooth((t - 3.2) / .4)
            self.cam_set(Vector((lerp(.2, .9, v), lerp(-3.8, -5.0, v), 2.05)) + Vector(shake(t, 3.2, .03)),
                         (lerp(.4, .65, v), .1, 1.8), lerp(45, 38, v), (.6, 0, 1.9))

    # ------------------------------------------------------------ 7 pyramid: the thumbnail shot, animated
    def setup_pyramid(self):
        import pyramid_set
        self.ps = pyramid_set.build(self)
        self.new_cam(18, 8)

    def upd_pyramid(self, t):
        ps = self.ps
        g = ps["guy"]
        g.pose(arm_fwd=.5, arm_side=2.2 + .25 * math.sin(t * 9), arm_fwd_l=.5, arm_side_l=2.2 + .25 * math.sin(t * 9 + 1),
               mouth=talk(t, .3, 1.4, 1.2, 2.7), eyes=1.35, brow=1.0, brow_ang=-.25, smile=.4, lean=-.05, head_tilt=-.12)
        for k, ch in enumerate(ps["holders"]):
            ch.pose(arm_side=2.75 + .1 * math.sin(t * 7 + k), arm_side_l=2.75, mouth=talk(t, .5, 1.6, 1.4, 2.0), smile=.6,
                    eyes=1.25, brow=.9, head_tilt=-.2)
        for ob in ps["late"]:
            grow(ob, pop_curve(t, .9, .35))
        u = smooth(t / 2.8)
        G = Vector(ps["guyp"])
        pos = G + Vector((.8 + 1.2 * u, -4.0 + .4 * u, 2.4 + .6 * u))
        self.cam_set(pos + Vector(wob(t, .02)), Vector((-1.5 + 4 * u, 70.0, -6.0)), 18, G + Vector((0, 0, 1.9)))

    # ------------------------------------------------------------ 8 plane: bros at 35,000 ft
    def setup_plane(self):
        h = 10700.0
        self.h = h
        self.sky_env(h)
        sets.airliner((0, 0, h))
        self.pilot = Char("pilot", PILOT, (18.3, -0.75, h - 1.33), rotz=math.pi / 2, style="pilot")
        self.pilot.cap(); self.pilot.headset()
        self.out = []
        spots = [(16.0, -4.4, 0, 0), (13.4, -5.6, -.6, 0), (18.6, -5.9, .4, 0), (14.6, -7.6, 1.0, 3.0), (17.6, -8.2, -.9, 3.05),
                 (11.6, -7.2, .2, 3.1)]
        for k, (x, y, dz, t0) in enumerate(spots):
            ch = self.bro_char(f"ob{k}", (x, y, h + dz), facing(1.6, 1) + self.rng.uniform(-.3, .3),
                               palette=GUY if k == 0 else None)
            self.spawn(ch, t0)
            self.out.append((ch, dz))
        self.new_cam(45, 3.5)

    def upd_plane(self, t):
        h = self.h
        for k, (ch, dz) in enumerate(self.out):
            ch.root.location.z = h + dz - .3 + .2 * math.sin(t * 1.7 + k)
            ch.pose(arm_side=.3, arm_side_l=2.5 + .35 * math.sin(t * 12 + k), smile=1, eyes=1.1, brow=.6, legs=(.15, -.15),
                    mouth=talk(t, 2.55, 2.85, 1.0, 1.8))
        self.pilot.pose(arm_fwd=1.2, arm_fwd_l=.9, arm_side=.1, legs=(-1.45, -1.45), head_turn=-1.35 if t > .25 else 0,
                        mouth=talk(t, .3, 2.4, 1.0, 1.7), eyes=1.15 if t < 3.0 else 1.6, brow=.3 if t < 3.0 else 1.0)
        self.upd_spawns(t); self.upd_puffs(t)
        u = smooth((t - 1.6) / 1.5)
        pos = Vector((18.5, -3.55, h + .72)).lerp(Vector((10.6, -16.5, h + 2.0)), u)
        tgt = Vector((18.3, -.75, h + .6)).lerp(Vector((15.6, -4.4, h + .3)), u)
        foc = Vector((18.3, -.75, h + .6)) if u < .5 else Vector((15.6, -5.4, h + 1.6))
        self.cam_set(pos + Vector(wob(t, .02)), tgt, lerp(45, 30, u), foc)

    # ------------------------------------------------------------ 9 iss: "...Bro?"
    def setup_iss(self):
        self.space_env((-0.6, 0.9, -0.55), 3000 * (6.771 / 6.371), amt=.55)
        self.astro = Char("astro", ASTRO, (0, 0, 0), rotz=facing(1.2, 4.4), style="astro")
        self.astro.helmet()
        self.station = sets.iss((-4, 40, -12))
        self.station.rotation_euler = (.2, .1, .5)
        self.g = Char("guy", GUY, (1.2, 4.4, 0), rotz=facing(-1, -4))
        self.nb = self.bro_char("spacebro", (2.1, -.2, .2), facing(1.2, -1), cap=False)
        self.spawn(self.nb, 3.05)
        self.new_cam(30, 4)

    def upd_iss(self, t):
        a, g = self.astro, self.g
        surprised = t > 2.0
        a.root.location = (0, 0, .05 * math.sin(t))
        a.pose(arm_fwd=1.0 if not surprised else .4, arm_fwd_l=.8, arm_side=.25 + (.6 if surprised else 0), legs=(.15, -.1),
               eyes=1.0 if t < 3.05 else 1.7, mouth=talk(t, .3, 2.3, 1.0, 1.8) if t < 2.4 else talk(t, 2.45, 2.85, 1.0, 1.5),
               brow=.3 if t < 2.4 else 1.0, brow_ang=0 if t < 2.4 else .3, head_turn=0 if t < 3.2 else .6)
        z = -3.2 + 4.6 * smooth((t - .4) / 2.0)
        g.root.location = (1.2, 4.4, z)
        g.root.rotation_euler = (.1 * math.sin(t), 0, facing(-1, -4))
        g.pose(arm_side=.4, arm_side_l=2.4 + .35 * math.sin(t * 11), smile=1, eyes=1.1, brow=.5, legs=(.2, -.15))
        self.nb.pose(arm_side=2.5, arm_side_l=2.5, smile=1, mouth=1.8, eyes=1.15, brow=.7, legs=(.25, -.2))
        self.upd_spawns(t); self.upd_puffs(t)
        pos = Vector((4.5, -2.5, 1.8)) + Vector(wob(t, .02))
        self.cam_set(pos, Vector((1.0, 1.2, 1.4)), 24, Vector((.6, 2.2, 1.9)))

    # ------------------------------------------------------------ 10 earth: the planet turns bro
    def setup_earth(self):
        self.space_env((0, 1, -.08), 11000.0, amt=.45)
        self.g = Char("guy", GUY, (1.6, 3.3, -.6), rotz=facing(-.6, 1))
        self.f2 = Char("fr", FRIEND, (-1.9, 4.6, -1.2), rotz=facing(.5, 1))
        self.new_cam(28, 16)

    def upd_earth(self, t):
        set_amt(self.emat, .45 + .55 * smooth(t / 2.2))
        self.g.root.location.z = -.6 + .15 * math.sin(t * 1.3)
        self.g.root.rotation_euler = (.15, .1 * math.sin(t), facing(-.6, 1))
        self.g.pose(arm_side=2.5, arm_side_l=2.5, legs=(.3, -.2), mouth=talk(t, .3, .7, 1.0, 2.2), smile=.9, eyes=1.15, brow=.7)
        self.f2.root.rotation_euler = (-.2, .15 * math.sin(t * .8), facing(.5, 1))
        self.f2.pose(arm_side=.5, legs=(.2, -.3), mouth=1.8, eyes=1.6, brow=1.1, head_turn=.4)
        u = smooth(t / 2.8)
        self.cam_set(Vector((0, -2.0 - 1.5 * u, .6)) + Vector(wob(t, .02)), Vector((0, 40, -2.0)), 28, Vector((1.6, 3.3, 1.0)))

    # ------------------------------------------------------------ 11 moon: one small step for bro
    def setup_moon(self):
        world_gradient((0, 0, 0), (0, 0, 0), 1.0, stars=True)
        sun((-0.8, -0.5, 0.35), 5.5, (1, 1, 1), 1.0)
        fill = bpy.data.lights.new("fill", "SUN"); fill.energy = .35; fill.color = (.6, .7, 1)
        fo = bpy.data.objects.new("fill", fill); bpy.context.scene.collection.objects.link(fo)
        fo.rotation_euler = Euler((math.radians(-50), 0, math.radians(200)))
        lun = sets.moon_surface(self.rng)
        E = Vector((13000, 40000, 16000))
        sets.earth(6000, tuple(E)).rotation_euler = (.3, .2, 2.0)
        em = crowd_mat("earthbros", .007, masked=True, mask_scale=2.0 / 6000)
        set_amt(em, 1.0)
        ico("earthbros", 6000 * 1.013, em, 5, tuple(E)).rotation_euler = (.3, .2, 2.0)
        bpy.context.view_layer.update()
        # bros all over the Moon (ray-cast onto the surface), landing in at .5s
        g = self.npr.uniform([-70, -8], [70, 120], (6000, 2))
        g = g[np.hypot(g[:, 0], g[:, 1]) > 3.2]
        # keep the camera's line of sight to the guy clear
        cam0, cam1 = np.array([-2.4, -6.2]), np.array([-3.9, -8.7])
        def seg_d(p, a, b):
            ab = b - a; u = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
            return np.linalg.norm(p - (a + u[:, None] * ab), axis=1)
        g = g[(seg_d(g, cam0, np.zeros(2)) > 1.6) & (seg_d(g, cam1, np.zeros(2)) > 1.6) & (seg_d(g, cam0, cam1 + (cam1 - cam0)) > 2.5)]
        dg = bpy.context.evaluated_depsgraph_get()
        P3 = []
        for x, y in g:
            hit, loc, *_ = bpy.context.scene.ray_cast(dg, Vector((x, y, 60)), Vector((0, 0, -1)))
            if hit: P3.append((x, y, loc.z))
        P3 = np.array(P3, np.float32)
        near = np.hypot(P3[:, 0], P3[:, 1]) < 9
        yaw = np.arctan2(-1.0 - P3[:, 0], -6 - P3[:, 1])
        yaw = np.arctan2(-P3[:, 0], P3[:, 1]) + self.npr.uniform(-.7, .7, len(P3))
        self.moonbros = crowd_mesh("moonbros", P3, yaw, self.npr.choice([0, 1, 2], len(P3), p=[.6, .25, .15]), self.npr, grow=True)
        self.g = Char("guy", GUY, (0, 0, .1), rotz=facing(-.4, -1))
        self.flag = empty("broflag", (.9, .4, 0))
        rod("bfpole", (0, 0, 0), (0, 0, 2.7), .05, mat("chairmet", srgb("#9aa0a6"), .3, metal=.7), self.flag)
        box_mesh("bfcloth", [(.7, 0, 2.3, 1.4, .03, .8)], mat("flagy", srgb("#f2b705"), .6), self.flag)
        cu = bpy.data.curves.new("bftext", "FONT"); cu.body = "BRO"; cu.size = .52; cu.align_x = "CENTER"; cu.extrude = .01
        tx = bpy.data.objects.new("bftext", cu); bpy.context.scene.collection.objects.link(tx)
        tx.data.materials.append(mat("flagtext", srgb("#141414"), .6))
        tx.parent = self.flag; tx.location = (.7, -.03, 2.12); tx.rotation_euler = (math.pi / 2, 0, 0)
        self.new_cam(28, 5)

    def upd_moon(self, t):
        grow(self.moonbros, pop_curve(t, .5, .4))
        g = self.g
        plant = smooth((t - .2) / .5)
        self.flag.location = (.9, .4, lerp(1.2, -.1, plant))
        g.pose(arm_fwd=1.1 * (1 - smooth((t - .7) / .3)), arm_side=.3 + 2.2 * smooth((t - .9) / .3), arm_side_l=.3,
               mouth=talk(t, 1.1, 2.6, 1.0, 1.6), smile=.6, eyes=1.1, brow=.5, head_turn=0 if t > 1.0 else .5)
        u = smooth(t / 3.2)
        self.cam_set(Vector((-2.4 - 1.5 * u, -6.2 - 2.5 * u, .9 + 1.2 * u)), Vector((.4, 0, 1.6 + .4 * u)), 28, Vector((0, 0, 1.6)))

    # ------------------------------------------------------------ 12 call: "Coming, br—"
    def setup_call(self):
        self.street("dawn")
        self.cast(16)
        self.group(16, 4096, 0, puffs=0, face=FPOS)
        self.phone = box_mesh("phone", [(0, 0, 0, .1, .03, .2)], mat("phone", srgb("#111111"), .2), self.g.arms[1], loc=(0, -.12, -.8))
        box_mesh("phonescr", [(0, -.017, 0, .085, .005, .18)], emit_mat("phonescr", srgb("#7ee08a"), 3), self.phone)
        self.new_cam(34, 2.8)
        self.cuts = [2.0]

    def fr_slap(self, t, t0=2.55):
        """Friend lunges at the guy and slaps a hand over his mouth."""
        g, f = self.g, self.f
        G = Vector(g.root.location)
        F0 = Vector((FPOS[0], FPOS[1], ROAD))
        d = (G - F0); d.z = 0
        u = smooth((t - t0) / .22)
        f.root.location = F0 + d.normalized() * (d.length - .8) * u
        f.root.rotation_euler = (0, 0, facing(d.x, d.y))
        self.fr_dir = d
        return u

    def upd_call(self, t):
        g, f = self.g, self.f
        G = Vector(g.root.location)
        g.root.rotation_euler = (0, 0, facing(-.3, -1))
        at_phone = t < 2.0
        u = self.fr_slap(t)
        g.pose(arm_fwd_l=1.25 if at_phone else .9, arm_side_l=-.2, arm_side=.2, head_tilt=.35 if at_phone else 0,
               look=(0, -.8) if at_phone else (0, 0), mouth=talk(t, 2.2, 2.6, 1.0, 1.7) if u < .5 else .5, eyes=1.0 if u < .5 else 1.6,
               brow=.2 if u < .5 else 1.1, smile=.4 if t < 2.0 else .7)
        f.pose(arm_fwd=1.5 * u, arm_side=.1, arm_fwd_l=.6 * u, mouth=1.0 + 1.2 * u, eyes=1.0 + .6 * u, brow=1.2 * u,
               brow_ang=-.3 * u, lean=.25 * u)
        for ch in self.full[1:]:
            ch.pose(arm_side=.2, mouth=1.0 if t < 2.3 else 1.8, eyes=1.0 if t < 2.3 else 1.4, brow=0 if t < 2.3 else 1.0)
        face = G + Vector((0, 0, 1.9))
        fd = Vector((math.sin(facing(-.3, -1)), -math.cos(facing(-.3, -1)), 0))
        if t < 2.0:   # close on the guy and his phone
            pos = face + fd * 1.9 + Vector((-fd.y, fd.x, 0)) * .6 + Vector((0, 0, -.3))
            self.cam_set(pos + Vector(wob(t, .01)), face + Vector((0, 0, -.45)), 34, face)
        else:         # two-shot for the slap
            mid = face + Vector((.35, -.3, 0))
            pos = mid + AISLE * 3.4 + Vector((0, 0, .1)) + Vector(shake(t, 2.77, .04))
            self.cam_set(pos, mid + Vector((0, 0, -.2)), lerp(30, 38, smooth((t - 2.7) / .5)), face)

    # ------------------------------------------------------------ 13 ending: "Close one... bro."
    def setup_ending(self):
        self.setup_call()
        self.cuts = []

    def upd_ending(self, t):
        g, f = self.g, self.f
        self.fr_slap(9, 0)
        G = Vector(g.root.location)
        Fp = Vector(f.root.location)
        d = self.fr_dir
        f.root.rotation_euler = (0, 0, lerp(facing(d.x, d.y), facing(-.25, -1), smooth((t - .6) / .5)))
        rel = 1.0 < t
        f.pose(arm_fwd=1.5 if t < 1.0 else .2, arm_fwd_l=.6 if t < 1.0 else .2, arm_side=.15, lean=.25 * (1 - smooth(t / 1.0)),
               mouth=talk(t, 1.4, 2.4, 1.0, 1.5) if t < 2.6 else .6, smile=.8 if 1.0 < t < 2.5 else 0,
               eyes=(.6 if 1.0 < t < 2.2 else 1.0) if t < 2.6 else 1.7, brow=-.2 if t < 2.6 else 1.2,
               head_turn=0 if t < 2.6 else .25 * math.sin(t * 9))
        g.pose(arm_side=.2, mouth=1.0 if t < 2.5 else 2.0, eyes=1.0 if t < 2.5 else 1.5, brow=.3 if t < 2.5 else 1.2, smile=.3)
        for k, ch in enumerate(self.full[1:], 1):
            look = t > 2.45 + .02 * k
            d = Fp - Vector(ch.root.location)
            ch.root.rotation_euler = (0, 0, facing(d.x, d.y) if look else facing(G.x - ch.root.location.x, G.y - ch.root.location.y))
            ch.pose(arm_side=.2, mouth=1.0, eyes=1.0 if not look else 1.3, brow=0 if not look else .6, head_turn=0)
        g.root.rotation_euler = (0, 0, facing(Fp.x - G.x, Fp.y - G.y) if t > 2.5 else facing(-.3, -1))
        face = Fp + Vector((0, 0, 1.9))
        u = smooth(t / 3.0)
        pos = face + AISLE * lerp(3.6, 1.7, u) + Vector((-.25, 0, -.15)) + Vector(shake(t, 3.05, .08))
        self.cam_set(pos, face + Vector((0, 0, -.15)), 32, face)


TRS = ("location", "rotation_euler", "scale")


def snapshot():
    return {ob.name: (tuple(ob.location), tuple(ob.rotation_euler), tuple(ob.scale), ob.parent.name if ob.parent else None)
            for ob in bpy.data.objects}


def keyframe_motion(prev, animated):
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
            setattr(ob, attr, pv); ob.keyframe_insert(attr, frame=0)
        for attr, cv in zip(TRS, cur[:3]):
            setattr(ob, attr, cv); ob.keyframe_insert(attr, frame=1)
        animated.add(name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--beat", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--still", default=None, help="comma list of beat fractions; --out is then a prefix")
    ap.add_argument("--res", type=int, default=540)
    ap.add_argument("--samples", type=int, default=8)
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
    shot = Shot(b, random.Random(1000 + a.beat), a.beat)
    shot.setup()
    upd = getattr(shot, "upd_" + shot.kind)
    nfr = round(b["dur"] * FPS)
    g0 = sum(round(x["dur"] * FPS) for x in BEATS[:a.beat])
    stills = [float(x) for x in a.still.split(",")] if a.still else None
    frames = [int(f * (nfr - 1)) for f in stills] if stills else range(nfr)
    animated = set()
    for i in frames:
        t = i / FPS
        path = f"{a.out}_{a.beat:02d}_{i:03d}.png" if stills else os.path.join(a.out, f"{g0 + i:05d}.png")
        if not stills and os.path.exists(path):
            continue
        tp = t - 1 / FPS
        if blur and not stills:
            upd(tp)
            cut = any(tp < c <= t for c in shot.cuts) or tp < 0
            if cut: upd(t)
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
