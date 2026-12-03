"""The plaza / human-pyramid set (same as the thumbnail): a city where every street and roof is bros."""
import math
import numpy as np
import bpy
from mathutils import Vector
import lib
from lib import srgb, mat, box_mesh, cone, sun, world_gradient, facing
from chars import Char, GUY, P
from crowd import crowd_mat, crowd_mesh, SKINS, HOOD, PANTS

PITCH, HALF, PYR, NEAR = 46.0, 15.0, 9, 230.0


def plaza(cx, cy):
    return math.hypot(cx, (cy - 40) * .8) < 120


def build(shot):
    rng, npr = shot.rng, shot.npr
    GUYP = (0.0, 0.0, (PYR - 2) * 1.78 + 2.22)
    CAM = Vector((0.8, -4.0, GUYP[2] + 2.4))
    TGT = Vector((-1.5, 70.0, -6.0))
    lib.HAZE = (srgb("#e9e2d6"), 120, 1700, .8)
    world_gradient(srgb("#f6e7cf"), srgb("#5f97dd"), 1.25)
    sun((-0.45, -0.75, 0.5), 5.0, (1, .9, .76), 2.0)
    CROWD = crowd_mat("crowd", 1.25)
    cols = ["#e7d3b0", "#b5523b", "#7fb3a8", "#d9d4cc", "#c98f5c", "#8e9ab5", "#f0efe9"]
    per = {c: [] for c in cols}
    roofs, wins, rects = [], [], []
    for i in range(-26, 27):
        for j in range(-3, 38):
            cx, cy = i * PITCH, j * PITCH
            d = math.hypot(cx, cy)
            if plaza(cx, cy):
                continue
            if rng.random() < .5:
                bl = [(cx, cy, 2 * HALF, 2 * HALF, rng.uniform(10, 34))]
            else:
                bl = [(cx - HALF / 2, cy, HALF, 2 * HALF, rng.uniform(10, 34)), (cx + HALF / 2, cy, HALF, 2 * HALF, rng.uniform(10, 34))]
            for (bx, by, w, dp, h) in bl:
                if rng.random() < .06 and d > 380: h += rng.uniform(40, 130)
                per[rng.choice(cols)].append((bx, by, h / 2, w, dp, h))
                roofs.append((bx, by, h + .05, w - .6, dp - .6, .1))
                rects.append((bx, by, w, dp, h))
                if d < 700:
                    for fz in range(1, int(h / 3.6)):
                        wins.append((bx, by, fz * 3.6, w + .1, dp + .1, .55))
    for c, bx in per.items():
        box_mesh(f"city{c}", bx, mat(f"cityfac{c}", srgb(c)))
    box_mesh("roofs", roofs, CROWD)
    box_mesh("citywin", wins, mat("citywinm", srgb("#4a6585"), .2, metal=.2))
    box_mesh("ground", [(0, 600, .0, 12000, 12000, .1)], CROWD)
    mb = cone("mountbro", 260, 6, 300, crowd_mat("crowdbig", .5), segs=40, cap=True)
    mb.location = (-380, 1150, 150)
    box_mesh("mbpole", [(-380, 1150, 320, 1.5, 1.5, 40)], mat("pole", (0, 0, 0)))
    box_mesh("mbflag", [(-365, 1150, 333, 30, .6, 14)], mat("flagy", srgb("#f2b705"), emit=.3))

    fwd = (TGT - CAM).xy.normalized()

    def in_view(x, y, margin=.95):
        v = np.stack([x - CAM.x, y - CAM.y], -1)
        n = np.linalg.norm(v, axis=-1) + 1e-6
        return ((v @ np.array([fwd.x, fwd.y]) / n > math.cos(margin)) & (n < NEAR)) | (n < 40)

    g = np.mgrid[-260:260:.85, -34:NEAR:.85].reshape(2, -1).T
    g = g + npr.uniform(-.3, .3, g.shape)
    x, y = g[:, 0], g[:, 1]
    mx = np.abs((x + PITCH / 2) % PITCH - PITCH / 2); my = np.abs((y + PITCH / 2) % PITCH - PITCH / 2)
    pl = np.array([plaza(a, b) for a, b in zip(np.round(x / PITCH) * PITCH, np.round(y / PITCH) * PITCH)])
    street = ((mx > HALF + .3) | (my > HALF + .3) | pl) & (np.maximum(np.abs(x), np.abs(y)) > 4.3)
    keep = street & in_view(x, y)
    sp = np.stack([x[keep], y[keep], np.zeros(keep.sum())], -1)
    rp = []
    for (bx, by, w, dp, h) in rects:
        if math.hypot(bx - CAM.x, by - CAM.y) > NEAR + 30: continue
        gg = np.mgrid[bx - w / 2 + .6:bx + w / 2 - .6:1.05, by - dp / 2 + .6:by + dp / 2 - .6:1.05].reshape(2, -1).T
        gg = gg + npr.uniform(-.25, .25, gg.shape)
        gg = gg[in_view(gg[:, 0], gg[:, 1], 1.0)]
        rp.append(np.concatenate([gg, np.full((len(gg), 1), h + .1)], 1))
    rp = np.concatenate(rp)

    def pyramid(cx0, cy0, L, center=False):
        out = []
        for lv in range(L):
            n = L - lv
            for a in range(n):
                for b in range(n):
                    if 0 < a < n - 1 and 0 < b < n - 1 and lv < L - 2: continue
                    if center and lv >= L - 2: continue
                    out.append((cx0 + (a - (n - 1) / 2) * .9, cy0 + (b - (n - 1) / 2) * .9, lv * 1.78))
        return np.array(out, np.float32)

    def face_cam(p):
        return np.arctan2(CAM.x - p[:, 0], -(CAM.y - p[:, 1])) + npr.uniform(-.5, .5, len(p))

    base = np.concatenate([sp, rp, pyramid(0, 0, PYR, True)]).astype(np.float32)
    wave = npr.choice([0, 1, 2], len(base), p=[.7, .18, .12])
    crowd_mesh("bros", base, face_cam(base), wave, npr)
    late = []
    for k, (cx0, cy0, L) in enumerate([(-38, 55, 11), (30, 95, 13), (-70, 130, 9), (62, 40, 8), (-15, 180, 15), (90, 170, 10)]):
        p = pyramid(cx0, cy0, L)
        late.append(crowd_mesh(f"pyr{k}", p, face_cam(p), npr.choice([0, 2], len(p), p=[.6, .4]), npr, grow=True))
    guy = Char("guy", GUY, GUYP, rotz=facing(CAM.x - GUYP[0], CAM.y - GUYP[1]))
    holders = []
    for k, (bx, by) in enumerate([(-.45, -.45), (.45, -.45), (-.45, .45), (.45, .45)]):
        c = P(rng.choice(SKINS), rng.choice(HOOD), rng.choice(PANTS), "#1a120c")
        b = Char(f"rb{k}", c, (bx, by, (PYR - 2) * 1.78), rotz=facing(CAM.x - bx, CAM.y - by) + rng.uniform(-.2, .2))
        if k % 2: b.cap(rng.choice(["#1f2a44", "#d64545", "#111111"]))
        holders.append(b)
    return dict(guy=guy, holders=holders, late=late, guyp=GUYP)
