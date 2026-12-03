"""Thumbnail still for 'What if every time you said BRO, a new bro appeared?'
python3 thumb.py OUT.png [res] [samples]"""
import math, os, random, sys
import bpy
from mathutils import Vector
JUMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jump")
sys.path.insert(0, JUMP)
import lib, sets
from lib import srgb, empty, camera, dof, facing
from chars import Char, GUY, P, hold_ball

out = sys.argv[1]
res = int(sys.argv[2]) if len(sys.argv) > 2 else 1080
spp = int(sys.argv[3]) if len(sys.argv) > 3 else 32
s = lib.reset()
s.cycles.samples = spp
s.cycles.adaptive_threshold = .02
s.render.resolution_x, s.render.resolution_y = res, int(res * 16 / 9)
rng = random.Random(7)
lib.HAZE = (srgb("#e6e9ec"), 25, 260, .6)
sets.build_street(rng, "day", city=False, peds=False)
for o in list(bpy.data.objects):          # clear parked cars: the road is full of bros now
    if o.name.startswith("car"):
        bpy.data.objects.remove(o, do_unlink=True)

CAM = Vector((-5.6, -4.4, 3.4))
SKINS = ["#e8b58c", "#6b4128", "#f1c6a8", "#8d5a3b", "#e0ac85", "#5c3a24", "#f3d2b8", "#c98e68"]
HOOD = ["#f2b705", "#1f9d6b", "#3b6fd1", "#d64545", "#7c3aed", "#111827", "#e5e7eb", "#c2410c", "#0ea5e9", "#ec4899",
        "#6b7280", "#16a34a"]
PANTS = ["#3d5a8a", "#2b2b2b", "#374151", "#6b7280", "#1e3a8a", "#d6d3cc"]
HAIR = ["#2a1a10", "#111111", "#5a3a1a", "#a16207", "#0a0a0a"]

# the guy, front and center, mid-"BROOO"
g = Char("guy", GUY, (-3.0, -4.3, .0), rotz=facing(CAM.x + 3.0, CAM.y + 4.3))
g.pose(arm_fwd=.5, arm_side=2.2, arm_fwd_l=.5, arm_side_l=2.2, mouth=2.6, eyes=1.35, brow=1.0, brow_ang=-.25,
       smile=.4, lean=-.08, look=(.4, .1), head_turn=-.1, head_tilt=-.15)

# the crowd of bros, all staring at the camera
k = 0
for row in range(34):
    x = .6 + row * 1.35
    n = 9 + row // 3
    for j in range(n):
        y = -9.6 + (j + rng.uniform(-.3, .3)) * (14.0 / n)
        if row < 2 and -6.0 < y < -2.6:      # keep a pocket around the guy
            continue
        xx = x + rng.uniform(-.4, .4)
        c = P(rng.choice(SKINS), rng.choice(HOOD), rng.choice(PANTS), rng.choice(HAIR))
        b = Char(f"b{k}", c, (xx, y, .08 if y > -1.45 else 0), rotz=facing(CAM.x - xx, CAM.y - y) + rng.uniform(-.25, .25))
        r = rng.random()
        if r < .18:
            b.pose(arm_side=2.7, arm_side_l=.2, mouth=1.8, smile=.8, eyes=1.1, brow=.6)          # waving "BRO!"
        elif r < .3:
            b.pose(arm_fwd=1.4, arm_side=.2, arm_fwd_l=1.4, mouth=1.5, smile=.6, eyes=1.2, brow=.8)  # dap / fist bump
        elif r < .4:
            b.pose(arm_side=.2, mouth=.8, eyes=.6, brow=-.4, brow_ang=.3, smile=.2)                 # chill nod
        else:
            b.pose(arm_side=.15, mouth=rng.choice([.9, 1.0, 1.4]), eyes=rng.uniform(.95, 1.25), brow=rng.uniform(0, .8),
                   smile=rng.uniform(0, .6), head_tilt=rng.uniform(-.1, .1))
        if rng.random() < .25: b.cap(rng.choice(["#1f2a44", "#d64545", "#111111", "#f4f4f4"]))
        if rng.random() < .12: hold_ball(b)
        k += 1
print("bros:", k)

cam, tgt = camera(20)
cam.location = CAM
tgt.location = (8.0, -3.4, .2)
focus = empty("focus", (-3.0, -4.3, 1.9))
dof(cam, focus, 5.6)
s.render.filepath = out
bpy.ops.render.render(write_still=True)
