"""Blender (bpy) scene builder + renderer for the 'twice as high' jump reel.

python3 scene.py --beat 5 --out frames/            render every frame of beat 5
python3 scene.py --beat 5 --still 0.5 --out x.png  render one frame (fraction of the beat)
"""
import argparse, math, os, random, sys
import bpy, bmesh
from mathutils import Vector, Euler

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from beats import BEATS, FPS, R, height

# ---------------------------------------------------------------- helpers
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 4
    s.cycles.diffuse_bounces = 2
    s.cycles.glossy_bounces = 1
    s.cycles.transmission_bounces = 2
    s.cycles.transparent_max_bounces = 8
    s.cycles.use_adaptive_sampling = True
    s.render.use_persistent_data = True
    s.render.image_settings.file_format = "PNG"
    try:
        s.view_settings.view_transform = "AgX"
        try: s.view_settings.look = "AgX - Punchy"
        except Exception: s.view_settings.look = "Punchy"
    except Exception:
        pass
    return s

MATS = {}
def mat(name, color, rough=0.75, emit=0.0, alpha=1.0, metal=0.0):
    if name in MATS:
        return MATS[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = (*color, 1)
        p.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        p.inputs["Alpha"].default_value = alpha
    MATS[name] = m
    return m

def srgb(h):
    """hex -> linear rgb"""
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

def box_mesh(name, boxes, material, parent=None, loc=(0, 0, 0)):
    """boxes: list of (cx,cy,cz,sx,sy,sz) -> one flat-shaded mesh object."""
    verts, faces = [], []
    for (cx, cy, cz, sx, sy, sz) in boxes:
        b = len(verts)
        for dz in (-.5, .5):
            for dy in (-.5, .5):
                for dx in (-.5, .5):
                    verts.append((cx + dx * sx, cy + dy * sy, cz + dz * sz))
        faces += [(b, b+2, b+3, b+1), (b+4, b+5, b+7, b+6), (b, b+1, b+5, b+4),
                  (b+2, b+6, b+7, b+3), (b, b+4, b+6, b+2), (b+1, b+3, b+7, b+5)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if parent:
        ob.parent = parent
    return ob

def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(e)
    e.location = loc
    if parent:
        e.parent = parent
    return e

def ico(name, radius, material, subdiv=2, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    bm.to_mesh(me); bm.free()
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob

def cone(name, r1, r2, depth, material, segs=12):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=segs, radius1=r1, radius2=r2, depth=depth)
    bm.to_mesh(me); bm.free()
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob

def sun(direction_from, strength=4.0, color=(1, .95, .86), angle=3.0):
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy = strength
    ld.color = color
    ld.angle = math.radians(angle)
    ob = bpy.data.objects.new("sun", ld)
    bpy.context.scene.collection.objects.link(ob)
    travel = -Vector(direction_from).normalized()
    ob.rotation_euler = travel.to_track_quat("-Z", "Y").to_euler()
    return ob

def world_gradient(horizon, zenith, strength=1.0, stars=False):
    w = bpy.data.worlds.new("world")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (*horizon, 1)
    ramp.color_ramp.elements[1].position = 0.55
    ramp.color_ramp.elements[1].color = (*zenith, 1)
    col = ramp.outputs["Color"]
    if stars:
        vor = nt.nodes.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 220
        nt.links.new(tc.outputs["Generated"], vor.inputs["Vector"])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.035
        mr.inputs["From Max"].default_value = 0.0
        mr.inputs["To Min"].default_value = 0.0
        mr.inputs["To Max"].default_value = 3.0
        mr.clamp = True
        nt.links.new(vor.outputs["Distance"], mr.inputs["Value"])
        add = nt.nodes.new("ShaderNodeMix")
        add.data_type = "RGBA"
        add.blend_type = "ADD"
        add.inputs["Factor"].default_value = 1.0
        nt.links.new(col, add.inputs[6])
        nt.links.new(mr.outputs["Result"], add.inputs[7])
        col = add.outputs[2]
    nt.links.new(col, bg.inputs["Color"])
    nt.links.new(bg.outputs[0], out.inputs[0])
    return w

def camera(lens=28):
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.clip_start = 0.05
    cd.clip_end = 2e6
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.scene.collection.objects.link(cam)
    bpy.context.scene.camera = cam
    tgt = empty("cam_target")
    c = cam.constraints.new("TRACK_TO")
    c.target = tgt
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    return cam, tgt

# ---------------------------------------------------------------- characters
GUY = dict(skin=srgb("#e8b58c"), shirt=srgb("#f2b705"), pants=srgb("#2b3a67"), hair=srgb("#2a1a10"),
           shoes=srgb("#f4f4f4"), accent=srgb("#1d1d1d"))
FRIEND = dict(skin=srgb("#6b4128"), shirt=srgb("#1f9d6b"), pants=srgb("#3a3a3a"), hair=srgb("#111111"),
              shoes=srgb("#d64545"), accent=srgb("#ffffff"))

class Char:
    def __init__(self, tag, c, loc=(0, 0, 0), rotz=0.0):
        M = lambda k, col, **kw: mat(f"{tag}_{k}", col, **kw)
        self.root = empty(f"{tag}_root", loc)
        self.root.rotation_euler = (0, 0, rotz)
        self.body = empty(f"{tag}_body", (0, 0, 0), self.root)
        box_mesh(f"{tag}_torso", [(0, 0, 1.22, .56, .32, .66)], M("shirt", c["shirt"]), self.body)
        box_mesh(f"{tag}_strings", [(.08, -.165, 1.36, .035, .012, .2), (-.08, -.165, 1.36, .035, .012, .2),
                                    (0, -.165, 1.02, .3, .012, .1)], M("acc", c["accent"]), self.body)
        self.neck = empty(f"{tag}_neck", (0, 0, 1.55), self.body)
        box_mesh(f"{tag}_head", [(0, 0, .27, .46, .44, .46)], M("skin", c["skin"]), self.neck)
        box_mesh(f"{tag}_hair", [(0, .02, .53, .5, .5, .14), (0, .14, .36, .5, .24, .32), (-.2, -.16, .44, .12, .14, .12)],
                 M("hair", c["hair"]), self.neck)
        box_mesh(f"{tag}_eyes", [(.1, -.225, .3, .1, .02, .1), (-.1, -.225, .3, .1, .02, .1)],
                 mat("eye_white", (.95, .95, .95)), self.neck)
        self.pupils = box_mesh(f"{tag}_pupils", [(.11, -.236, .29, .05, .02, .06), (-.09, -.236, .29, .05, .02, .06)],
                               mat("pupil", (.01, .01, .01)), self.neck)
        box_mesh(f"{tag}_brows", [(.1, -.236, .39, .12, .02, .03), (-.1, -.236, .39, .12, .02, .03)],
                 M("hair", c["hair"]), self.neck)
        box_mesh(f"{tag}_nose", [(0, -.25, .22, .07, .06, .1)], M("skin", c["skin"]), self.neck)
        self.mouth = box_mesh(f"{tag}_mouth", [(0, 0, 0, .14, .02, .04)], mat("mouth", srgb("#5a1a1a")), self.neck,
                              loc=(0, -.226, .11))
        self.arms = []
        for side in (1, -1):
            sh = empty(f"{tag}_sh{side}", (side * .37, 0, 1.49), self.body)
            box_mesh(f"{tag}_arm{side}", [(0, 0, -.3, .17, .18, .62)], M("shirt", c["shirt"]), sh)
            box_mesh(f"{tag}_hand{side}", [(0, 0, -.67, .15, .16, .14)], M("skin", c["skin"]), sh)
            self.arms.append(sh)
        self.legs = []
        for side in (1, -1):
            hp = empty(f"{tag}_hip{side}", (side * .14, 0, .9), self.body)
            box_mesh(f"{tag}_leg{side}", [(0, 0, -.42, .23, .25, .84)], M("pants", c["pants"]), hp)
            self.shoes = box_mesh(f"{tag}_shoe{side}", [(0, -.04, -.86, .25, .34, .12)], M("shoes", c["shoes"]), hp)
            self.legs.append(hp)
        self.prop = None

    def pose(self, arm_side=0.15, arm_fwd=0.0, legs=(0.0, 0.0), squash=1.0, lean=0.0, mouth=1.0, head_tilt=0.0,
             arm_fwd_l=None):
        r, l = self.arms
        r.rotation_euler = (-arm_fwd, -arm_side, 0)
        l.rotation_euler = (-(arm_fwd if arm_fwd_l is None else arm_fwd_l), arm_side, 0)
        self.legs[0].rotation_euler = (legs[0], 0, 0)
        self.legs[1].rotation_euler = (legs[1], 0, 0)
        self.body.scale = (1 / math.sqrt(squash), 1 / math.sqrt(squash), squash)
        self.body.rotation_euler = (lean, 0, 0)
        self.mouth.scale = (1 + .3 * (mouth - 1), 1, mouth)
        self.neck.rotation_euler = (head_tilt, 0, 0)

# ---------------------------------------------------------------- environments
def build_street(rng):
    world_gradient(srgb("#cfe3f5"), srgb("#5b9be0"), 1.0)
    sun((-0.5, -0.9, 0.8), 4.2)
    asphalt, side, line = mat("asphalt", srgb("#3b3d45")), mat("sidewalk", srgb("#b9b4aa")), mat("line", srgb("#f0d35a"))
    box_mesh("ground", [(0, 0, -.05, 400, 400, .1)], mat("grass", srgb("#6f9a52")))
    box_mesh("road", [(0, -5.5, -.02, 400, 8, .1)], asphalt)
    box_mesh("roadlines", [(x, -5.5, .035, 2.2, .18, .02) for x in range(-200, 200, 5)], line)
    box_mesh("walk", [(0, 2, 0, 400, 7, .14), (0, -11, 0, 400, 3, .14)], side)
    # basketball hoop
    box_mesh("pole", [(2.6, 3.6, 1.6, .16, .16, 3.4)], mat("pole", srgb("#2e2e33"), .4, metal=.6))
    box_mesh("board", [(1.6, 3.4, 3.55, 1.8, .06, 1.1)], mat("board", srgb("#f4f4f4")))
    box_mesh("boardline", [(1.6, 3.36, 3.35, .6, .02, .45)], mat("boardred", srgb("#d64545")))
    rim = []
    for k in range(12):
        a = k / 12 * 2 * math.pi
        rim.append((1.6 + .26 * math.cos(a), 3.05 + .26 * math.sin(a), 3.05, .1, .1, .04))
    box_mesh("rim", rim, mat("rim", srgb("#ff6a1a"), .4))
    box_mesh("support", [(2.2, 3.5, 3.4, 1.0, .1, .1)], mat("pole", (0, 0, 0)))
    # street buildings (behind, along +Y) with windows
    facades = ["#e7d3b0", "#b5523b", "#7fb3a8", "#d9d4cc", "#c98f5c", "#8e9ab5"]
    x = -60.0
    win_boxes, idx = [], 0
    neighbor_window = None
    while x < 60:
        w = rng.uniform(8, 13); hgt = rng.choice([9, 12, 14, 18, 22, 26])
        if -6 < x < 2:
            hgt = 14
        col = mat(f"fac{idx % len(facades)}", srgb(facades[idx % len(facades)]))
        box_mesh(f"bld{idx}", [(x + w / 2, 11, hgt / 2, w - .3, 12, hgt), (x + w / 2, 11, hgt + .25, w, 12.4, .5)], col)
        for fz in range(1, int(hgt / 3.2)):
            for wx in range(int(w / 2.6)):
                cx = x + 1.4 + wx * 2.6
                if cx > x + w - 1: break
                win_boxes.append((cx, 4.95, fz * 3.2 + .6, 1.3, .12, 1.7))
                if fz == 1 and neighbor_window is None and -5 < cx < -2:
                    neighbor_window = (cx, 4.95, fz * 3.2 + .6)
        x += w; idx += 1
    box_mesh("windows", win_boxes, mat("glass", srgb("#2c4a6e"), .15, metal=.2))
    # trees + streetlights
    for tx in (-14, -8, 9, 15, 24):
        box_mesh(f"trunk{tx}", [(tx, 3.4, 1.2, .3, .3, 2.4)], mat("trunk", srgb("#6b4a2b")))
        box_mesh(f"leaf{tx}", [(tx, 3.4, 3.1, 2.2, 2.2, 1.8), (tx + .3, 3.2, 4.1, 1.4, 1.4, 1.0)], mat("leaf", srgb("#4f8f3a")))
    for lx in (-18, 6, 30):
        box_mesh(f"lamp{lx}", [(lx, -1, 2.5, .14, .14, 5), (lx, -1.6, 5, .14, 1.2, .14), (lx, -2.2, 4.9, .4, .3, .14)],
                 mat("pole", (0, 0, 0)))
    # parked car
    box_mesh("car", [(-7, -3.6, .65, 4.2, 1.9, .8), (-7.2, -3.6, 1.35, 2.4, 1.7, .7)], mat("car", srgb("#3a78d8"), .3))
    box_mesh("carglass", [(-7.2, -3.6, 1.38, 2.42, 1.72, .5)], mat("glass", (0, 0, 0)))
    box_mesh("wheels", [(-8.4, -2.65, .35, .7, .3, .7), (-5.6, -2.65, .35, .7, .3, .7), (-8.4, -4.55, .35, .7, .3, .7),
                        (-5.6, -4.55, .35, .7, .3, .7)], mat("tire", srgb("#151515")))
    return neighbor_window

def build_city(rng, extent=700, near_clear=60):
    """Big low-poly city around origin (for overhead shots)."""
    cols = ["#e7d3b0", "#b5523b", "#7fb3a8", "#d9d4cc", "#c98f5c", "#8e9ab5", "#f0efe9"]
    per = {c: [] for c in cols}
    roofs = []
    step = 46
    for gx in range(-extent, extent, step):
        for gy in range(-extent, extent, step):
            if abs(gx) < near_clear and -near_clear < gy < near_clear:
                continue
            d = math.hypot(gx, gy)
            for sub in range(rng.choice([1, 2, 2, 3])):
                w = rng.uniform(10, 20); dpt = rng.uniform(10, 20)
                hgt = rng.uniform(8, 30) + (rng.random() < .07) * rng.uniform(40, 110) * max(0, 1 - d / extent)
                cx = gx + rng.uniform(4, step - 16); cy = gy + rng.uniform(4, step - 16)
                per[rng.choice(cols)].append((cx, cy, hgt / 2, w, dpt, hgt))
                roofs.append((cx, cy, hgt + .3, w * .6, dpt * .6, .6))
    for c, bx in per.items():
        if bx:
            box_mesh(f"city{c}", bx, mat(f"cityfac{c}", srgb(c)))
    box_mesh("roofs", roofs, mat("roof", srgb("#5d6066")))
    box_mesh("cityground", [(0, 0, -.06, extent * 2.2, extent * 2.2, .1)], mat("asphalt", srgb("#3b3d45")))

def ground_far(size=6e5):
    """Huge patchwork terrain with distance haze."""
    m = bpy.data.materials.new("terrain")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = 1.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = 1 / 900.0
    nt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    pal = ["#5c8a3c", "#8fae54", "#c9b37a", "#4f7a3a", "#a7a39a", "#6f9a52", "#b9a46a"]
    els = ramp.color_ramp.elements
    els[0].color = (*srgb(pal[0]), 1)
    els[1].position = 1 / len(pal); els[1].color = (*srgb(pal[1]), 1)
    for i in range(2, len(pal)):
        e = els.new(i / len(pal)); e.color = (*srgb(pal[i]), 1)
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vor.outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs[0], ramp.inputs["Fac"])
    # haze by camera distance
    cd = nt.nodes.new("ShaderNodeCameraData")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 2000
    mr.inputs["From Max"].default_value = 160000
    mr.inputs["To Max"].default_value = 0.92
    nt.links.new(cd.outputs["View Distance"], mr.inputs["Value"])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(mr.outputs["Result"], mix.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mix.inputs[6])
    mix.inputs[7].default_value = (*srgb("#b8d4ee"), 1)
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    box_mesh("terrain", [(0, 0, -1, size, size, 1)], m)

def clouds(rng, n=140, spread=30000, z=(1800, 3200)):
    cm = mat("cloud", (1, 1, 1), 1.0)
    for i in range(n):
        cx, cy = rng.uniform(-spread, spread), rng.uniform(-spread, spread)
        cz = rng.uniform(*z)
        s = rng.uniform(250, 700)
        for k in range(rng.randint(3, 6)):
            ob = ico(f"cl{i}_{k}", s * rng.uniform(.5, 1), cm, 1,
                     (cx + rng.uniform(-1.2, 1.2) * s, cy + rng.uniform(-.8, .8) * s, cz + rng.uniform(-.2, .3) * s))
            ob.scale = (1, 1, .55)

def airliner(loc):
    root = empty("plane", loc)
    white, blue, glass = mat("pl_white", srgb("#f2f2f2"), .35), mat("pl_blue", srgb("#1f4e9e"), .35), mat("pl_glass", srgb("#111827"), .1)
    box_mesh("fus", [(0, 0, 0, 38, 4, 4), (20, 0, -.2, 3, 3.2, 3.2), (-20, 0, .6, 4, 2.4, 2.4)], white, root)
    box_mesh("wing", [(2, 0, -.8, 7, 34, .5), (-19, 0, .8, 3.5, 12, .35), (-19.5, 0, 4.2, 4, .4, 6)], white, root)
    box_mesh("stripe", [(0, 0, -.5, 38.2, 4.1, .5), (-19.5, 0, 6.2, 4.2, .5, 2.0)], blue, root)
    box_mesh("engines", [(4, 8, -2.2, 5, 2.2, 2.2), (4, -8, -2.2, 5, 2.2, 2.2)], mat("pl_eng", srgb("#9aa3ad"), .4, metal=.5), root)
    win = [(x, -2.02, .6, .5, .05, .6) for x in range(-15, 17, 1)] + [(20.6, -1.62, .7, 1.4, .05, .7)]
    box_mesh("pwin", win, glass, root)
    # pilot head in cockpit window
    box_mesh("pilot", [(20.4, -1.3, .55, .5, .5, .5)], mat("pilotskin", srgb("#e0a57f")), root)
    return root

def earth(radius, loc):
    m = bpy.data.materials.new("earth")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = .8
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.4
    nz.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / radius,) * 3
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    els[0].color = (*srgb("#1f5fb8"), 1)
    els[1].position = .5; els[1].color = (*srgb("#4f9a45"), 1)
    e = els.new(.62); e.color = (*srgb("#c9b37a"), 1)
    e = els.new(.70); e.color = (*srgb("#f2f2f2"), 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    ob = ico("earth", radius, m, 5, loc)
    # clouds shell
    cm = bpy.data.materials.new("eclouds")
    cm.use_nodes = True
    cnt = cm.node_tree
    cnt.nodes.clear()
    out = cnt.nodes.new("ShaderNodeOutputMaterial")
    tr = cnt.nodes.new("ShaderNodeBsdfTransparent")
    df = cnt.nodes.new("ShaderNodeBsdfDiffuse")
    df.inputs["Color"].default_value = (1, 1, 1, 1)
    tc2 = cnt.nodes.new("ShaderNodeTexCoord")
    mp2 = cnt.nodes.new("ShaderNodeMapping")
    mp2.inputs["Scale"].default_value = (2.2 / radius,) * 3
    n2 = cnt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Detail"].default_value = 4
    cnt.links.new(tc2.outputs["Object"], mp2.inputs["Vector"])
    cnt.links.new(mp2.outputs[0], n2.inputs["Vector"])
    r2 = cnt.nodes.new("ShaderNodeValToRGB")
    r2.color_ramp.interpolation = "CONSTANT"
    r2.color_ramp.elements[0].color = (0, 0, 0, 1)
    r2.color_ramp.elements[1].position = .58
    r2.color_ramp.elements[1].color = (1, 1, 1, 1)
    cnt.links.new(n2.outputs["Fac"], r2.inputs["Fac"])
    mx = cnt.nodes.new("ShaderNodeMixShader")
    cnt.links.new(r2.outputs["Color"], mx.inputs[0])
    cnt.links.new(tr.outputs[0], mx.inputs[1])
    cnt.links.new(df.outputs[0], mx.inputs[2])
    cnt.links.new(mx.outputs[0], out.inputs[0])
    c = ico("earthclouds", radius * 1.012, cm, 4, loc)
    # atmosphere rim
    am = bpy.data.materials.new("atmo")
    am.use_nodes = True
    ant = am.node_tree
    ant.nodes.clear()
    out = ant.nodes.new("ShaderNodeOutputMaterial")
    lw = ant.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = .35
    em = ant.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*srgb("#6fb6ff"), 1)
    em.inputs["Strength"].default_value = 2.5
    tr = ant.nodes.new("ShaderNodeBsdfTransparent")
    mx = ant.nodes.new("ShaderNodeMixShader")
    ant.links.new(lw.outputs["Facing"], mx.inputs[0])
    ant.links.new(tr.outputs[0], mx.inputs[1])
    ant.links.new(em.outputs[0], mx.inputs[2])
    ant.links.new(mx.outputs[0], out.inputs[0])
    a = ico("atmo", radius * 1.03, am, 4, loc)
    return ob

def moon_sphere(radius, loc):
    m = mat("moon", srgb("#bdbab3"), .95)
    ob = ico("moon", radius, m, 3, loc)
    me = ob.data
    rng = random.Random(3)
    for v in me.vertices:
        v.co *= 1 + rng.uniform(-.02, .02)
    return ob

def iss(loc):
    root = empty("iss", loc)
    gold, panel, white = mat("gold", srgb("#c9a24a"), .3, metal=.8), mat("panel", srgb("#1c2a5e"), .2, metal=.3), mat("isswhite", srgb("#e6e6e6"), .5)
    box_mesh("truss", [(0, 0, 0, 40, 1.2, 1.2)], gold, root)
    box_mesh("modules", [(0, 0, 0, 4, 18, 4), (0, -12, 0, 3, 6, 3), (5, 3, 0, 6, 3.5, 3.5)], white, root)
    pans = []
    for x in (-18, -12, 12, 18):
        for s in (1, -1):
            pans.append((x, s * 9, 0, 4, 16, .15))
    box_mesh("panels", pans, panel, root)
    return root

def satellite(name, loc):
    root = empty(name, loc)
    box_mesh(name + "b", [(0, 0, 0, 2, 2, 2.4)], mat("gold", srgb("#c9a24a"), .3, metal=.8), root)
    box_mesh(name + "p", [(4, 0, 0, 5, 1.6, .08), (-4, 0, 0, 5, 1.6, .08)], mat("panel", srgb("#1c2a5e"), .2, metal=.3), root)
    return root

def moon_surface(rng):
    me = bpy.data.meshes.new("lunar")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=90, y_segments=90, size=120)
    craters = [(rng.uniform(-100, 100), rng.uniform(-20, 140), rng.uniform(4, 18)) for _ in range(18)]
    craters.append((0, 0, 0))
    for v in bm.verts:
        x, y = v.co.x, v.co.y
        z = .25 * math.sin(x * .21) * math.cos(y * .17) + .15 * rng.random()
        for cx, cy, cr in craters:
            if cr == 0: continue
            d = math.hypot(x - cx, y - cy) / cr
            if d < 1: z -= (1 - d * d) * cr * .18
            elif d < 1.3: z += (1.3 - d) * cr * .25
        v.co.z = z
    bm.to_mesh(me); bm.free()
    me.materials.append(mat("regolith", srgb("#9b9892"), 1.0))
    ob = bpy.data.objects.new("lunar", me)
    bpy.context.scene.collection.objects.link(ob)
    return ob

# ---------------------------------------------------------------- shot logic
def smooth(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def jump_curve(t, t0, t_air, h):
    """Returns (z, phase) with phase in {'pre','air','post'}."""
    if t < t0: return 0.0, "pre", 0
    u = (t - t0) / t_air
    if u > 1: return 0.0, "post", u
    return 4 * h * u * (1 - u), "air", u

def flail(t, k=1.0):
    return dict(arm_side=2.2 + .5 * math.sin(t * 22 * k), arm_fwd=.4 * math.sin(t * 17 * k),
                legs=(.6 * math.sin(t * 19 * k), -.6 * math.sin(t * 19 * k)), mouth=2.4)

class Shot:
    def __init__(self, beat, rng):
        self.b = beat; self.rng = rng
        self.extra = []

    # ---- setup per shot type
    def setup(self):
        b, rng = self.b, self.rng
        kind = b["shot"]
        self.kind = kind
        if kind in ("intro", "street", "crater"):
            self.nwin = build_street(rng)
            build_city(rng, 360, 70)
            self.guy = Char("guy", GUY, (.9, 2.2, .07))
            self.friend = Char("fr", FRIEND, (-1.6, 1.0, .07), rotz=-0.5)
            self.cam, self.tgt = camera(26)
            if self.nwin:
                nx, ny, nz = self.nwin
                self.neighbor = empty("nb", (nx, ny + .4, nz - .9))
                box_mesh("nb_head", [(0, 0, .95, .44, .42, .44)], mat("nbskin", srgb("#f1c6a8")), self.neighbor)
                box_mesh("nb_hair", [(0, .05, 1.2, .5, .5, .16), (0, .18, .85, .52, .2, .7)], mat("nbhair", srgb("#7a3b1c")), self.neighbor)
                box_mesh("nb_body", [(0, 0, .35, .56, .3, .7)], mat("nbtop", srgb("#d8577a")), self.neighbor)
                box_mesh("nb_eyes", [(.1, -.22, 1.0, .08, .02, .08), (-.1, -.22, 1.0, .08, .02, .08)], mat("pupil", (0, 0, 0)), self.neighbor)
                self.nb_mouth = box_mesh("nb_mouth", [(0, 0, 0, .12, .02, .1)], mat("mouth", (0, 0, 0)), self.neighbor, (0, -.22, .82))
                self.neighbor.hide_render = True
            if kind == "crater":
                self.crater = box_mesh("crater", [(0, 0, 0, 1, 1, 1)], mat("crater", srgb("#2a2622"), 1.0), loc=(.9, 2.2, .08))
                rub = [(math.cos(a) * 3.2, math.sin(a) * 3.2, .3, rng.uniform(.4, 1), rng.uniform(.4, 1), rng.uniform(.3, .8))
                       for a in [k / 22 * 6.283 for k in range(22)]]
                self.rubble = box_mesh("rubble", rub, mat("sidewalk", (0, 0, 0)), loc=(.9, 2.2, 0))
                self.dust = []
                dm = mat("dust", srgb("#c8c0b0"), 1.0)
                for k in range(26):
                    a = k / 26 * 6.283
                    self.dust.append((box_mesh(f"dust{k}", [(0, 0, 0, 1, 1, 1)], dm), a, rng.uniform(.6, 1.2)))
        elif kind == "apex_city":
            world_gradient(srgb("#cfe3f5"), srgb("#5b9be0"), 1.0)
            sun((-0.5, -0.9, 0.8), 4.2)
            build_city(rng, 900, 40)
            self.guy = Char("guy", GUY, (0, 0, 0))
            self.cam, self.tgt = camera(30)
            if b["n"] >= 9:
                self.birds = []
                bm_ = mat("bird", srgb("#555a66"))
                for k in range(5):
                    self.birds.append(box_mesh(f"bird{k}", [(0, 0, 0, .3, .6, .2), (.45, 0, .05, .6, .25, .05), (-.45, 0, .05, .6, .25, .05)], bm_))
        elif kind in ("apex_sky", "apex_plane"):
            h = b["h"]
            t = min(1, math.log2(h / 1000) / 6)  # 1km..64km
            hor = [srgb("#d6e6f5"), srgb("#9cc0e6"), srgb("#6c8fc0")]
            zen = [srgb("#4f8fdc"), srgb("#1d3f8f"), srgb("#02040d")]
            lerp = lambda a, c, u: tuple(a[i] + (c[i] - a[i]) * u for i in range(3))
            hz = lerp(hor[0], hor[1], t * 2) if t < .5 else lerp(hor[1], hor[2], (t - .5) * 2)
            zn = lerp(zen[0], zen[1], t * 2) if t < .5 else lerp(zen[1], zen[2], (t - .5) * 2)
            world_gradient(hz, zn, 1.0, stars=t > .7)
            sun((-0.5, -0.9, 0.7), 4.5)
            ground_far()
            if h < 3000:
                build_city(rng, 900, 0)
            clouds(rng)
            self.guy = Char("guy", GUY, (0, 0, h))
            self.cam, self.tgt = camera(30)
            if kind == "apex_plane":
                self.plane = airliner((0, 0, 0))
            if b["n"] == 15:
                vm = bpy.data.materials.new("vapor")
                vm.use_nodes = True
                p = vm.node_tree.nodes.get("Principled BSDF")
                p.inputs["Base Color"].default_value = (1, 1, 1, 1)
                p.inputs["Alpha"].default_value = .35
                self.vapor = cone("vapor", 0.2, 2.2, 3.0, vm, 16)
            if b["n"] == 18:
                fm = mat("fire", srgb("#ff7a1a"), emit=12)
                self.fire = [cone(f"fire{k}", .17, .02, .7, fm, 6) for k in range(2)]
        elif kind.startswith("space"):
            world_gradient((0, 0, 0), (0, 0, 0), 1.0, stars=True)
            sun((-0.6, -0.6, 0.5), 5.0)
            fill = bpy.data.lights.new("fill", "SUN"); fill.energy = .4; fill.color = (.6, .7, 1)
            fo = bpy.data.objects.new("fill", fill); bpy.context.scene.collection.objects.link(fo)
            fo.rotation_euler = Euler((math.radians(-60), 0, math.radians(30)))
            h = b["h"]
            Rr = 3000.0
            dist = Rr * (R + h) / R
            # Earth below and behind the guy
            u = min(1, max(0, math.log(h / 131e3) / math.log(30000e3 / 131e3)))
            lo, hi = Vector((0.15, 0.45, -1)).normalized(), Vector((0.5, 0.85, -0.42)).normalized()
            d = (lo.lerp(hi, u)).normalized()
            self.earth = earth(Rr, tuple(d * dist))
            self.earth.rotation_euler = (0.3, 0.2, b["n"] * .15)
            self.guy = Char("guy", GUY, (0, 0, 0))
            self.cam, self.tgt = camera(32)
            if kind == "space_iss":
                self.iss = iss((0, 0, 0))
            if kind == "space_sats":
                self.sats = [satellite(f"sat{k}", (0, 0, 0)) for k in range(2)]
            if kind == "space_moon":
                md = 384400e3 - h
                mr = 1737e3 / md * 6000 * 5   # exaggerated angular size
                self.moon = moon_sphere(mr * 2, (0.45 * 6000, 0.85 * 6000, 0.12 * 6000))
            if b["n"] == 22:
                self.guy.prop = box_mesh("chips", [(0, 0, -.75, .26, .1, .34)], mat("chips", srgb("#e8302a"), .4), self.guy.arms[0])
            if b["n"] == 26:
                self.guy.prop = box_mesh("phone", [(0, -.05, -.72, .09, .05, .18)], mat("phone", srgb("#111111"), .2), self.guy.arms[0])
        elif kind in ("moon_land", "moon_jump"):
            world_gradient((0, 0, 0), (0, 0, 0), 1.0, stars=True)
            sun((-0.8, -0.5, 0.35), 5.5, (1, 1, 1), 1.0)
            fill = bpy.data.lights.new("fill", "SUN"); fill.energy = .3; fill.color = (.6, .7, 1)
            fo = bpy.data.objects.new("fill", fill); bpy.context.scene.collection.objects.link(fo)
            fo.rotation_euler = Euler((math.radians(-50), 0, math.radians(200)))
            moon_surface(rng)
            self.earth = earth(4200, (19000, 59000, 21000))
            self.guy = Char("guy", GUY, (0, 0, 0))
            self.cam, self.tgt = camera(26)
            self.dust = []
            dm = mat("mdust", srgb("#a9a6a0"), 1.0)
            for k in range(30):
                a = k / 30 * 6.283
                self.dust.append((box_mesh(f"md{k}", [(0, 0, 0, 1, 1, 1)], dm), a, rng.uniform(.6, 1.3)))

    # ---- per-frame update
    def update(self, t):
        b, kind, D = self.b, self.kind, self.b["dur"]
        g = self.guy
        if kind == "intro":
            g.root.location = (.9, 2.2, .07)
            g.pose(arm_side=.12, mouth=1.6 if 2.0 < t < 2.6 else 1.0)
            self.friend.pose(arm_side=.12, arm_fwd=.9 if t < 1.6 else .2, arm_fwd_l=.1, mouth=1.6 if .2 < t < 1.6 and int(t * 9) % 2 else 1)
            u = smooth(t / D)
            self.cam.location = (-1.0 + 1.4 * u, -7.5 + 1.6 * u, 1.7)
            self.tgt.location = (.2, 2.0, 1.75 + .6 * u)
            return
        if kind == "street":
            h = b["h"]
            t_air = min(b["hang"], D - .85)
            t0 = .35
            z, ph, u = jump_curve(t, t0, t_air, h)
            g.root.location = (.9, 2.2, .07 + z)
            if ph == "pre":
                c = smooth(t / t0)
                g.pose(arm_side=.12 - .5 * c, arm_fwd=-.6 * c, squash=1 - .18 * c, lean=.1 * c)
            elif ph == "air":
                if u < .15: g.pose(arm_side=2.9, squash=1.12, legs=(.2, -.1))
                elif b["n"] >= 4: g.pose(**flail(t, 1.0))
                else: g.pose(arm_side=2.6 if u < .6 else 1.5, legs=(.3, -.2), squash=1.05)
            else:
                k = min(1, (t - t0 - t_air) / .25)
                sq = .7 + .3 * smooth(k) if b["n"] >= 5 else .85 + .15 * smooth(k)
                g.pose(arm_side=1.0 - .8 * smooth(k), squash=sq, mouth=2 if b["n"] >= 6 else 1)
                if b["n"] == 6 and (t - t0 - t_air) > .3:
                    g.pose(arm_side=.2, squash=.82, lean=.25, mouth=1.6 if int(t * 8) % 2 else 1.1)
            # friend reacts
            shocked = b["n"] >= 3 and ph != "pre"
            self.friend.pose(arm_side=.12, arm_fwd=2.6 if (b["n"] >= 5 and ph == "air") else (.4 if shocked else 0),
                             mouth=2.2 if shocked else 1, head_tilt=-.25 * (z / max(h, 1)) if ph == "air" else 0)
            # neighbor
            if hasattr(self, "neighbor"):
                self.neighbor.hide_render = b["n"] != 4
                self.nb_mouth.scale = (1, 1, 2.5 if (b["n"] == 4 and .9 < t < 1.6) else 1)
            # camera
            back = {1: 7.5, 2: 7.5, 3: 8, 4: 10, 5: 15, 6: 22}[b["n"]]
            self.cam.location = (-.6, 2.2 - back, 1.4)
            frame_h = .5 * z + .5 * min(h, 3) if b["n"] <= 4 else .6 * z + .9
            self.tgt.location = (.3, 2.2, 1.3 + frame_h)
            if b["n"] == 6 and ph == "post" and (t - t0 - t_air) < .3:
                s = .25 * (1 - (t - t0 - t_air) / .3)
                self.cam.location = (-.6 + self.rng.uniform(-s, s), 2.2 - back, 1.4 + self.rng.uniform(-s, s))
            return
        if kind == "apex_city":
            h = b["h"]
            tm = D * .55
            k = 7.0 / tm ** 2
            z = h - k * (t - tm) ** 2
            g.root.location = (0, 0, z)
            g.root.rotation_euler = (0, 0, .5 + .3 * t)
            g.pose(**flail(t, .8))
            self.cam.location = (-5.5, -7.5, h + 1.8)
            self.tgt.location = (0, 0, h - .2)
            if hasattr(self, "birds"):
                for i, bd in enumerate(self.birds):
                    bd.location = (-6 + i * 1.6 + 3 * t, 4 + i * .8, h + 1.5 + .5 * math.sin(i + t * 3))
                    bd.rotation_euler = (0, .4 * math.sin(t * 14 + i), .4)
            return
        if kind == "crater":
            ti = .55
            if t < ti:
                z = 60 * (1 - t / ti) ** 1.2
                g.root.location = (.9, 2.2, .07 + z)
                g.pose(arm_side=2.9, legs=(.1, -.1), mouth=2.4, squash=1.1)
            else:
                g.root.location = (.9, 2.2, -.05)
                k = t - ti
                g.pose(arm_side=.3 + 2.4 * (k > 1.0), squash=.7 + .3 * smooth(k / .5), mouth=1.4)
            sz = 0 if t < ti else 5.5
            self.crater.scale = (max(sz, .001), max(sz, .001), .06)
            self.rubble.scale = (1, 1, 0.001 if t < ti else 1)
            for ob, a, sp in self.dust:
                if t < ti:
                    ob.location = (0, 0, -50)
                else:
                    k = t - ti
                    r = 2 + 9 * sp * (1 - math.exp(-k * 3))
                    ob.location = (.9 + math.cos(a) * r, 2.2 + math.sin(a) * r * .7, .4 + 2.2 * sp * k * math.exp(-k))
                    s = (.5 + .9 * k) * sp * max(0, 1 - k / 2.5)
                    ob.scale = (s, s, s * .7)
            sh = .6 * math.exp(-(t - ti) * 5) if t > ti else 0
            self.cam.location = (-3 + self.rng.uniform(-sh, sh), -9.5, 3.2 + self.rng.uniform(-sh, sh))
            self.tgt.location = (.9, 2.2, .6 + (6 if t < ti else 0) * (1 - t / ti))
            return
        if kind in ("apex_sky", "apex_plane"):
            h = b["h"]
            tm = D * .55
            k = 6.0 / tm ** 2
            z = h - k * (t - tm) ** 2
            g.root.location = (0, 0, z)
            g.root.rotation_euler = (.2 * math.sin(t * 2), 0, .6 + .2 * t)
            if kind == "apex_plane":
                # rising slowly past the cockpit, waving
                z = h + 1.5 * (t / D - .5)
                g.root.location = (19.0, -5.0, h - 2.3 + 0.9 * t / D)
                g.root.rotation_euler = (0, 0, -.25)
                g.pose(arm_side=2.6 + .35 * math.sin(t * 12), arm_fwd_l=0, mouth=1.6 + .4 * math.sin(t * 9))
                self.plane.location = (0, 0, h - 1.0)
                self.cam.location = (27, -15.5, h + .2)
                self.tgt.location = (17.5, -2, h - .3)
                return
            if b["n"] == 12:
                g.pose(arm_side=2.4, arm_fwd=.6, mouth=2 if t < 1.3 else 1.2)
            else:
                g.pose(**flail(t, .6))
            self.cam.location = (-4.5, -7.0, h + 2.6)
            self.tgt.location = (0, 0, h - .4)
            if hasattr(self, "vapor"):
                on = t < .9
                self.vapor.location = (0, 0, z - 1.0) if on else (0, 0, -100)
                sc = 1 + 1.5 * t
                self.vapor.scale = (sc, sc, 1)
                self.vapor.rotation_euler = (math.pi, 0, 0)
            if hasattr(self, "fire"):
                for i, f in enumerate(self.fire):
                    f.parent = g.legs[i]
                    f.location = (0, 0, -1.25)
                    f.rotation_euler = (math.pi, 0, 0)
                    f.scale = (1, 1, 1 + .4 * math.sin(t * 40 + i))
            return
        if kind.startswith("space"):
            tm = D * .55
            k = 4.0 / tm ** 2
            z = -k * (t - tm) ** 2
            g.root.location = (0, 0, z)
            g.root.rotation_euler = (.25 * math.sin(t * .9), .2 * math.sin(t * .7), .7 + .15 * t)
            n = b["n"]
            if n == 22:
                g.pose(arm_side=.3, arm_fwd=1.6, arm_fwd_l=1.1, legs=(.2, -.1), mouth=1.4 if int(t * 6) % 2 else 1)
            elif n == 23:
                g.pose(arm_side=.15, arm_fwd=1.5, arm_fwd_l=1.5, legs=(.1, .1), head_tilt=.2)
            elif n == 26:
                g.pose(arm_side=.4, arm_fwd=2.6, legs=(.1, -.1), mouth=1)
            elif n >= 24:
                g.pose(arm_side=1.2, arm_fwd=.3, legs=(.25, -.25), mouth=1)
            else:
                g.pose(**flail(t, .35))
            self.cam.location = (-3.6, -5.6, 1.9)
            self.tgt.location = (0, 0, -0.1)
            if hasattr(self, "iss"):
                self.iss.location = (14 - 6 * t, 30, -6 + 2 * t)
                self.iss.rotation_euler = (.3, .1, .4)
            if hasattr(self, "sats"):
                self.sats[0].location = (8 - 5 * t, 14, 2 - t)
                self.sats[1].location = (-14 + 4 * t, 40, -6)
                for s_ in self.sats: s_.rotation_euler = (.2 * t, .5, .3 * t)
            return
        if kind == "moon_land":
            ti = 1.6
            if t < ti:
                z = 25 * (1 - t / ti) ** 1.5
                g.pose(arm_side=2.7, legs=(.2, -.2), mouth=2.2, squash=1.05)
            else:
                z = 0
                k = t - ti
                g.pose(arm_side=.4 + 1.3 * math.exp(-k * 2), squash=.75 + .25 * smooth(k / .7), mouth=1.4 if 2.5 < t < 4.0 and int(t * 7) % 2 else 1)
            g.root.location = (0, 0, .1 + z)
            for ob, a, sp in self.dust:
                if t < ti:
                    ob.location = (0, 0, -50)
                else:
                    k = t - ti
                    r = .6 + 5 * sp * (1 - math.exp(-k * 1.5))
                    ob.location = (math.cos(a) * r, math.sin(a) * r, .15 + 1.6 * sp * k * math.exp(-k * 1.2))
                    s = .18 * sp * max(0, 1 - k / 3)
                    ob.scale = (s, s, s)
            self.cam.location = (-2.8, -6.5, 1.0)
            self.tgt.location = (0, 0, 2.2 + max(0, 6 * (1 - t / ti)))
            return
        if kind == "moon_jump":
            t0 = 2.6
            if t < 2.0:
                g.pose(arm_side=.2, mouth=1.5 if .4 < t < 1.9 and int(t * 7) % 2 else 1)
                z = 0
            elif t < t0:
                c = smooth((t - 2.0) / .6)
                g.pose(arm_side=.2 - .5 * c, arm_fwd=-.6 * c, squash=1 - .2 * c)
                z = 0
            else:
                k = t - t0
                z = 60 * k * k + 12 * k
                g.pose(arm_side=2.9, squash=1.15, legs=(.1, -.1))
            g.root.location = (0, 0, .1 + z)
            for ob, a, sp in self.dust:
                if t < t0:
                    ob.location = (0, 0, -50)
                else:
                    k = t - t0
                    r = .6 + 4 * sp * (1 - math.exp(-k * 1.5))
                    ob.location = (math.cos(a) * r, math.sin(a) * r, .15 + 1.4 * sp * k * math.exp(-k * 1.2))
                    s = .16 * sp * max(0, 1 - k / 2.8)
                    ob.scale = (s, s, s)
            self.cam.location = (-2.6, -6.0, 1.1)
            self.tgt.location = (0, 0, 2.2 + min(z, 3) * .5)
            return


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--beat", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--still", type=float, default=None)
    ap.add_argument("--res", type=int, default=720)
    ap.add_argument("--samples", type=int, default=12)
    ap.add_argument("--start", type=int, default=0, help="skip frames already rendered below this local index")
    a = ap.parse_args(sys.argv[1:])
    s = reset()
    s.cycles.samples = a.samples
    s.cycles.adaptive_threshold = 0.03
    s.render.resolution_x = a.res
    s.render.resolution_y = int(a.res * 16 / 9)
    b = BEATS[a.beat]
    rng = random.Random(1000 + a.beat)
    shot = Shot(b, rng)
    shot.setup()
    nfr = round(b["dur"] * FPS)
    g0 = round(b["start"] * FPS)
    frames = [int(a.still * (nfr - 1))] if a.still is not None else range(a.start, nfr)
    for i in frames:
        shot.update(i / FPS)
        bpy.context.view_layer.update()
        s.render.filepath = a.out if a.still is not None else os.path.join(a.out, f"{g0 + i:05d}.png")
        if a.still is None and os.path.exists(s.render.filepath):
            continue
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
