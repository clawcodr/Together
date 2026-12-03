"""World builders: street (day / night / dawn), city, terrain, clouds, aircraft, space, Moon, news studio."""
import math, os, random
import bpy, bmesh
from mathutils import Vector, Euler
import lib
from lib import (mat, srgb, box_mesh, empty, ico, cone, sun, world_gradient, rod, area, point, glass_mat, emit_mat)
from chars import Char, PEDS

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
    a = ico("atmo", radius * 1.016, am, 4, loc)
    return ob

def moon_sphere(radius, loc):
    m = bpy.data.materials.new("moonm")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes.get("Principled BSDF")
    p.inputs["Roughness"].default_value = .95
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.0 / radius,) * 3
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = (*srgb("#8f8c86"), 1)
    ramp.color_ramp.elements[1].position = .52; ramp.color_ramp.elements[1].color = (*srgb("#cfccc4"), 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    ob = ico("moon", radius, m, 4, loc)
    rng = random.Random(3)
    for v in ob.data.vertices:
        v.co *= 1 + rng.uniform(-.008, .008)
    return ob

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


# ---------------------------------------------------------------- street
def street_row(rng, y_face, side, x0=-90, x1=260, prefix="r", night=False, low=None):
    """A row of buildings whose facade sits at y=y_face (side=+1: building extends to +Y, faces -Y)."""
    facades = ["#efe2c6", "#c0573f", "#86bdb1", "#e3ddd3", "#d3995f", "#9aa6c2", "#f4f1ea", "#b8664a"]
    awn = ["#d64545", "#1f7a5c", "#2b59c3", "#e0a21b", "#7c3aed"]
    win, lit, shop, awnings, trims, sills, acs = [], [], [], [], [], [], []
    x, idx = x0, 0
    while x < x1:
        w = rng.uniform(9, 15); hgt = rng.choice([10, 13, 16, 19, 24, 30, 38])
        if low and x <= low[0] <= x + w:
            hgt = low[1]
        col = mat(f"{prefix}fac{idx % len(facades)}", srgb(facades[idx % len(facades)]))
        depth = 14
        cy = y_face + side * depth / 2
        box_mesh(f"{prefix}b{idx}", [(x + w / 2, cy, hgt / 2, w - .25, depth, hgt)], col)
        trims.append((x + w / 2, cy, hgt + .3, w, depth + .5, .6))
        trims.append((x + w / 2, y_face - side * .08, 3.05, w - .25, .3, .25))
        if rng.random() < .6:
            acs.append((x + w * rng.uniform(.3, .7), cy + side * rng.uniform(-2, 3), hgt + 1.0, 1.6, 1.2, 1.1))
        fy = y_face - side * .06
        shop.append((x + w / 2, fy, 1.7, w - 1.6, .12, 2.6))
        awnings.append(((x + w / 2, y_face - side * .9, 3.4, w - 1.2, 1.8, .18), awn[idx % len(awn)]))
        for fz in range(1, int(hgt / 3.3)):
            for wx in range(int((w - 1) / 2.4)):
                cx = x + 1.5 + wx * 2.4
                bx = (cx, fy, fz * 3.3 + 1.3, 1.2, .14, 1.7)
                (lit if (night and rng.random() < .45) else win).append(bx)
                sills.append((cx, y_face - side * .14, fz * 3.3 + .4, 1.45, .3, .1))
        x += w; idx += 1
    box_mesh(f"{prefix}win", win, mat("glass_n" if night else "glass", srgb("#1d2a3d" if night else "#35577d"), .08, metal=.3))
    if lit:
        box_mesh(f"{prefix}lit", lit, mat("glass_lit", srgb("#ffcf86"), .3, emit=2.2))
    box_mesh(f"{prefix}shop", shop, mat("shopglass", srgb("#ffd9a0"), .2, emit=3.0 if night else 1.2))
    box_mesh(f"{prefix}trim", trims, mat("trim", srgb("#5d6066")))
    box_mesh(f"{prefix}sill", sills, mat("sill", srgb("#d9d4cc")))
    if acs:
        box_mesh(f"{prefix}ac", acs, mat("acunit", srgb("#b9bec6"), .5), bevel=.05)
    for k, (bx, colr) in enumerate(awnings):
        box_mesh(f"{prefix}awn{k}", [bx], mat(f"awn{colr}", srgb(colr), .6), bevel=.03)


RIM = (2.95, 2.6, 3.05)

def hoop():
    parts = {}
    parts["pole"] = box_mesh("pole", [(4.2, 2.6, 1.7, .16, .16, 3.6)], mat("pole", srgb("#2e2e33"), .4, metal=.6), bevel=.02)
    box_mesh("hbase", [(4.2, 2.6, .12, .7, .7, .24)], mat("pole", (0, 0, 0)), bevel=.02)
    piv = empty("hoop_piv", (4.2, 2.6, 3.4))
    parts["piv"] = piv
    box_mesh("support", [(-.5, 0, 0, 1.0, .1, .1)], mat("pole", (0, 0, 0)), piv)
    box_mesh("board", [(-.95, 0, .15, .06, 1.8, 1.1)], mat("board", srgb("#f7f7f7"), .3), piv, bevel=.02)
    box_mesh("boardline", [(-.99, 0, -.05, .02, .6, .45)], mat("boardred", srgb("#d64545")), piv)
    rim = empty("rim", (RIM[0] - 4.2, 0, RIM[2] - 3.4), piv)
    parts["rim"] = rim
    box_mesh("rimring", [(.26 * math.cos(a), .26 * math.sin(a), 0, .1, .1, .04) for a in [k / 12 * 2 * math.pi for k in range(12)]],
             mat("rimm", srgb("#ff6a1a"), .4), rim)
    net = empty("net", (0, 0, 0), rim)
    parts["net"] = net
    nm = mat("netm", srgb("#f2f2f2"), .9)
    for k in range(10):
        a = k / 10 * 2 * math.pi
        rod(f"net{k}", (.25 * math.cos(a), .25 * math.sin(a), 0), (.16 * math.cos(a + .3), .16 * math.sin(a + .3), -.45), .02, nm, net)
    box_mesh("netring", [(.165 * math.cos(a), .165 * math.sin(a), -.42, .07, .07, .02) for a in [k / 10 * 2 * math.pi for k in range(10)]], nm, net)
    return parts


def build_street(rng, mode="day", low=(1.9, 8.4), city=True, peds=True):
    night = mode == "night"
    if mode == "day":
        world_gradient(srgb("#f3efe6"), srgb("#6aa4e6"), 1.25)
        sun((-0.35, -0.75, 0.55), 5.5, (1, .9, .78), 2.0)
    elif mode == "dawn":
        world_gradient(srgb("#ffb27a"), srgb("#5470b0"), 1.1)
        sun((-0.9, -0.35, 0.16), 4.5, (1, .66, .42), 2.0)
    else:
        world_gradient(srgb("#24305a"), srgb("#03050c"), .6, stars=True)
        sun((-0.3, 0.6, 0.6), .35, (.55, .65, 1.0), 1.0)
    asphalt, side, line = mat("asphalt", srgb("#34363d"), .9), mat("sidewalk", srgb("#c9c4ba")), mat("line", srgb("#f0d35a"))
    box_mesh("ground", [(80, 0, -.05, 600, 400, .1)], mat("asphalt2", srgb("#3b3d45")))
    box_mesh("road", [(80, -5.5, -.02, 600, 9, .1)], asphalt)
    box_mesh("roadlines", [(x, -5.5, .035, 2.4, .16, .02) for x in range(-100, 300, 6)], line)
    box_mesh("walk", [(80, 2.0, 0, 600, 7, .16), (80, -12.6, 0, 600, 5.2, .16)], side)
    box_mesh("tiles", [(x, 2.0, .082, .05, 7, .005) for x in range(-60, 200, 2)], mat("tileline", srgb("#b3ada2")))
    box_mesh("curb", [(80, -1.45, .02, 600, .25, .22), (80, -10.0, .02, 600, .25, .22)], mat("curb", srgb("#9c978e")))
    box_mesh("cross", [(-8, -5.5 + k * 1.1 - 3.8, .04, 3.0, .55, .02) for k in range(8)], mat("zebra", srgb("#efefef")))
    parts = hoop()
    street_row(rng, 5.5, 1, prefix="n", night=night, low=low)
    street_row(rng, -15.2, -1, prefix="s", night=night)
    leaf = mat("leaf", srgb("#5aa83f"), .8)
    for tx in range(-40, 200, 14):
        for ty in (-1.0, -10.4):
            if ty == -1.0 and -34 < tx < 8: continue
            box_mesh(f"trunk{tx}{ty}", [(tx, ty, 1.3, .3, .3, 2.6)], mat("trunk", srgb("#6b4a2b")))
            box_mesh(f"leaf{tx}{ty}", [(tx, ty, 3.4, 2.6, 2.6, 2.0), (tx + .3, ty - .2, 4.5, 1.7, 1.7, 1.1),
                                       (tx - .5, ty + .4, 3.0, 1.4, 1.4, 1.2)], leaf, bevel=.05)
            box_mesh(f"planter{tx}{ty}", [(tx, ty, .2, 1.2, 1.2, .1)], mat("planter", srgb("#7a6a55")))
    carcols = ["#3a78d8", "#e5e7eb", "#d64545", "#111827", "#f2b705", "#6b7280"]
    for k, cx in enumerate(range(-30, 220, 11)):
        if rng.random() < .3: continue
        cy = -2.6 if k % 2 else -8.8
        cc = carcols[k % len(carcols)]
        box_mesh(f"car{k}", [(cx, cy, .7, 4.3, 1.9, .8), (cx - .2, cy, 1.4, 2.5, 1.75, .7)], mat(f"car{cc}", srgb(cc), .25), bevel=.08)
        box_mesh(f"carg{k}", [(cx - .2, cy, 1.42, 2.52, 1.77, .5)], mat("carglass", srgb("#1b2533"), .05))
        box_mesh(f"carw{k}", [(cx - 1.4, cy + .95, .35, .7, .25, .7), (cx + 1.4, cy + .95, .35, .7, .25, .7),
                              (cx - 1.4, cy - .95, .35, .7, .25, .7), (cx + 1.4, cy - .95, .35, .7, .25, .7)], mat("tire", srgb("#151515")))
        box_mesh(f"carl{k}", [(cx + 2.16, cy + .6, .8, .05, .35, .18), (cx + 2.16, cy - .6, .8, .05, .35, .18)],
                 mat("headl", srgb("#fff4d6"), .2, emit=4 if night else .5))
        box_mesh(f"cart{k}", [(cx - 2.16, cy + .6, .85, .05, .35, .15), (cx - 2.16, cy - .6, .85, .05, .35, .15)],
                 mat("taill", srgb("#d61f1f"), .3, emit=3 if night else .3))
    bulb = mat("bulb", srgb("#ffe2a8"), .3, emit=12 if night else 0.0)
    for lx in range(-20, 200, 22):
        box_mesh(f"lamp{lx}", [(lx, -1.1, 2.8, .14, .14, 5.6), (lx, -1.7, 5.6, .14, 1.2, .14), (lx, -2.3, 5.5, .45, .35, .14)],
                 mat("pole", (0, 0, 0)))
        box_mesh(f"bulb{lx}", [(lx, -2.3, 5.41, .35, .25, .04)], bulb)
        if night and lx < 90:
            point(f"lampl{lx}", (lx, -2.3, 5.2), 900, (1, .78, .5), .3)
    for k, hx in enumerate([-14, 12, 46]):
        box_mesh(f"hydrant{k}", [(hx, -.9, .45, .3, .3, .7), (hx, -.9, .85, .22, .22, .15), (hx, -.9, .55, .5, .14, .12)],
                 mat("hydrant", srgb("#d64545"), .4), bevel=.02)
    box_mesh("bench", [(-6, 4.6, .45, 2.2, .5, .08), (-6, 4.85, .75, 2.2, .06, .5), (-6.95, 4.6, .22, .08, .45, .45),
                       (-5.05, 4.6, .22, .08, .45, .45)], mat("benchwood", srgb("#8a5a35"), .7))
    box_mesh("bin", [(-2.5, 4.9, .5, .6, .6, .9)], mat("bin", srgb("#2f5d50"), .5), bevel=.04)
    box_mesh("sign", [(15, -1.15, 1.6, .08, .08, 3.2), (15, -1.15, 3.1, .05, .7, .7)], mat("signm", srgb("#1f6f3f"), .4))
    if peds and not night:
        for k, px in enumerate([14, 21, 29, 38, 52]):
            p = Char(f"ped{k}", PEDS[k % len(PEDS)], (px, rng.uniform(1.0, 4.0), .08), rotz=rng.choice([1.57, -1.57, 3.0]))
            p.pose(arm_side=.1, arm_fwd=rng.uniform(-.3, .3))
    if city:
        build_city(rng, 1100, 0, corridor=(-40, 27), xr=(-100, 270))
    return parts


def build_city(rng, extent=700, near_clear=60, corridor=None, xr=None):
    cols = ["#e7d3b0", "#b5523b", "#7fb3a8", "#d9d4cc", "#c98f5c", "#8e9ab5", "#f0efe9"]
    per = {c: [] for c in cols}
    roofs, wins = [], []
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
                if corridor and xr and xr[0] - w < cx < xr[1] + w and corridor[0] - dpt / 2 < cy < corridor[1] + dpt / 2:
                    continue
                per[rng.choice(cols)].append((cx, cy, hgt / 2, w, dpt, hgt))
                roofs.append((cx, cy, hgt + .3, w * .6, dpt * .6, .6))
                if d < 400:
                    for fz in range(1, int(hgt / 4)):
                        wins.append((cx, cy, fz * 4, w + .1, dpt + .1, .5))
    for c, bx in per.items():
        if bx:
            box_mesh(f"city{c}", bx, mat(f"cityfac{c}", srgb(c)))
    box_mesh("roofs", roofs, mat("roof", srgb("#5d6066")))
    if wins:
        box_mesh("citywin", wins, mat("citywinm", srgb("#4a6585"), .2, metal=.2))
    box_mesh("cityground", [(0, 0, -.07, extent * 2.2, extent * 2.2, .1)], mat("asphalt", srgb("#3b3d45")))
    gm = mat("park", srgb("#5d9a45"), .9)
    box_mesh("parks", [(rng.uniform(-extent, extent), rng.uniform(-extent, extent), -.01, rng.uniform(40, 120), rng.uniform(40, 120), .06)
                       for _ in range(30)], gm)


def window_bay(x, zc=5.7, y=5.5):
    """Lit apartment bay window sticking out of the north facade."""
    frame = mat("wframe", srgb("#f4f1ea"), .5)
    wall = mat("bayw", srgb("#c0573f"))
    box_mesh("bay", [(x - 1.05, y - .45, zc, .3, .9, 2.0), (x + 1.05, y - .45, zc, .3, .9, 2.0), (x, y - .45, zc + .9, 2.4, .9, .25),
                     (x, y - .5, zc - 1.55, 2.4, 1.0, 1.4)], wall)
    box_mesh("bayframe", [(x, y - .92, zc - .82, 2.0, .12, .1), (x, y - .92, zc + .78, 2.0, .1, .1), (x - .9, y - .92, zc, .1, .1, 1.6),
                          (x + .9, y - .92, zc, .1, .1, 1.6), (x, y - 1.0, zc - .86, 2.3, .35, .08)], frame)
    box_mesh("room", [(x, y - .02, zc, 2.0, .04, 1.8)], mat("roomwall", srgb("#f1dfbd"), .9))
    box_mesh("picture", [(x + .55, y - .06, zc + .3, .45, .03, .35)], mat("picture", srgb("#3b6fd1"), .5))
    box_mesh("curtains", [(x - .72, y - .3, zc + .05, .25, .06, 1.5), (x + .72, y - .3, zc + .05, .25, .06, 1.5)],
             mat("curtain", srgb("#f2b4c2"), .9))
    box_mesh("plant", [(x - .55, y - .95, zc - .7, .22, .22, .22)], mat("pot", srgb("#b8664a")))
    box_mesh("plantl", [(x - .55, y - .95, zc - .45, .32, .32, .3)], mat("leaf", srgb("#5aa83f"), .8), bevel=.03)
    point("roomlight", (x, y - .6, zc + .6), 60, (1, .85, .6), .4)


def folding_chair(loc, rotz=0.0):
    root = empty("chair", loc); root.rotation_euler = (0, 0, rotz)
    fab, metal = mat("chairfab", srgb("#2b59c3"), .8), mat("chairmet", srgb("#9aa0a6"), .3, metal=.7)
    box_mesh("seat", [(0, 0, .5, .6, .55, .06)], fab, root)
    box_mesh("cback", [(0, .3, .85, .6, .06, .55)], fab, root)
    box_mesh("clegs", [(.27, -.22, .25, .04, .04, .5), (-.27, -.22, .25, .04, .04, .5), (.27, .3, .5, .04, .04, 1.0),
                       (-.27, .3, .5, .04, .04, 1.0)], metal, root)
    box_mesh("cup", [(.42, -.1, .62, .1, .1, .16)], mat("cupred", srgb("#d64545"), .4), root)
    return root


def flag(loc):
    root = empty("flag", loc)
    rod("flagpole", (0, 0, 0), (0, 0, 2.6), .04, mat("chairmet", srgb("#9aa0a6"), .3, metal=.7), root)
    rod("flagbar", (0, 0, 2.55), (1.3, 0, 2.55), .03, mat("chairmet", (0, 0, 0)), root)
    red, wht, blu = mat("fr", srgb("#c8102e"), .7), mat("fw", srgb("#f4f4f4"), .7), mat("fb", srgb("#0a3161"), .7)
    stripes = [(.65, 0, 2.5 - k * .11, 1.3, .02, .11) for k in range(7)]
    box_mesh("flagr", stripes[0::2], red, root)
    box_mesh("flagw", stripes[1::2], wht, root)
    box_mesh("flagb", [(.28, -.005, 2.33, .56, .03, .45)], blu, root)
    return root


# ---------------------------------------------------------------- aircraft / space hardware
def airliner(loc):
    root = empty("plane", loc)
    white, blue, glass = mat("pl_white", srgb("#f2f2f2"), .35), mat("pl_blue", srgb("#1f4e9e"), .35), mat("pl_glass", srgb("#111827"), .1)
    grey = mat("pl_grey", srgb("#c9ced6"), .45)
    box_mesh("fus", [(-1.5, 0, 0, 35, 4, 4), (-20.5, 0, .5, 5, 2.6, 2.6), (-24, 0, .9, 2.5, 1.4, 1.4)], white, root, bevel=.15)
    # hollow cockpit x 16..20.2
    box_mesh("ck", [(18.1, 0, -1.9, 4.2, 4, .2), (18.1, 0, 1.9, 4.2, 4, .2), (18.1, 1.9, 0, 4.2, .2, 4),
                    (18.1, -1.9, -1.0, 4.2, .2, 2.0), (18.1, -1.9, 1.62, 4.2, .2, .76), (16.55, -1.9, .7, 1.1, .2, 1.0),
                    (19.85, -1.9, .7, .7, .2, 1.0)], white, root)
    box_mesh("ckin", [(18.1, 0, -1.75, 4.0, 3.6, .1), (18.1, 1.75, 0, 4.0, .1, 3.6), (16.3, 0, 0, .1, 3.6, 3.6)],
             mat("ckint", srgb("#3a3f4a"), .7), root)
    box_mesh("panel", [(19.7, 0, -.2, .6, 3.2, .9)], mat("ckpanel", srgb("#1f232b"), .5), root)
    box_mesh("screens", [(19.38, -.6, .1, .04, .5, .35), (19.38, .6, .1, .04, .5, .35)], mat("ckscr", srgb("#4fd1ff"), .3, emit=3), root)
    box_mesh("nose", [(21.2, 0, -.15, 2.0, 3.6, 3.5), (22.6, 0, -.35, 1.2, 2.7, 2.6), (23.5, 0, -.5, .8, 1.5, 1.5)], white, root, bevel=.2)
    box_mesh("windsh", [(21.0, -1.05, 1.1, 1.3, 1.2, .5), (21.0, 1.05, 1.1, 1.3, 1.2, .5)], glass, root)
    box_mesh("wing", [(2, 0, -1.0, 7, 36, .5), (-21, 0, .9, 3.5, 12, .35), (-21.5, 0, 4.3, 4.2, .4, 6.4)], white, root)
    box_mesh("winglet", [(0.2, 18, 0, 1.6, .2, 2.0), (0.2, -18, 0, 1.6, .2, 2.0)], blue, root)
    box_mesh("stripe", [(-1.5, 0, -.5, 35.2, 4.1, .4), (-21.5, 0, 6.2, 4.4, .5, 2.2)], blue, root)
    box_mesh("belly", [(-1.5, 0, -1.6, 35, 4.05, .8)], grey, root)
    box_mesh("engines", [(4, 8, -2.4, 5, 2.3, 2.3), (4, -8, -2.4, 5, 2.3, 2.3)], mat("pl_eng", srgb("#9aa3ad"), .4, metal=.5), root, bevel=.15)
    box_mesh("intakes", [(6.52, 8, -2.4, .06, 1.9, 1.9), (6.52, -8, -2.4, .06, 1.9, 1.9)], mat("pl_intake", srgb("#1c1f26"), .4), root)
    xs = [x for x in range(-15, 15, 1)]
    box_mesh("pwin", [(x + .3, -2.02, .6, .5, .05, .6) for x in xs], glass, root)
    # a kid and a grandma in the windows
    faces = [(12.3, "#f1c6a8"), (9.3, "#8d5a3b"), (5.3, "#e0ac85")]
    for k, (fx, sk) in enumerate(faces):
        box_mesh(f"pax{k}", [(fx, -2.045, .58, .4, .03, .45)], mat(f"paxs{k}", srgb(sk)), root)
        box_mesh(f"paxe{k}", [(fx + .09, -2.065, .64, .07, .02, .09), (fx - .09, -2.065, .64, .07, .02, .09)], mat("pupil", (0, 0, 0)), root)
        box_mesh(f"paxm{k}", [(fx, -2.065, .45, .12, .02, .1)], mat("mouth", (0, 0, 0)), root)
    box_mesh("door", [(14.5, -2.03, 0, 1.2, .04, 2.6)], grey, root)
    point("cklight", (18, -.6, 1.2), 25, (1, .9, .8), .3)
    return root


def iss(loc):
    root = empty("iss", loc)
    gold, panel, white = mat("gold", srgb("#c9a24a"), .3, metal=.8), mat("panel", srgb("#1c2a5e"), .2, metal=.3), mat("isswhite", srgb("#e6e6e6"), .5)
    box_mesh("truss", [(0, 0, 0, 44, 1.2, 1.2)], mat("truss", srgb("#b0b5bc"), .4, metal=.5), root)
    box_mesh("modules", [(0, 0, 0, 4, 20, 4), (0, -13, 0, 3, 6, 3), (5, 3, 0, 6, 3.5, 3.5), (-5, -4, 0, 6, 3.2, 3.2),
                         (0, 11, 0, 3.4, 4, 3.4)], white, root, bevel=.3)
    box_mesh("foil", [(0, 6, 2.05, 3, 3, .1), (5, 3, 1.8, 3, 2, .1)], gold, root)
    box_mesh("cupola", [(0, -4, -2.4, 1.8, 1.8, 1.0)], mat("cupglass", srgb("#3b5b7f"), .1, metal=.3), root)
    pans, grid = [], []
    for x in (-20, -14, 14, 20):
        for s in (1, -1):
            pans.append((x, s * 10, 0, 4.2, 17, .12))
            for k in range(6):
                grid.append((x, s * 10 - 8 + k * 3.2, .07, 4.3, .08, .03))
    box_mesh("panels", pans, panel, root)
    box_mesh("pgrid", grid, mat("pgridm", srgb("#c9a24a"), .4, metal=.6), root)
    box_mesh("radiators", [(-7, 0, 3.5, 2, 9, .1), (7, 0, 3.5, 2, 9, .1)], mat("rad", srgb("#f4f4f4"), .6), root)
    return root


# ---------------------------------------------------------------- news studio
def uv_plane(name, w, h, material, loc, rot=(math.pi / 2, 0, 0)):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = rot
    return ob


def news_studio(img_path=None):
    world_gradient(srgb("#0b1020"), srgb("#05070d"), .3)
    box_mesh("nfloor", [(0, 0, -.05, 40, 40, .1)], mat("nfloor", srgb("#1a2233"), .22, metal=.2))
    box_mesh("nwall", [(0, 6.2, 4, 40, .4, 10)], mat("nwall", srgb("#0f2350"), .6))
    box_mesh("nstrips", [(x, 5.95, 3.5, .12, .05, 7) for x in (-6.5, -4.5, 4.5, 6.5, 8.5, -8.5)], emit_mat("nstrip", srgb("#3b82f6"), 6))
    box_mesh("nband", [(0, 5.95, .6, 40, .05, .1)], emit_mat("nband", srgb("#ef4444"), 6))
    box_mesh("nglobe", [(-3.2, 5.9, 3.2, 2.2, .1, 2.2)], mat("nglobem", srgb("#1e3a8a"), .4))
    if img_path and os.path.exists(img_path):
        im = bpy.data.images.load(img_path)
        sm = bpy.data.materials.new("screen")
        sm.use_nodes = True
        nt = sm.node_tree; nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission"); tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = im; em.inputs["Strength"].default_value = 1.4
        nt.links.new(tx.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], out.inputs[0])
        w = 2.1; h = w * im.size[1] / max(im.size[0], 1)
    else:
        sm = emit_mat("screen", srgb("#2563eb"), 2); w, h = 2.1, 3.7
    uv_plane("screen", w, h, sm, (2.3, 5.85, 2.6))
    box_mesh("screenframe", [(2.3, 5.95, 2.6, w + .2, .1, h + .2)], mat("sframe", srgb("#0a0a0a"), .3))
    box_mesh("desk", [(0, -.45, .55, 3.4, .9, 1.1)], mat("deskw", srgb("#e9eaee"), .25), bevel=.04)
    box_mesh("desktop", [(0, -.25, 1.13, 3.6, 1.3, .07)], mat("desktop", srgb("#11151f"), .2, metal=.3), bevel=.02)
    box_mesh("desklogo", [(0, -.91, .62, 1.4, .02, .3)], emit_mat("desklogo", srgb("#ef4444"), 4))
    box_mesh("papers", [(-.25, -.45, 1.18, .42, .55, .02)], mat("paper", srgb("#f8f8f8"), .8))
    box_mesh("mug", [(.85, -.4, 1.25, .14, .14, .18)], mat("cupred", srgb("#d64545"), .4))
    a = Char("anchor", __import__("chars").ANCHOR, (0, .1, -.05), style="suit")
    area("key", (-2.5, -4.5, 3.6), (0, .1, 1.9), 2.5, 600, (1, .95, .9))
    area("fill", (3.2, -3.5, 2.6), (0, .1, 1.8), 3, 180, (.85, .9, 1))
    area("rim", (0, 3.0, 4.2), (0, .1, 1.9), 2, 400, (.6, .75, 1))
    return a
