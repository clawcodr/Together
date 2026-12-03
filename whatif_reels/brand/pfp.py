"""Channel profile picture: the guy, curious, with a big 3D '?'.  python3 pfp.py OUT.png [res] [samples]"""
import math, os, sys
import bpy
from mathutils import Vector
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jump"))
import lib
from lib import srgb, mat, box_mesh, empty, camera, dof, area, world_gradient, facing
from chars import Char, GUY, hold_ball

out = sys.argv[1]
res = int(sys.argv[2]) if len(sys.argv) > 2 else 1080
spp = int(sys.argv[3]) if len(sys.argv) > 3 else 64
s = lib.reset()
s.cycles.samples = spp
s.render.resolution_x = s.render.resolution_y = res
world_gradient(srgb("#1d4ed8"), srgb("#0b1f5c"), .6)

# backdrop: deep blue wall with a soft glow behind the head
box_mesh("wall", [(0, 3.0, 1.5, 30, .2, 20)], mat("wall", srgb("#1e40af"), .9))
glow = bpy.data.lights.new("glow", "POINT"); glow.energy = 500; glow.color = (.45, .7, 1); glow.shadow_soft_size = 2
go = bpy.data.objects.new("glow", glow); bpy.context.scene.collection.objects.link(go); go.location = (0, 2.2, 2.0)

g = Char("guy", GUY, (0, 0, 0), rotz=facing(.25, -1))
hold_ball(g)
g.pose(arm_fwd=1.55, arm_side=.35, arm_fwd_l=.1, arm_side_l=.15, smile=1.4, mouth=1.8, eyes=1.15, brow=.9, brow_ang=.25,
       look=(.25, .2), head_tilt=-.06, head_turn=.15)

# big yellow 3D question mark
cu = bpy.data.curves.new("q", "FONT"); cu.body = "?"; cu.size = .95; cu.extrude = .09; cu.bevel_depth = .02
cu.align_x = "CENTER"
for p in ("/usr/share/fonts/opentype/inter/Inter-Black.otf",):
    if os.path.exists(p): cu.font = bpy.data.fonts.load(p)
q = bpy.data.objects.new("q", cu); bpy.context.scene.collection.objects.link(q)
q.data.materials.append(mat("qm", srgb("#ffc400"), .3))
q.location = (.88, .25, 2.0); q.rotation_euler = (math.pi / 2, .18, -.35)

area("key", (-2.2, -3.0, 3.2), (0, 0, 1.8), 2.0, 230, (1, .95, .88))
area("fill", (2.4, -2.2, 1.6), (0, 0, 1.7), 2.5, 60, (.8, .88, 1))
area("rim", (1.4, 2.0, 3.2), (0, 0, 1.9), 1.5, 380, (.6, .8, 1))

cam, tgt = camera(70)
cam.location = (.42, -3.7, 2.05)
tgt.location = (.42, 0, 1.8)
dof(cam, empty("focus", (0, -.2, 1.95)), 4.0)
s.render.filepath = out
bpy.ops.render.render(write_still=True)
