"""Crowd tools: tens of thousands of low-poly bros as numpy-built meshes (with a grow-in shape key),
and a voronoi 'crowd' material that reads as solid bros from far away (optionally masked in over time)."""
import math
import numpy as np
import bpy
import lib
from lib import srgb, mat

SKINS = ["#e8b58c", "#6b4128", "#f1c6a8", "#8d5a3b", "#e0ac85", "#5c3a24"]
HOOD = ["#f2b705", "#1f9d6b", "#3b6fd1", "#d64545", "#7c3aed", "#111827", "#e5e7eb", "#c2410c", "#0ea5e9", "#ec4899",
        "#6b7280", "#16a34a"]
PANTS = ["#3d5a8a", "#2b2b2b", "#374151", "#1e3a8a"]
CROWD_COLS = HOOD + ["#2a1a10", "#111111", "#e8b58c", "#8d5a3b", "#2a1a10", "#111111"]


def _haze(nt, shader_socket):
    """Same atmospheric perspective lib.add_haze bakes in, applied to one shader branch."""
    if not lib.HAZE:
        return shader_socket
    col, start, end, mx = lib.HAZE
    cd = nt.nodes.new("ShaderNodeCameraData")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = start; mr.inputs["From Max"].default_value = end
    mr.inputs["To Max"].default_value = mx
    nt.links.new(cd.outputs["View Distance"], mr.inputs["Value"])
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1)
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(mr.outputs["Result"], mix.inputs[0])
    nt.links.new(shader_socket, mix.inputs[1]); nt.links.new(em.outputs[0], mix.inputs[2])
    return mix.outputs[0]


def crowd_mat(name, scale, masked=False, mask_scale=.004, coords="Object"):
    """Voronoi cells coloured like hoodies/heads with dark gaps. masked=True adds a Value node 'AMT' (0..1):
    the crowd spreads in as patches over a transparent surface (an overlay laid on streets/roofs/planets)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    p = nt.nodes.new("ShaderNodeBsdfPrincipled")
    p.inputs["Roughness"].default_value = .8
    tc = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs[coords], vor.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(vor.outputs["Color"], sep.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    els = ramp.color_ramp.elements
    n = len(CROWD_COLS)
    els[0].color = (*srgb(CROWD_COLS[0]), 1)
    els[1].position = 1 / n; els[1].color = (*srgb(CROWD_COLS[1]), 1)
    for i, c in enumerate(CROWD_COLS[2:], 2):
        e = els.new(i / n); e.color = (*srgb(c), 1)
    nt.links.new(sep.outputs[0], ramp.inputs["Fac"])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = .05; mr.inputs["From Max"].default_value = .32
    mr.inputs["To Min"].default_value = .25
    nt.links.new(vor.outputs["Distance"], mr.inputs["Value"])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(ramp.outputs["Color"], mul.inputs[6]); nt.links.new(mr.outputs["Result"], mul.inputs[7])
    nt.links.new(mul.outputs[2], p.inputs["Base Color"])
    sh = _haze(nt, p.outputs[0])
    if masked:
        amt = nt.nodes.new("ShaderNodeValue"); amt.name = "AMT"; amt.outputs[0].default_value = 1.0
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 1.0
        nz.inputs["Detail"].default_value = 4
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (mask_scale,) * 3
        nt.links.new(tc.outputs[coords], mp.inputs[0]); nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        # visible where noise < amt (soft edge); amt 0 -> nothing, 1 -> everything
        thr = nt.nodes.new("ShaderNodeMath"); thr.operation = "MULTIPLY_ADD"
        nt.links.new(amt.outputs[0], thr.inputs[0]); thr.inputs[1].default_value = 1.1; thr.inputs[2].default_value = -.05
        sub = nt.nodes.new("ShaderNodeMath"); sub.operation = "SUBTRACT"
        nt.links.new(thr.outputs[0], sub.inputs[0]); nt.links.new(nz.outputs["Fac"], sub.inputs[1])
        k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.use_clamp = True
        nt.links.new(sub.outputs[0], k.inputs[0]); k.inputs[1].default_value = 25
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(k.outputs[0], mix.inputs[0]); nt.links.new(tr.outputs[0], mix.inputs[1]); nt.links.new(sh, mix.inputs[2])
        sh = mix.outputs[0]
    nt.links.new(sh, out.inputs[0])
    return m


def set_amt(m, v):
    m.node_tree.nodes["AMT"].outputs[0].default_value = max(0.0, min(1.0, v))


def bro_boxes(wave):
    b = [(0, 0, .45, .52, .28, .9, "p"), (0, 0, 1.22, .6, .34, .68, "s"), (0, 0, 1.88, .52, .48, .52, "k"),
         (0, .03, 2.17, .56, .54, .14, "h"), (0, .17, 2.0, .56, .24, .36, "h"),
         (.11, -.245, 1.92, .1, .02, .1, "e"), (-.11, -.245, 1.92, .1, .02, .1, "e")]
    if wave == 0:
        b.append((0, 0, 1.2, .96, .22, .62, "s"))
    elif wave == 1:
        b += [(.44, 0, 1.92, .18, .2, .7, "s"), (-.44, 0, 1.2, .18, .2, .62, "s")]
    else:
        b += [(.44, 0, 1.92, .18, .2, .7, "s"), (-.44, 0, 1.92, .18, .2, .7, "s")]
    return b


CUBE = np.array([(dx, dy, dz) for dz in (-.5, .5) for dy in (-.5, .5) for dx in (-.5, .5)], dtype=np.float32)
QUADS = np.array([(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)], dtype=np.int32)
_MATS = None


def _mats():
    global _MATS
    if _MATS is None:
        _MATS = ([mat(f"bs{c}", srgb(c)) for c in HOOD] + [mat(f"bk{c}", srgb(c)) for c in SKINS] +
                 [mat(f"bp{c}", srgb(c)) for c in PANTS] + [mat("bh", srgb("#1a120c"), .6), mat("be", srgb("#0b0b0d"), .3)])
    return _MATS


def crowd_mesh(name, pts, yaw, wave, rng, grow=False, scale=1.0):
    """pts (N,3), yaw (N,) radians (0 = facing -Y), wave (N,) in {0,1,2}. grow=True adds shape key 'full'
    (basis = every bro shrunk into his feet) so the whole group can pop in with key value 0 -> 1."""
    if len(pts) == 0:
        return None
    mats = _mats()
    off = {"s": 0, "k": len(HOOD), "p": len(HOOD) + len(SKINS), "h": len(HOOD) + len(SKINS) + len(PANTS)}
    off["e"] = off["h"] + 1
    nsz = {"s": len(HOOD), "k": len(SKINS), "p": len(PANTS), "h": 1, "e": 1}
    pts = np.asarray(pts, np.float32); yaw = np.asarray(yaw, np.float32); wave = np.asarray(wave)
    V, B0, F, MI = [], [], [], []
    nv = 0
    N = len(pts)
    pick = {k: rng.integers(0, n, N) for k, n in nsz.items()}
    for w in (0, 1, 2):
        idx = np.nonzero(wave == w)[0]
        if not len(idx): continue
        boxes = bro_boxes(w)
        c = np.array([bx[:3] for bx in boxes], np.float32)
        sz = np.array([bx[3:6] for bx in boxes], np.float32)
        local = (c[:, None, :] + CUBE[None] * sz[:, None, :]).reshape(-1, 3) * scale
        cy, sy = np.cos(yaw[idx]), np.sin(yaw[idx])
        x = local[None, :, 0] * cy[:, None] - local[None, :, 1] * sy[:, None]
        y = local[None, :, 0] * sy[:, None] + local[None, :, 1] * cy[:, None]
        z = np.broadcast_to(local[None, :, 2], x.shape)
        v = np.stack([x, y, z], -1)
        V.append((v + pts[idx][:, None, :]).reshape(-1, 3))
        B0.append((v * .02 + pts[idx][:, None, :]).reshape(-1, 3))
        nb = len(boxes)
        q = (QUADS[None, :, :] + (np.arange(nb) * 8)[:, None, None]).reshape(-1, 4)
        f = q[None] + (nv + np.arange(len(idx)) * nb * 8)[:, None, None]
        F.append(f.reshape(-1, 4))
        kinds = [bx[6] for bx in boxes]
        mi = np.stack([off[k] + pick[k][idx] for k in kinds], 1).astype(np.int32)
        MI.append(np.repeat(mi, 6, axis=1).reshape(-1))
        nv += len(idx) * nb * 8
    V, B0, F, MI = np.concatenate(V), np.concatenate(B0), np.concatenate(F), np.concatenate(MI)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set("co", (B0 if grow else V).astype(np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set("vertex_index", F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, F.size, 4, dtype=np.int32))
    me.update(calc_edges=True)
    for m in mats: me.materials.append(m)
    me.polygons.foreach_set("material_index", MI)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if grow:
        ob.shape_key_add(name="Basis")
        k = ob.shape_key_add(name="full")
        k.slider_max = 1.2
        k.data.foreach_set("co", V.astype(np.float32).ravel())
        k.value = 0.0
    return ob


def grow(ob, v):
    if ob is not None:
        ob.data.shape_keys.key_blocks["full"].value = max(0.0, min(1.15, v))


def pop_curve(t, t0, d=.22):
    """0 before t0, springs to 1 with a small overshoot."""
    if t < t0: return 0.0
    u = (t - t0) / d
    if u >= 1: return 1.0 + .12 * math.exp(-(u - 1) * 3) * math.sin((u - 1) * 6)
    return math.sin(u * math.pi / 2) * 1.12


def spiral(n, center, r0=.95, start=0):
    """Phyllotaxis points (sunflower spiral): evenly packed bros around a center."""
    k = np.arange(start, start + n, dtype=np.float64) + .5
    r = r0 * np.sqrt(k)
    a = k * 2.39996323
    return np.stack([center[0] + r * np.cos(a), center[1] + r * np.sin(a)], 1)
