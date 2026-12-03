"""Thumbnail v2 - planet-scale bros.  python3 thumb2.py OUT.png [res] [samples]
Near bros are low-poly meshes built with numpy (tens of thousands); beyond ~230 m the streets,
roofs and horizon use a 'crowd' voronoi material so the city reads as solid bros to the horizon."""
import math, os, random, sys
import numpy as np
import bpy
from mathutils import Vector
JUMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jump")
sys.path.insert(0, JUMP)
import lib
from lib import srgb, mat, box_mesh, empty, camera, dof, facing, sun, world_gradient, cone
from chars import Char, GUY, P

out = sys.argv[1]
res = int(sys.argv[2]) if len(sys.argv) > 2 else 1080
spp = int(sys.argv[3]) if len(sys.argv) > 3 else 32
s = lib.reset()
s.cycles.samples = spp
s.cycles.adaptive_threshold = .02
s.render.resolution_x, s.render.resolution_y = res, int(res * 16 / 9)
rng = random.Random(11)
npr = np.random.default_rng(11)

PITCH, HALF = 46.0, 15.0           # block pitch, half building footprint (street = 16 m)
ROOF = 70.0                        # our tower
PYR = 9                            # levels of the bro pyramid he stands on
GUYP = (0.0, 0.0, (PYR - 2) * 1.78 + 2.22)
CAM = Vector((0.8, -4.0, GUYP[2] + 2.4))
TGT = Vector((-1.5, 70.0, -6.0))
def plaza(cx, cy):
    return math.hypot(cx, (cy - 40) * .8) < 120
NEAR = 230.0

lib.HAZE = (srgb("#e9e2d6"), 120, 1700, .8)
world_gradient(srgb("#f6e7cf"), srgb("#5f97dd"), 1.25)
sun((-0.45, -0.75, 0.5), 5.0, (1, .9, .76), 2.0)

SKINS = ["#e8b58c", "#6b4128", "#f1c6a8", "#8d5a3b", "#e0ac85", "#5c3a24"]
HOOD = ["#f2b705", "#1f9d6b", "#3b6fd1", "#d64545", "#7c3aed", "#111827", "#e5e7eb", "#c2410c", "#0ea5e9", "#ec4899",
        "#6b7280", "#16a34a"]
PANTS = ["#3d5a8a", "#2b2b2b", "#374151", "#1e3a8a"]

# ---------------------------------------------------------------- crowd material (far bros)
def crowd_mat(name, scale):
    m = mat(name, srgb("#888888"), .8)
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vor.outputs["Color"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    cols = HOOD + ["#2a1a10", "#111111", "#e8b58c", "#8d5a3b", "#2a1a10", "#111111"]
    els = ramp.color_ramp.elements
    els[0].color = (*srgb(cols[0]), 1)
    els[1].position = 1 / len(cols); els[1].color = (*srgb(cols[1]), 1)
    for i, c in enumerate(cols[2:], 2):
        e = els.new(i / len(cols)); e.color = (*srgb(c), 1)
    nt.links.new(sep.outputs[0], ramp.inputs["Fac"])
    # dark gaps between bros
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = .05; mr.inputs["From Max"].default_value = .32
    mr.inputs["To Min"].default_value = .25
    nt.links.new(vor.outputs["Distance"], mr.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(ramp.outputs["Color"], mul.inputs[6])
    nt.links.new(mr.outputs["Result"], mul.inputs[7])
    nt.links.new(mul.outputs[2], p.inputs["Base Color"])
    return m

CROWD = crowd_mat("crowd", 1.25)

# ---------------------------------------------------------------- numpy bro mesh
def bro_boxes(wave):
    b = [(0, 0, .45, .52, .28, .9, "p"), (0, 0, 1.22, .6, .34, .68, "s"), (0, 0, 1.88, .52, .48, .52, "k"),
         (0, .03, 2.17, .56, .54, .14, "h"), (0, .17, 2.0, .56, .24, .36, "h")]
    if wave == 0:
        b.append((0, 0, 1.2, .96, .22, .62, "s"))
    elif wave == 1:
        b += [(.44, 0, 1.92, .18, .2, .7, "s"), (-.44, 0, 1.2, .18, .2, .62, "s")]
    else:
        b += [(.44, 0, 1.92, .18, .2, .7, "s"), (-.44, 0, 1.92, .18, .2, .7, "s")]
    return b

CUBE = np.array([(dx, dy, dz) for dz in (-.5, .5) for dy in (-.5, .5) for dx in (-.5, .5)], dtype=np.float32)
QUADS = np.array([(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], dtype=np.int32)

def crowd_mesh(name, pts, yaw, wave, scale=1.0):
    """pts (N,3), yaw (N,), wave (N,) in {0,1,2} -> one object, per-bro random colours via material index."""
    mats = [mat(f"bs{c}", srgb(c)) for c in HOOD] + [mat(f"bk{c}", srgb(c)) for c in SKINS] + \
           [mat(f"bp{c}", srgb(c)) for c in PANTS] + [mat("bh", srgb("#1a120c"), .6)]
    off = {"s": 0, "k": len(HOOD), "p": len(HOOD) + len(SKINS), "h": len(HOOD) + len(SKINS) + len(PANTS)}
    nsz = {"s": len(HOOD), "k": len(SKINS), "p": len(PANTS), "h": 1}
    V, F, MI = [], [], []
    nv = 0
    N = len(pts)
    pick = {k: npr.integers(0, n, N) for k, n in nsz.items()}
    for w in (0, 1, 2):
        idx = np.nonzero(wave == w)[0]
        if not len(idx): continue
        boxes = bro_boxes(w)
        c = np.array([bx[:3] for bx in boxes], np.float32)
        sz = np.array([bx[3:6] for bx in boxes], np.float32)
        local = (c[:, None, :] + CUBE[None] * sz[:, None, :]).reshape(-1, 3) * scale     # (B*8,3)
        cy, sy = np.cos(yaw[idx]), np.sin(yaw[idx])
        x = local[None, :, 0] * cy[:, None] - local[None, :, 1] * sy[:, None]
        y = local[None, :, 0] * sy[:, None] + local[None, :, 1] * cy[:, None]
        z = np.broadcast_to(local[None, :, 2], x.shape)
        v = np.stack([x, y, z], -1) + pts[idx][:, None, :]
        V.append(v.reshape(-1, 3))
        B = len(boxes)
        q = (QUADS[None, :, :] + (np.arange(B) * 8)[:, None, None]).reshape(-1, 4)       # (B*6,4)
        f = q[None] + (nv + np.arange(len(idx)) * B * 8)[:, None, None]
        F.append(f.reshape(-1, 4))
        mi = np.array([[off[bx[6]] + pick[bx[6]][i] for bx in boxes] for i in idx], np.int32)  # (n,B)
        MI.append(np.repeat(mi, 6, axis=1).reshape(-1))
        nv += len(idx) * B * 8
    V, F, MI = np.concatenate(V), np.concatenate(F), np.concatenate(MI)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32))
    me.update(calc_edges=True)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set("material_index", MI)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob

# ---------------------------------------------------------------- city
cols = ["#e7d3b0", "#b5523b", "#7fb3a8", "#d9d4cc", "#c98f5c", "#8e9ab5", "#f0efe9"]
per = {c: [] for c in cols}
roofs, wins, roof_rects = [], [], []
EXT = 26
for i in range(-EXT, EXT + 1):
    for j in range(-3, EXT + 12):
        cx, cy = i * PITCH, j * PITCH
        d = math.hypot(cx, cy)
        if plaza(cx, cy):
            continue
        elif rng.random() < .5:
            bl = [(cx, cy, 2 * HALF, 2 * HALF, rng.uniform(10, 34))]
        else:
            h1, h2 = rng.uniform(10, 34), rng.uniform(10, 34)
            bl = [(cx - HALF / 2, cy, HALF, 2 * HALF, h1), (cx + HALF / 2, cy, HALF, 2 * HALF, h2)]
        for (bx, by, w, dp, h) in bl:
            if rng.random() < .06 and d > 380: h += rng.uniform(40, 130)
            per[rng.choice(cols)].append((bx, by, h / 2, w, dp, h))
            roofs.append((bx, by, h + .05, w - .6, dp - .6, .1))
            roof_rects.append((bx, by, w, dp, h))
            if d < 700:
                for fz in range(1, int(h / 3.6)):
                    wins.append((bx, by, fz * 3.6, w + .1, dp + .1, .55))
for c, bx in per.items():
    box_mesh(f"city{c}", bx, mat(f"cityfac{c}", srgb(c)))
roofo = box_mesh("roofs", roofs, CROWD)               # every roof is covered in bros
box_mesh("citywin", wins, mat("citywinm", srgb("#4a6585"), .2, metal=.2))
box_mesh("ground", [(0, 600, .0, 12000, 12000, .1)], CROWD)   # streets + to the horizon: bros
# Mount Bro (a hill made of bros) + flag
mb = cone("mountbro", 260, 6, 300, crowd_mat("crowdbig", .5), segs=40, cap=True)
mb.location = (-380, 1150, 150)
box_mesh("mbpole", [(-380, 1150, 320, 1.5, 1.5, 40)], mat("pole", (0, 0, 0)))
box_mesh("mbflag", [(-365, 1150, 333, 30, .6, 14)], mat("flagy", srgb("#f2b705"), emit=.3))

# ---------------------------------------------------------------- near bros (meshes)
fwd = (TGT - CAM).xy.normalized()
def in_view(x, y, margin=.9):
    v = np.stack([x - CAM.x, y - CAM.y], -1)
    n = np.linalg.norm(v, axis=-1) + 1e-6
    return ((v @ np.array([fwd.x, fwd.y]) / n > math.cos(margin)) & (n < NEAR)) | (n < 40)

# streets
g = np.mgrid[-260:260:.85, -34:NEAR:.85].reshape(2, -1).T
g = g + npr.uniform(-.3, .3, g.shape)
x, y = g[:, 0], g[:, 1]
mx = np.abs((x + PITCH / 2) % PITCH - PITCH / 2); my = np.abs((y + PITCH / 2) % PITCH - PITCH / 2)
street = (mx > HALF + .3) | (my > HALF + .3) | np.array([plaza(a, b) for a, b in
                                                         zip(np.round(x / PITCH) * PITCH, np.round(y / PITCH) * PITCH)])
street &= np.maximum(np.abs(x), np.abs(y)) > 4.3
keep = street & in_view(x, y)
sp = np.stack([x[keep], y[keep], np.zeros(keep.sum())], -1)
# roofs
rp = []
for (bx, by, w, dp, h) in roof_rects:
    if math.hypot(bx - CAM.x, by - CAM.y) > NEAR + 30: continue
    gg = np.mgrid[bx - w / 2 + .6:bx + w / 2 - .6:1.05, by - dp / 2 + .6:by + dp / 2 - .6:1.05].reshape(2, -1).T
    gg = gg + npr.uniform(-.25, .25, gg.shape)
    gg = gg[in_view(gg[:, 0], gg[:, 1], 1.0)]
    rp.append(np.concatenate([gg, np.full((len(gg), 1), h + .1)], 1))
rp = np.concatenate(rp)
# bro towers: bros standing on each other's shoulders at street intersections
tw = []   # human pyramids of bros at street intersections
for (cx0, cy0, L) in [(0, 0, PYR), (-38, 55, 11), (30, 95, 13), (-70, 130, 9), (62, 40, 8), (-15, 180, 15), (90, 170, 10)]:
    for lv in range(L):
        n = L - lv
        for a in range(n):
            for b in range(n):
                if 0 < a < n - 1 and 0 < b < n - 1 and lv < L - 2: continue   # hollow
                if lv >= L - 2 and cx0 == 0 and cy0 == 0: continue        # the guy stands here
                tw.append((cx0 + (a - (n - 1) / 2) * .9, cy0 + (b - (n - 1) / 2) * .9, lv * 1.78))
tw = np.array(tw)
pts = np.concatenate([sp, rp, tw]).astype(np.float32)
toward = np.arctan2(-(CAM.x - pts[:, 0]), (CAM.y - pts[:, 1]))     # face the camera (char faces -Y at yaw 0)
yaw = (toward + np.pi + npr.uniform(-.5, .5, len(pts))).astype(np.float32)
wave = npr.choice([0, 1, 2], len(pts), p=[.7, .18, .12])
wave[len(sp) + len(rp):] = npr.choice([0, 2], len(tw), p=[.6, .4])
crowd_mesh("bros", pts, yaw, wave)
print("mesh bros:", len(pts))

# ---------------------------------------------------------------- hero + rooftop bros (full detail)
gy = Char("guy", GUY, GUYP, rotz=facing(CAM.x - GUYP[0], CAM.y - GUYP[1]))
gy.pose(arm_fwd=.5, arm_side=2.2, arm_fwd_l=.5, arm_side_l=2.2, mouth=2.6, eyes=1.35, brow=1.0, brow_ang=-.25,
        smile=.4, lean=-.05, look=(.0, .3), head_tilt=-.1)
for k, (bx, by, pose) in enumerate([(-.45, -.45, 1), (.45, -.45, 2), (-.45, .45, 2), (.45, .45, 1)]):
    c = P(rng.choice(SKINS), rng.choice(HOOD), rng.choice(PANTS), "#1a120c")
    b = Char(f"rb{k}", c, (bx, by, (PYR - 2) * 1.78), rotz=facing(CAM.x - bx, CAM.y - by) + rng.uniform(-.2, .2))
    if True: b.pose(arm_side=2.75, arm_side_l=2.75, mouth=1.9, smile=.6, eyes=1.25, brow=.9, head_tilt=-.2)
    elif pose == 1: pass
    elif pose == 2: b.pose(arm_side=2.6, arm_side_l=2.6, mouth=2.0, smile=.9, eyes=1.2, brow=.8)
    else: b.pose(arm_fwd=1.3, arm_side=.2, mouth=1.5, smile=.6, eyes=1.1, brow=.5)
    if k % 2: b.cap(rng.choice(["#1f2a44", "#d64545", "#111111"]))

cam, tgt = camera(18)
cam.location, tgt.location = CAM, TGT
focus = empty("focus", (GUYP[0], GUYP[1], GUYP[2] + 1.9))
dof(cam, focus, 8)
s.render.filepath = out
bpy.ops.render.render(write_still=True)
