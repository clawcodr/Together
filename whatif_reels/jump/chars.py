"""Blocky low-poly characters with facial expressions, plus small creatures and props."""
import math
import bpy
from mathutils import Vector
from lib import mat, srgb, box_mesh, empty, ico, rod, glass_mat, emit_mat

def P(skin, shirt, pants, hair, shoes="#f4f4f4", accent="#f4f4f4"):
    return dict(skin=srgb(skin), shirt=srgb(shirt), pants=srgb(pants), hair=srgb(hair), shoes=srgb(shoes), accent=srgb(accent))

GUY = P("#e8b58c", "#f2b705", "#3d5a8a", "#2a1a10")
FRIEND = P("#6b4128", "#1f9d6b", "#3a3a3a", "#111111", "#d64545", "#ffffff")
NEIGH = P("#f1c6a8", "#d8577a", "#374151", "#7a3b1c", "#eeeeee", "#ffffff")
ANCHOR = P("#e9bf9c", "#1f2a44", "#1f2a44", "#9a7246", "#111111", "#d64545")
ASTRO = P("#d9a77f", "#ececec", "#e2e2e2", "#3b2a1a", "#cfcfcf", "#d64545")
PILOT = P("#c98e68", "#f5f5f5", "#1f2a44", "#5b5b5b", "#111111", "#1f2a44")
DIVER1 = P("#f1c6a8", "#e11d48", "#e11d48", "#3b2a1a", "#111111", "#111111")
DIVER2 = P("#8d5a3b", "#2563eb", "#2563eb", "#111111", "#111111", "#111111")
GLIDER = P("#e0ac85", "#7c3aed", "#374151", "#1a1a1a", "#111111", "#ffffff")
PEDS = [P(*x) for x in [("#f1c6a8", "#3b6fd1", "#2b2b2b", "#5a3a1a", "#eeeeee"), ("#8d5a3b", "#c2410c", "#d6d3cc", "#111111"),
                        ("#e0ac85", "#7c3aed", "#374151", "#1a1a1a"), ("#5c3a24", "#e5e7eb", "#1e3a8a", "#0a0a0a"),
                        ("#f3d2b8", "#16a34a", "#6b7280", "#a16207")]]


class Char:
    def __init__(self, tag, c, loc=(0, 0, 0), rotz=0.0, style="hoodie", long_hair=False):
        M = lambda k, col, **kw: mat(f"{tag}_{k}", col, **kw)
        dark = lambda col, f=.72: tuple(x * f for x in col)
        BV = .018
        self.tag = tag
        self.root = empty(f"{tag}_root", loc)
        self.root.rotation_euler = (0, 0, rotz)
        self.body = empty(f"{tag}_body", (0, 0, 0), self.root)
        shirt, shirt_d = M("shirt", c["shirt"]), M("shirt_d", dark(c["shirt"]))
        skin, skin_d = M("skin", c["skin"]), M("skin_d", dark(c["skin"], .85))
        hair = M("hair", c["hair"], rough=.6)
        box_mesh(f"{tag}_torso", [(0, 0, 1.22, .58, .34, .68)], shirt, self.body, bevel=BV)
        if style == "hoodie":
            box_mesh(f"{tag}_pouch", [(0, -.175, 1.04, .36, .03, .2), (0, 0, .9, .6, .36, .08)], shirt_d, self.body, bevel=.008)
            box_mesh(f"{tag}_hood", [(0, .06, 1.585, .54, .34, .1), (0, .19, 1.45, .44, .06, .26)], shirt_d, self.body, bevel=BV)
            box_mesh(f"{tag}_strings", [(.085, -.18, 1.38, .03, .015, .22), (-.085, -.18, 1.38, .03, .015, .22)],
                     M("acc", c["accent"]), self.body)
            box_mesh(f"{tag}_aglets", [(.085, -.18, 1.25, .04, .02, .05), (-.085, -.18, 1.25, .04, .02, .05)],
                     mat("aglet", srgb("#9aa0a6"), .3, metal=.6), self.body)
        elif style == "suit":
            box_mesh(f"{tag}_shirtv", [(0, -.172, 1.42, .2, .02, .3)], mat("whiteshirt", srgb("#f4f4f4")), self.body)
            box_mesh(f"{tag}_tie", [(0, -.18, 1.4, .07, .02, .28), (0, -.18, 1.24, .09, .02, .08)], M("acc", c["accent"], rough=.4), self.body)
            box_mesh(f"{tag}_lapel", [(.12, -.175, 1.4, .08, .03, .34), (-.12, -.175, 1.4, .08, .03, .34)], shirt_d, self.body)
        elif style == "pilot":
            box_mesh(f"{tag}_tie", [(0, -.18, 1.38, .07, .02, .3)], M("acc", c["accent"]), self.body)
            box_mesh(f"{tag}_epaul", [(.24, 0, 1.56, .12, .3, .03), (-.24, 0, 1.56, .12, .3, .03)], mat("gold", srgb("#c9a24a"), .3, metal=.8), self.body)
        elif style == "astro":
            box_mesh(f"{tag}_pack", [(0, .3, 1.2, .62, .28, .75)], mat("astropack", srgb("#d9d9d9"), .5), self.body, bevel=.03)
            box_mesh(f"{tag}_panel", [(0, -.18, 1.28, .3, .04, .2)], mat("astropanel", srgb("#4b5563"), .4), self.body)
            box_mesh(f"{tag}_flag", [(.3, -.05, 1.42, .02, .14, .1)], mat("astroflag", srgb("#2b59c3")), self.body)
        elif style == "diver":
            box_mesh(f"{tag}_rig", [(0, .25, 1.2, .5, .22, .6)], mat("rig", srgb("#111827"), .6), self.body, bevel=.02)
        self.neck = empty(f"{tag}_neck", (0, 0, 1.58), self.body)
        box_mesh(f"{tag}_neckb", [(0, 0, .02, .2, .2, .12)], skin_d, self.neck)
        box_mesh(f"{tag}_head", [(0, 0, .3, .52, .48, .52)], skin, self.neck, bevel=.025)
        box_mesh(f"{tag}_ears", [(.285, .02, .29, .06, .12, .15), (-.285, .02, .29, .06, .12, .15)], skin_d, self.neck, bevel=.01)
        hb = [(0, .03, .6, .56, .54, .14), (0, .17, .42, .56, .24, .38), (-.08, -.235, .52, .42, .08, .12),
              (.25, -.05, .43, .08, .3, .2), (-.25, -.05, .43, .08, .3, .2)]
        if long_hair:
            hb += [(0, .2, .12, .6, .2, .55), (.27, .08, .2, .08, .36, .45), (-.27, .08, .2, .08, .36, .45)]
        if style != "astro_helmet_only":
            box_mesh(f"{tag}_hair", hb, hair, self.neck, bevel=.015)
        white, pupil = mat("eye_white", (.92, .92, .9), .3), mat("pupil", (.008, .008, .01), .2)
        glint = mat("glint", (1, 1, 1), .2, emit=1.5)
        self.eyes, self.pupils, self.brows = [], [], []
        for side in (1, -1):
            e = empty(f"{tag}_eye{side}", (side * .11, -.243, .31), self.neck)
            box_mesh(f"{tag}_ew{side}", [(0, 0, 0, .12, .02, .12)], white, e)
            p = box_mesh(f"{tag}_pu{side}", [(0, 0, 0, .075, .02, .09)], pupil, e, loc=(.005 * side, -.009, -.01))
            box_mesh(f"{tag}_gl{side}", [(0, 0, 0, .025, .01, .03)], glint, p, loc=(.017, -.012, .025))
            br = box_mesh(f"{tag}_brow{side}", [(0, 0, 0, .15, .03, .045)], hair, self.neck, loc=(side * .11, -.25, .42))
            self.eyes.append(e); self.pupils.append(p); self.brows.append(br)
        box_mesh(f"{tag}_nose", [(0, -.275, .23, .09, .08, .13)], skin_d, self.neck, bevel=.01)
        self.mouth = box_mesh(f"{tag}_mouth", [(0, 0, 0, .16, .02, .045)], mat("mouth", srgb("#4a1414"), .5), self.neck,
                              loc=(0, -.243, .12))
        self.teeth = box_mesh(f"{tag}_teeth", [(0, 0, .018, .13, .012, .012)], mat("teeth", srgb("#f5f1e6"), .4), self.mouth,
                              loc=(0, -.006, 0))
        self.arms = []
        for side in (1, -1):
            sh = empty(f"{tag}_sh{side}", (side * .38, 0, 1.5), self.body)
            box_mesh(f"{tag}_arm{side}", [(0, 0, -.28, .18, .2, .6)], shirt, sh, bevel=BV)
            box_mesh(f"{tag}_cuff{side}", [(0, 0, -.6, .19, .21, .08)], shirt_d, sh, bevel=.01)
            box_mesh(f"{tag}_hand{side}", [(0, 0, -.71, .15, .17, .15)], skin if style != "astro" else mat("glove", srgb("#f4f4f4")), sh, bevel=.015)
            self.arms.append(sh)
        self.legs = []
        for side in (1, -1):
            hp = empty(f"{tag}_hip{side}", (side * .145, 0, .9), self.body)
            box_mesh(f"{tag}_leg{side}", [(0, 0, -.41, .25, .27, .82)], M("pants", c["pants"]), hp, bevel=BV)
            box_mesh(f"{tag}_shoe{side}", [(0, -.05, -.85, .27, .38, .13)], M("shoes", c["shoes"]), hp, bevel=.02)
            box_mesh(f"{tag}_sole{side}", [(0, -.05, -.915, .28, .39, .03)], mat("sole", srgb("#8a8f96")), hp)
            self.legs.append(hp)
        self.prop = None

    # accessories
    def helmet(self):
        g = ico(f"{self.tag}_helmet", .46, glass_mat("helmetglass", (.85, .9, 1), .12), 3)
        g.parent = self.neck; g.location = (0, 0, .32)
        box_mesh(f"{self.tag}_ring", [(0, 0, -.06, .62, .58, .12)], mat("astroring", srgb("#bfc5cc"), .3, metal=.6), self.neck)

    def cap(self, col="#1f2a44"):
        m = mat(f"cap{col}", srgb(col), .5)
        box_mesh(f"{self.tag}_cap", [(0, .02, .63, .58, .56, .14), (0, -.3, .57, .5, .2, .03)], m, self.neck, bevel=.01)
        box_mesh(f"{self.tag}_badge", [(0, -.29, .64, .12, .02, .06)], mat("gold", srgb("#c9a24a"), .3, metal=.8), self.neck)

    def headset(self):
        m = mat("headset", srgb("#1a1a1a"), .4)
        box_mesh(f"{self.tag}_hs", [(.3, .02, .3, .07, .16, .18), (-.3, .02, .3, .07, .16, .18), (0, .02, .64, .62, .06, .04),
                                    (.25, -.18, .16, .03, .3, .03)], m, self.neck)

    def goggles(self):
        box_mesh(f"{self.tag}_gog", [(0, -.255, .32, .46, .04, .14)], mat("goggle", srgb("#f59e0b"), .1, metal=.3), self.neck)
        box_mesh(f"{self.tag}_gstrap", [(0, 0, .32, .56, .5, .06)], mat("gstrap", srgb("#111111")), self.neck)

    def pose(self, arm_side=0.15, arm_fwd=0.0, legs=(0.0, 0.0), squash=1.0, lean=0.0, mouth=1.0, head_tilt=0.0,
             arm_fwd_l=None, arm_side_l=None, eyes=1.0, look=(0.0, 0.0), brow=0.0, brow_ang=0.0, head_turn=0.0,
             smile=0.0, twist=0.0):
        r, l = self.arms
        r.rotation_euler = (-arm_fwd, -arm_side, 0)
        l.rotation_euler = (-(arm_fwd if arm_fwd_l is None else arm_fwd_l), arm_side if arm_side_l is None else arm_side_l, 0)
        self.legs[0].rotation_euler = (legs[0], 0, 0)
        self.legs[1].rotation_euler = (legs[1], 0, 0)
        self.body.scale = (1 / math.sqrt(squash), 1 / math.sqrt(squash), squash)
        self.body.rotation_euler = (lean, 0, twist)
        mo = max(mouth, .4)
        self.mouth.scale = (1 + .3 * (mo - 1) + .5 * smile, 1, mo)
        self.teeth.scale = (1, 1, 1 / mo if mo > 1.2 else 0.001)
        self.neck.rotation_euler = (head_tilt, 0, head_turn)
        for i, (e, p, br) in enumerate(zip(self.eyes, self.pupils, self.brows)):
            side = 1 if i == 0 else -1
            e.scale = (1 + .12 * (eyes - 1), 1, max(eyes, .08))
            p.location = (.005 * side + .025 * look[0], -.009, -.01 + .025 * look[1])
            br.location = (side * .11, -.25, .42 + .05 * brow + .04 * (eyes - 1))
            br.rotation_euler = (0, side * brow_ang, 0)

    def head_pos(self):
        return Vector(self.root.location) + Vector((0, 0, 1.9 * self.body.scale.z))


def basketball(name, r=.2):
    m = bpy.data.materials.get("ball")
    if m is None:
        m = bpy.data.materials.new("ball")
        m.use_nodes = True
        nt = m.node_tree
        p = nt.nodes.get("Principled BSDF")
        p.inputs["Roughness"].default_value = .62
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Object"], sep.inputs[0])
        ax, ay = nt.nodes.new("ShaderNodeMath"), nt.nodes.new("ShaderNodeMath")
        ax.operation = ay.operation = "ABSOLUTE"
        nt.links.new(sep.outputs[0], ax.inputs[0]); nt.links.new(sep.outputs[1], ay.inputs[0])
        mn = nt.nodes.new("ShaderNodeMath"); mn.operation = "MINIMUM"
        nt.links.new(ax.outputs[0], mn.inputs[0]); nt.links.new(ay.outputs[0], mn.inputs[1])
        lt = nt.nodes.new("ShaderNodeMath"); lt.operation = "LESS_THAN"; lt.inputs[1].default_value = .012
        nt.links.new(mn.outputs[0], lt.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs[6].default_value = (*srgb("#e0651c"), 1); mix.inputs[7].default_value = (*srgb("#1a0f08"), 1)
        nt.links.new(lt.outputs[0], mix.inputs["Factor"])
        nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    ob = ico(name, r, m, 2)
    for poly in ob.data.polygons: poly.use_smooth = False
    return ob


def hold_ball(ch):
    b = basketball(f"{ch.tag}_ball")
    b.parent = ch.arms[0]
    b.location = (0, -.04, -.95)
    ch.ball = b
    return b


def pigeon(tag, loc=(0, 0, 0), rotz=0.0, s=1.0):
    root = empty(f"{tag}_root", loc); root.rotation_euler = (0, 0, rotz); root.scale = (s, s, s)
    grey, dgrey = mat("pg_grey", srgb("#8b93a1"), .8), mat("pg_dgrey", srgb("#5b6270"), .8)
    irid, pink = mat("pg_irid", srgb("#3f8f7a"), .35, metal=.4), mat("pg_pink", srgb("#d9707a"), .6)
    box_mesh(f"{tag}_body", [(0, 0, .2, .2, .36, .19), (0, -.05, .17, .17, .26, .2), (0, .17, .2, .14, .14, .12)], grey, root, bevel=.05)
    box_mesh(f"{tag}_chest", [(0, -.12, .24, .17, .1, .16)], mat("pg_chest", srgb("#9ea6b3"), .8), root, bevel=.04)
    box_mesh(f"{tag}_tail", [(0, .31, .22, .13, .2, .035)], dgrey, root, bevel=.01)
    box_mesh(f"{tag}_tailband", [(0, .4, .22, .135, .03, .04)], mat("pg_band", srgb("#2a2e36")), root)
    wings = []
    for sd in (1, -1):
        w = empty(f"{tag}_wpiv{sd}", (sd * .11, -.02, .26), root)
        box_mesh(f"{tag}_wing{sd}", [(sd * .015, .07, 0, .035, .3, .12)], dgrey, w, bevel=.01)
        box_mesh(f"{tag}_bar{sd}", [(sd * .035, .12, -.01, .01, .04, .1), (sd * .035, .18, -.01, .01, .04, .1)], mat("pg_band", srgb("#2a2e36")), w)
        wings.append(w)
    box_mesh(f"{tag}_neck", [(0, -.14, .32, .16, .12, .16)], irid, root, bevel=.02)
    head = empty(f"{tag}_head", (0, -.17, .4), root)
    box_mesh(f"{tag}_h", [(0, 0, .04, .13, .15, .13)], grey, head, bevel=.02)
    box_mesh(f"{tag}_beak", [(0, -.1, .03, .04, .07, .035)], mat("pg_beak", srgb("#3a3a3a"), .5), head)
    box_mesh(f"{tag}_cere", [(0, -.075, .055, .045, .03, .025)], mat("pg_cere", srgb("#efe9df")), head)
    box_mesh(f"{tag}_eyes", [(.066, -.02, .06, .01, .045, .045), (-.066, -.02, .06, .01, .045, .045)], mat("pg_eye", srgb("#f28c28"), .3), head)
    box_mesh(f"{tag}_pup", [(.072, -.02, .06, .01, .022, .022), (-.072, -.02, .06, .01, .022, .022)], mat("pupil", (.008, .008, .01), .2), head)
    box_mesh(f"{tag}_legs", [(.05, 0, .05, .025, .025, .1), (-.05, 0, .05, .025, .025, .1), (.05, -.03, .005, .04, .08, .01),
                             (-.05, -.03, .005, .04, .08, .01)], pink, root)
    return root, head, wings


def paraglider(tag, loc):
    root = empty(f"{tag}_root", loc)
    cols = ["#e11d48", "#f8fafc", "#f59e0b", "#f8fafc"]
    Rr = 5.0
    tips = []
    for k in range(11):
        a = -1.0 + 2.0 * k / 10
        ob = box_mesh(f"{tag}_c{k}", [(0, 0, 0, .95, 2.0, .22)], mat(f"pgl{cols[k % 4]}", srgb(cols[k % 4]), .6), root,
                      loc=(Rr * math.sin(a), 0, 4.2 + Rr * math.cos(a) - Rr), bevel=.04)
        ob.rotation_euler = (0, a, 0)
        tips.append((Rr * math.sin(a), 0, 4.2 + Rr * math.cos(a) - Rr - .1))
    lm = mat("gl_line", srgb("#e5e7eb"), .5)
    for k in (0, 2, 4, 6, 8, 10):
        rod(f"{tag}_l{k}", (tips[k][0], -.5, tips[k][2]), (0, 0, 1.4), .015, lm, root)
        rod(f"{tag}_m{k}", (tips[k][0], .5, tips[k][2]), (0, 0, 1.4), .015, lm, root)
    pilot = Char(f"{tag}p", GLIDER, (0, 0, -.2))
    pilot.root.parent = root
    pilot.goggles()
    box_mesh(f"{tag}_harness", [(0, .1, .75, .7, .7, .5)], mat("harness", srgb("#1f2937"), .6), root, bevel=.05)
    return root, pilot


def balloon(tag, loc, r=3.2):
    root = empty(f"{tag}_root", loc)
    m = bpy.data.materials.new("latex")
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*srgb("#f4efe6"), 1)
    p.inputs["Roughness"].default_value = .35
    p.inputs["Subsurface Weight"].default_value = .3 if "Subsurface Weight" in p.inputs else 0
    b = ico(f"{tag}_b", r, m, 3); b.parent = root; b.location = (0, 0, 0); b.scale = (1, 1, 1.12)
    for poly in b.data.polygons: poly.use_smooth = True
    lm = mat("gl_line", srgb("#e5e7eb"), .5)
    rod(f"{tag}_line", (0, 0, -r * 1.1), (0, 0, -r * 1.1 - 4), .02, lm, root)
    box_mesh(f"{tag}_box", [(0, 0, -r * 1.1 - 4.3, .5, .5, .5)], mat("payload", srgb("#e8e2d0"), .6), root, bevel=.02)
    box_mesh(f"{tag}_ant", [(0, 0, -r * 1.1 - 4.9, .03, .03, .7)], mat("pole", (0, 0, 0)), root)
    return root, b
