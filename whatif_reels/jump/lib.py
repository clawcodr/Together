"""Blender helpers shared by the jump reel: materials, meshes, lights, world, camera."""
import math, os, random, sys
import bpy, bmesh
from mathutils import Vector, Euler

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
        s.view_settings.look = "None"
        s.view_settings.exposure = 0.1
    except Exception:
        pass
    return s

MATS = {}
HAZE = None   # (rgb, start_m, end_m, max_fac) - atmospheric perspective baked into every material

def add_haze(m):
    if not HAZE:
        return
    col, start, end, mx = HAZE
    nt = m.node_tree
    out = nt.nodes.get("Material Output")
    src = out.inputs["Surface"].links[0].from_socket
    cd = nt.nodes.new("ShaderNodeCameraData")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = start
    mr.inputs["From Max"].default_value = end
    mr.inputs["To Max"].default_value = mx
    nt.links.new(cd.outputs["View Distance"], mr.inputs["Value"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    em.inputs["Strength"].default_value = 1.0
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs["Result"], mix.inputs[0])
    nt.links.new(src, mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])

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
    add_haze(m)
    MATS[name] = m
    return m

def srgb(h):
    """hex -> linear rgb"""
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

def box_mesh(name, boxes, material, parent=None, loc=(0, 0, 0), bevel=0.0):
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
    if bevel:
        bv = ob.modifiers.new("bevel", "BEVEL")
        bv.width = bevel
        bv.segments = 2
        bv.limit_method = "ANGLE"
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

def cone(name, r1, r2, depth, material, segs=12, cap=False):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, segments=segs, radius1=r1, radius2=r2, depth=depth)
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

def dof(cam, target, fstop):
    cam.data.dof.use_dof = True
    cam.data.dof.focus_object = target
    cam.data.dof.aperture_fstop = fstop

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


def rod(name, p0, p1, th, material, parent=None):
    """Thin box from p0 to p1."""
    p0, p1 = Vector(p0), Vector(p1)
    L = (p1 - p0).length
    ob = box_mesh(name, [(0, 0, L / 2, th, th, L)], material, parent, loc=p0)
    ob.rotation_euler = (p1 - p0).to_track_quat("Z", "Y").to_euler()
    return ob

def area(name, loc, target, size, energy, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.size = size; ld.energy = energy; ld.color = color
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob

def point(name, loc, energy, color=(1, .8, .55), radius=.1):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy = energy; ld.color = color; ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob

def glass_mat(name, color=(.8, .9, 1), alpha=.18):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = .05
    p.inputs["Alpha"].default_value = alpha
    return m

def emit_mat(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1); em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    return m

def smooth(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def lerp(a, b, u):
    if isinstance(a, (int, float)): return a + (b - a) * u
    if isinstance(a, Vector): return a.lerp(Vector(b), u)
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(len(a)))

def wob(t, amp, f=1.0, seed=0.0):
    """Deterministic handheld wobble (same t -> same offset)."""
    s = seed * 7.13
    return (amp * (math.sin(t * 1.3 * f + s) * .6 + math.sin(t * 3.1 * f + 2 * s) * .4),
            amp * (math.sin(t * 1.7 * f + 3 * s) * .6 + math.sin(t * 2.9 * f + s) * .4),
            amp * (math.sin(t * 1.1 * f + 5 * s) * .6 + math.sin(t * 3.7 * f + 4 * s) * .4))

def shake(t, t_hit, amp, decay=6.0):
    if t < t_hit: return (0, 0, 0)
    a = amp * math.exp(-(t - t_hit) * decay)
    return (a * math.sin(t * 91), a * math.sin(t * 77 + 1), a * math.sin(t * 83 + 2))

def orbit(c, d, yaw, pitch):
    return (c[0] + d * math.cos(pitch) * math.cos(yaw), c[1] + d * math.cos(pitch) * math.sin(yaw), c[2] + d * math.sin(pitch))

def facing(dx, dy):
    """rotz that makes a Char (front = -Y) face direction (dx, dy)."""
    return math.atan2(dx, -dy)
