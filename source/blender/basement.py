"""The DIY basement, modelled piece by piece.
blender -b --disable-autoexec -P blender/basement.py -- OUT.png WIDTH SAMPLES [GROUP]
GROUP 0|1|2 renders only that third of the Christmas lights (for the site's glow masks)."""
import bpy, bmesh, math, random, sys
import numpy as np
from mathutils import Vector, Matrix, Euler, noise as mnoise

argv = sys.argv[sys.argv.index("--") + 1:]
OUT, WIDTH, SAMPLES = argv[0], int(argv[1]), int(argv[2])
GROUP = int(argv[3]) if len(argv) > 3 else None
ROOT = "/Users/zak/src/site-redesign/"
TEX = ROOT + "blender/assets/tex/"
random.seed(11)
rnd = random.uniform

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------------------------------------------------------------- camera: 40 mm, level, the composition given in 2048x1152 pixels
F, H, V0 = 2048 * 40 / 36, 1.25, 330.0
def at(u, v, d):
    """world point seen at pixel (u, v) at depth d"""
    return Vector(((u - 1024) * d / F, d, H - (v - V0) * d / F))
BACK, LEFT, RIGHT, CEIL = 5.0, -1.86, 2.35, 1.87

# ---------------------------------------------------------------- materials
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

MATS = {}
def M(name, color, rough=.5, metal=0.0, emit=0.0, grain=0.0, gscale=40, bump=0.0, bscale=300, coat=0.0, wear=None, wscale=9, rvar=.25, spec=.5):
    """one general surface: colour variation, roughness variation, fine bump, optional worn-through patches"""
    if name in MATS: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True; MATS[name] = m
    nt = m.node_tree; L = nt.links.new; b = nt.nodes["Principled BSDF"]
    col = lin(color) if isinstance(color, str) else color
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = .12
    b.inputs["Specular IOR Level"].default_value = spec
    tc = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    def nz(scale, detail=5):
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
        L(tc, n.inputs["Vector"]); return n.outputs["Fac"]
    def rng(src, a, c, d, e):
        r = nt.nodes.new("ShaderNodeMapRange"); L(src, r.inputs[0])
        for i, v in zip((1, 2, 3, 4), (a, c, d, e)): r.inputs[i].default_value = v
        return r.outputs[0]
    def mix(fac, a, c):
        x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"
        L(fac, x.inputs[0])
        for i, v in ((6, a), (7, c)):
            if isinstance(v, tuple): x.inputs[i].default_value = (*v, 1)
            else: L(v, x.inputs[i])
        return x.outputs[2]
    out = col
    if grain:
        out = mix(rng(nz(gscale), .35, .65, 0, 1), tuple(c * (1 - grain) for c in col), tuple(min(1, c * (1 + grain)) for c in col))
    if wear:
        wc, amount = wear
        out = mix(rng(nz(wscale, 9), .72 - amount * .25, .76 - amount * .25, 0, 1), out, lin(wc))
    if isinstance(out, tuple): b.inputs["Base Color"].default_value = (*out, 1)
    else: L(out, b.inputs["Base Color"])
    L(rng(nz(17, 6), .3, .7, max(.02, rough * (1 - rvar)), min(1, rough * (1 + rvar))), b.inputs["Roughness"])
    if bump:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = .002
        L(nz(bscale, 2), bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    return m

def textured(name, folder, scale, tint, rough=1.0, bump=1.0, stains=0.0, value=1.0):
    """a photographed surface, box-projected in world space"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; L = nt.links.new; b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3
    L(geo.outputs["Position"], mp.inputs["Vector"])
    def tex(kind, data=False):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(TEX + folder + "/" + kind + ".jpg", check_existing=True)
        t.projection, t.projection_blend = "BOX", .25
        if data: t.image.colorspace_settings.name = "Non-Color"
        L(mp.outputs["Vector"], t.inputs["Vector"]); return t.outputs["Color"]
    hsv = nt.nodes.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = .45; hsv.inputs["Value"].default_value = value
    L(tex("diff"), hsv.inputs["Color"])
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type, mul.blend_type = "RGBA", "MULTIPLY"; mul.inputs[0].default_value = 1
    L(hsv.outputs["Color"], mul.inputs[6]); mul.inputs[7].default_value = (*tint, 1)
    col = mul.outputs[2]
    if stains:
        sq = nt.nodes.new("ShaderNodeMapping"); sq.inputs["Scale"].default_value = (1.6, 1.6, .55)        # damp runs down, not across
        L(geo.outputs["Position"], sq.inputs["Vector"])
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1.4; n.inputs["Detail"].default_value = 9
        L(sq.outputs["Vector"], n.inputs["Vector"])
        r = nt.nodes.new("ShaderNodeMapRange"); L(n.outputs["Fac"], r.inputs[0])
        for i, v in zip((1, 2, 3, 4), (.42, .62, 1 - stains, 1.12)): r.inputs[i].default_value = v
        x = nt.nodes.new("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", "MULTIPLY"; x.inputs[0].default_value = 1
        L(col, x.inputs[6]); L(r.outputs[0], x.inputs[7]); col = x.outputs[2]
    L(col, b.inputs["Base Color"])
    ro = nt.nodes.new("ShaderNodeMath"); ro.operation = "MULTIPLY"; L(tex("rough", True), ro.inputs[0]); ro.inputs[1].default_value = rough
    L(ro.outputs[0], b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
    L(tex("nor", True), nm.inputs["Color"]); L(nm.outputs["Normal"], b.inputs["Normal"])
    return m

WALL = textured("wall", "painted_plaster_wall", .55, lin("#8b938f"), bump=1.6, stains=.55, value=1.25)
def age(m):
    """soft-edged repairs, flaked paint with a fine ragged rim, and salt creeping up from the slab: all in the surface"""
    nt = m.node_tree; L = nt.links.new; b = nt.nodes["Principled BSDF"]
    col = b.inputs["Base Color"].links[0].from_socket
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    def nz(scale, offset, detail=10, rough=.62):
        mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (offset,) * 3; L(geo.outputs["Position"], mp.inputs["Vector"])
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
        L(mp.outputs["Vector"], n.inputs["Vector"]); return n.outputs["Fac"]
    def step(src, a, c, hi=1.0):
        r = nt.nodes.new("ShaderNodeMapRange"); L(src, r.inputs[0])
        for i, v in zip((1, 2, 3, 4), (a, c, 0, hi)): r.inputs[i].default_value = v
        return r.outputs[0]
    def layer(col, fac, hx):
        x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; L(fac, x.inputs[0]); L(col, x.inputs[6]); x.inputs[7].default_value = (*lin(hx), 1); return x.outputs[2]
    col = layer(col, step(nz(1.1, 3.1, 4), .56, .66, .55), "#6d7570")          # old repairs
    col = layer(col, step(nz(2.6, 7.7), .625, .635, .8), "#3d3a35")            # flaked through to the coat below
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"], sep.inputs[0])
    low = nt.nodes.new("ShaderNodeMapRange"); L(sep.outputs["Z"], low.inputs[0])
    for i, v in zip((1, 2, 3, 4), (.12, .6, 1, 0)): low.inputs[i].default_value = v
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"; L(low.outputs[0], mul.inputs[0]); L(step(nz(9, 1.3), .46, .66, .85), mul.inputs[1])
    col = layer(col, mul.outputs[0], "#8c8b80")                                # efflorescence
    L(col, b.inputs["Base Color"])

age(WALL)
FLOOR = textured("floor", "concrete_floor_worn_001", .5, lin("#6e6a64"), rough=.9, stains=.5)
WOOD = textured("joist", "wood_planks_dirt", .8, lin("#5a4636"), bump=1.4, stains=.45)
SUB = textured("subfloor", "wood_planks_dirt", 1.3, lin("#3a2e24"), bump=1.0, stains=.5)

TOLEX = M("tolex", "#17171a", .55, bump=.55, bscale=420, grain=.25, wear=("#45413b", .06), wscale=14)
BLACK = M("black_paint", "#101012", .35, wear=("#4a4844", .1), wscale=30)
RUBBER = M("rubber", "#0c0c0d", .6, bump=.2)
CHROME = M("chrome", "#b9bdc2", .16, 1, grain=.15, wear=("#6a5c4a", .1), wscale=22)
STEEL = M("steel", "#8d9094", .34, 1, grain=.2)
ALU = M("alu", "#aab0b6", .28, 1, bump=.15, bscale=90)
BRONZE = M("bronze", "#9a7636", .3, 1, grain=.3, gscale=12, wear=("#4a3a1e", .3), wscale=7)
PLASTIC_W = M("cream", "#cfc4a4", .35, grain=.08)
PLASTIC_K = M("knob_black", "#111113", .28)
NYLON = M("nylon", "#141519", .8, bump=.8, bscale=650, grain=.2)
NYLON2 = M("nylon_grey", "#262a2e", .75, bump=.8, bscale=600, grain=.2)
CANVAS_TAPE = M("gaffer", "#4c5054", .55, bump=.9, bscale=500, grain=.15)
PAPER_T = M("tape_label", "#b8b0a0", .8)
RED_LED = M("led_red", "#ff1a08", .3, emit=9)

# ---------------------------------------------------------------- geometry
def link(o):
    sc.collection.objects.link(o); return o

def finish(o, smooth_angle=35):
    me = o.data
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(smooth_angle))
    return o

def obj(name, verts, faces, m):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    me.materials.append(m)
    return link(bpy.data.objects.new(name, me))

def bevelled(o, w, seg=3):
    if w:
        bv = o.modifiers.new("b", "BEVEL"); bv.width, bv.segments, bv.limit_method, bv.angle_limit = w, seg, "ANGLE", math.radians(40)
        bv.harden_normals = False
    return o

def frame(loc, rz=0, rx=0, ry=0):
    return Matrix.Translation(Vector(loc)) @ Euler((rx, ry, rz)).to_matrix().to_4x4()

def box(T, c, s, m, bev=.004):
    x, y, z = (a / 2 for a in s); c = Vector(c)
    vs = [T @ (c + Vector((i * x, j * y, k * z))) for i in (-1, 1) for j in (-1, 1) for k in (-1, 1)]
    fs = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return finish(bevelled(obj("box", vs, fs, m), min(bev, min(s) * .45)))

def lathe(T, profile, m, seg=48, caps=True):
    """profile: (radius, height) pairs spun about the local z axis"""
    vs, fs = [], []
    for r, z in profile:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            vs.append(T @ Vector((r * math.cos(a), r * math.sin(a), z)))
    for k in range(len(profile) - 1):
        for i in range(seg):
            a, b = k * seg + i, k * seg + (i + 1) % seg
            fs.append((a, b, b + seg, a + seg))
    if caps:
        if profile[0][0] > 1e-5: fs.append(tuple(range(seg))[::-1])
        if profile[-1][0] > 1e-5: fs.append(tuple(range((len(profile) - 1) * seg, len(profile) * seg)))
    return finish(obj("lathe", vs, fs, m))

def cyl(T, c, r, h, m, seg=32, bev=.0015, axis="z"):
    R = {"z": Matrix(), "y": Matrix.Rotation(math.pi / 2, 4, "X"), "x": Matrix.Rotation(math.pi / 2, 4, "Y")}[axis]
    b = min(bev, r * .4, h * .4)
    return lathe(T @ Matrix.Translation(Vector(c)) @ R, [(r - b, -h / 2), (r, -h / 2 + b), (r, h / 2 - b), (r - b, h / 2)], m, seg)

def smooth_path(pts, n=8):
    pts = [Vector(p) for p in pts]
    if len(pts) < 3: return pts
    e = [pts[0] * 2 - pts[1]] + pts + [pts[-1] * 2 - pts[-2]]
    out = []
    for i in range(1, len(e) - 2):
        a, b, c, d = e[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [pts[-1]]

def tube(pts, r, m, smooth=8, res=4):
    pts = smooth_path(pts, smooth) if smooth else [Vector(p) for p in pts]
    cu = bpy.data.curves.new("t", "CURVE"); cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r, res, True
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts): p.co = (*q, 1)
    cu.materials.append(m)
    return link(bpy.data.objects.new("t", cu))

def slab(T, pts, y0, y1, m, bev=.003):
    """a flat outline in the local x-z plane, extruded from y0 (front) to y1"""
    n = len(pts)
    vs = [T @ Vector((x, y, z)) for y in (y0, y1) for x, z in pts]
    fs = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)]
    return finish(bevelled(obj("slab", vs, fs, m), bev))

SCRIPT = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/SnellRoundhand.ttc")
BOLD = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf")
def text(T, c, s, size, m, font=BOLD, stand=True, offset=0.0, spin=0.0):
    cu = bpy.data.curves.new("x", "FONT"); cu.body, cu.size, cu.font, cu.offset = s, size, font, offset
    cu.align_x, cu.align_y, cu.extrude = "CENTER", "CENTER", .0006
    cu.materials.append(m)
    o = link(bpy.data.objects.new("x", cu))
    o.matrix_world = T @ Matrix.Translation(Vector(c)) @ (Matrix.Rotation(math.pi / 2, 4, "X") if stand else Matrix.Rotation(spin, 4, "Z"))
    return o

def knob(T, c, r, h, body=PLASTIC_K, cap=None, axis="y", mark=PLASTIC_W):
    """skirted knob: skirt, grip with flutes, cap, pointer. axis y = facing the camera, z = facing up"""
    R = Matrix.Rotation(math.pi / 2, 4, "X") if axis == "y" else Matrix()
    B = T @ Matrix.Translation(Vector(c)) @ R
    lathe(B, [(r * 1.28, 0), (r * 1.25, h * .16), (r, h * .22), (r * .92, h * .95), (r * .8, h)], body, 28)
    for i in range(14):
        a = i / 14 * 2 * math.pi
        cyl(B, (r * .97 * math.cos(a), r * .97 * math.sin(a), h * .58), r * .09, h * .68, body, 8, .0004)
    if cap: lathe(B, [(r * .62, h), (r * .58, h * 1.08), (0, h * 1.1)], cap, 24, False)
    a = rnd(.5, 2.6)
    box(B @ Matrix.Rotation(a, 4, "Z"), (r * .62, 0, h * 1.11), (r * .7, r * .12, r * .08), mark, .0002)

def jack_plug(p, d):
    """a quarter-inch plug entering at p, pointing along d"""
    d = Vector(d).normalized(); q = d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    T = Matrix.Translation(Vector(p)) @ q
    lathe(T, [(.004, 0), (.0042, .012), (.0085, .014), (.0085, .05), (.006, .056), (.004, .075)], CHROME, 16)
    lathe(T, [(.0088, .02), (.0095, .03), (.0088, .046)], RUBBER, 16)
    return Vector(p) + d * .075

# ================================================================ the room
def room():
    nx, nz = 150, 90
    def sheet(a, b, c, d, m, bulge, seed, nu=nx, nv=nz):
        vs = []
        for j in range(nv + 1):
            for i in range(nu + 1):
                u, v = i / nu, j / nv
                p = (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v
                n = (b - a).cross(d - a).normalized()
                vs.append(p + n * bulge * (mnoise.fractal(p * 1.7 + Vector((seed,) * 3), 1, 2, 5)))
        fs = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
        return finish(obj("sheet", vs, fs, m), 60)
    V = Vector
    wx0, wx1, wz0, wz1 = at(578, 232, BACK).x, at(882, 232, BACK).x, at(578, 232, BACK).z, at(578, 90, BACK).z
    for x0, x1, z0, z1 in ((LEFT, wx0, 0, CEIL + .3), (wx1, RIGHT, 0, CEIL + .3), (wx0, wx1, 0, wz0), (wx0, wx1, wz1, CEIL + .3)):
        sheet(V((x0, BACK, z0)), V((x1, BACK, z0)), V((x1, BACK, z1)), V((x0, BACK, z1)), WALL, .016, 3, max(8, int((x1 - x0) * 36)), max(6, int((z1 - z0) * 40)))
    sheet(V((LEFT, .5, 0)), V((LEFT, BACK, 0)), V((LEFT, BACK, CEIL + .3)), V((LEFT, .5, CEIL + .3)), WALL, .016, 8)
    sheet(V((RIGHT, BACK, 0)), V((RIGHT, .5, 0)), V((RIGHT, .5, CEIL + .3)), V((RIGHT, BACK, CEIL + .3)), WALL, .016, 9)
    box(Matrix(), (0, 2.6, -.06), (8, 6, .12), FLOOR, 0)
    # a skim-coat footing along the wall, where water comes in
    box(Matrix(), ((LEFT + RIGHT) / 2, BACK - .03, .05), (RIGHT - LEFT, .09, .1), M("footing", "#3c3a36", .9, bump=1, bscale=60, wear=("#8a877c", .2)), .025)
    # ceiling: boards, joists running back, bridging, a heating pipe and a run of cable
    box(Matrix(), (0, 2.8, CEIL + .24), (8, 5.6, .06), SUB, 0)
    for i in range(12):
        x = LEFT + .12 + i * .41 + rnd(-.015, .015)
        box(frame((x, 2.9, CEIL + .11), rz=rnd(-.004, .004)), (0, 0, 0), (.05, 4.4, .22), WOOD, .004)
        for y in (3.4, 4.3):
            tube([(x + .03, y, CEIL + .03), (x + .385, y, CEIL + .2)], .006, WOOD, 0)
            tube([(x + .03, y + .02, CEIL + .2), (x + .385, y + .02, CEIL + .03)], .006, WOOD, 0)
        for y in (3.0, 3.9, 4.75):
            for _ in range(2): cyl(Matrix(), (x, y + rnd(-.1, .1), CEIL + .002), .004, .012, STEEL, 8)
    cu_ = M("copper", "#7a4a2c", .45, 1, wear=("#2e4a3c", .25))
    tube([(LEFT, 4.82, CEIL - .035), (.3, 4.82, CEIL - .035), (1.4, 4.84, CEIL - .04), (RIGHT, 4.84, CEIL - .03)], .019, cu_, 3)
    for x in (-1.2, -.1, 1.0, 1.9): cyl(Matrix(), (x, 4.82, CEIL - .035), .025, .03, STEEL, 24, axis="x")
    # the window: a deep sill, peeling frame, three dirty panes, night and a streetlight beyond
    paint = M("sill_paint", "#8f918a", .6, wear=("#3f3a30", .45), wscale=26, bump=.6, bscale=120, grain=.2)
    y = BACK
    for c, s in (((wx0 - .025, y - .01, (wz0 + wz1) / 2), (.05, .08, wz1 - wz0 + .08)), ((wx1 + .025, y - .01, (wz0 + wz1) / 2), (.05, .08, wz1 - wz0 + .08)),
                 (((wx0 + wx1) / 2, y - .01, wz1 + .025), (wx1 - wx0 + .14, .08, .05)), (((wx0 + wx1) / 2, y - .035, wz0 - .03), (wx1 - wx0 + .2, .15, .06))):
        box(Matrix(), c, s, paint, .008)
    for i in range(1, 3):
        x = wx0 + (wx1 - wx0) * i / 3
        box(Matrix(), (x, y + .06, (wz0 + wz1) / 2), (.028, .03, wz1 - wz0), paint, .004)
    for z in (wz0 + .016, wz1 - .016):
        box(Matrix(), ((wx0 + wx1) / 2, y + .06, z), (wx1 - wx0, .03, .032), paint, .004)
    for x in (wx0, wx1):
        box(Matrix(), (x, y + .12, (wz0 + wz1) / 2), (.02, .24, wz1 - wz0), WALL, .002)
    box(Matrix(), ((wx0 + wx1) / 2, y + .12, wz1), (wx1 - wx0, .24, .02), WALL, .002)
    box(Matrix(), ((wx0 + wx1) / 2, y + .12, wz0), (wx1 - wx0, .24, .02), paint, .002)
    g = bpy.data.materials.new("pane"); g.use_nodes = True
    nt = g.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = 1; b.inputs["IOR"].default_value = 1.01; b.inputs["Base Color"].default_value = (.5, .55, .55, 1)
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 9; n.inputs["Detail"].default_value = 8
    mr = nt.nodes.new("ShaderNodeMapRange"); nt.links.new(n.outputs["Fac"], mr.inputs[0]); mr.inputs[1].default_value, mr.inputs[2].default_value = .45, .75
    mr.inputs[3].default_value, mr.inputs[4].default_value = .03, .45; nt.links.new(mr.outputs[0], b.inputs["Roughness"])
    box(Matrix(), ((wx0 + wx1) / 2, y + .075, (wz0 + wz1) / 2), (wx1 - wx0, .004, wz1 - wz0), g, 0)
    sky = M("night", (.004, .006, .012), 1, emit=1)
    box(Matrix(), ((wx0 + wx1) / 2, y + .9, (wz0 + wz1) / 2 + .1), (2.2, .02, 1.2), sky, 0)
    glow = M("far_lamp", (1.0, .45, .1), 1, emit=2.2)
    for k, (px, pz, r) in enumerate(((wx0 + .12, wz0 + .1, .012), (wx0 + .5, wz0 + .22, .006), (wx1 - .05, wz0 + .07, .005))):
        cyl(Matrix(), (px, y + .8, pz), r, .004, glow, 16, axis="y")
    for k in range(9):                                                        # window well weeds against the sky
        x0 = rnd(wx0, wx1)
        tube([(x0, y + .2, wz0), (x0 + rnd(-.03, .03), y + .22, wz0 + rnd(.04, .08)), (x0 + rnd(-.07, .07), y + .2, wz0 + rnd(.08, .17))], .0017, RUBBER, 5, 2)
    # services on the left corner: a junction box, conduit up into the joists, loose cords
    bx = at(205, 410, BACK - .05)
    box(Matrix(), bx, (.14, .08, .18), M("jbox", "#45474a", .5, .8, wear=("#5a3a22", .2)), .008)
    for dz in (-.06, .06):
        for dx in (-.045, .045): cyl(Matrix(), bx + Vector((dx, -.042, dz)), .006, .006, CHROME, 10, axis="y")
    for dx in (-.03, .035):
        tube([bx + Vector((dx, 0, .09)), (bx.x + dx, BACK - .03, CEIL + .1)], .011, STEEL, 0)
        for z in (1.35, 1.7): box(Matrix(), (bx.x + dx, BACK - .025, z), (.036, .03, .014), STEEL, .002)
    for k in range(3):
        x = bx.x + rnd(-.04, .1)
        tube([bx + Vector((0, -.02, -.09)), (x, BACK - .04, .55 + k * .1), (x + rnd(.05, .3), BACK - .1 - k * .05, .05), (x + rnd(.3, .9), BACK - .35, .008)], .006, RUBBER)

# ================================================================ Christmas lights
BULB_COLS = [(1.0, .03, .02), (.02, .9, .28), (.03, .2, 1.0), (1.0, .38, .02), (1.0, .05, .32), (1.0, .72, .38)]
bulb_count = [0]

def bulb(p, direction, col):
    k = bulb_count[0]; bulb_count[0] += 1
    d = Vector(direction).normalized()
    T = Matrix.Translation(Vector(p)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    wire = M("wire_green", "#0d2016", .55)
    lathe(T, [(.0045, 0), (.0062, .004), (.0062, .02), (.0052, .024)], wire, 10)
    lit = GROUP is None or k % 3 == GROUP
    name = f"bulb{BULB_COLS.index(col)}{'' if lit else 'off'}"
    lathe(T, [(.0048, .024), (.0085, .033), (.0092, .042), (.007, .053), (.0032, .062), (0, .067)],
          M(name, col, .25, emit=1.25 if lit else 0), 14, False)
    o_ = sc.collection.objects[-1]; o_.visible_shadow = o_.visible_diffuse = False
    if not lit: return
    L = bpy.data.lights.new("b", "POINT"); L.energy, L.color, L.shadow_soft_size = .3, col, .012
    o = link(bpy.data.objects.new("b", L)); o.location = Vector(p) + d * .046
    o.visible_camera = False

def strand(pts, spacing, sag=0.0, jitter=.012):
    """a string of lights: two twisted wires along the path, a socket and bulb every so often"""
    pts = [Vector(p) for p in pts]
    if sag:
        q = []
        for a, b in zip(pts, pts[1:]):
            q += [a, a.lerp(b, .5) + Vector((0, 0, -sag * rnd(.6, 1.4)))]
        pts = q + [pts[-1]]
    path = smooth_path(pts, 24)
    wire = M("wire_green", "#0d2016", .55)
    run, acc, a1, a2 = 0.0, rnd(0, spacing), [], []
    last = None
    for i, (a, b) in enumerate(zip(path, path[1:])):
        seg = (b - a).length
        side = (b - a).orthogonal().normalized(); up = (b - a).normalized().cross(side)
        ph = run * 90
        a1.append(a + (side * math.cos(ph) + up * math.sin(ph)) * .0032)
        a2.append(a - (side * math.cos(ph) + up * math.sin(ph)) * .0032)
        run += seg; acc += seg
        if acc >= spacing:
            acc = 0
            d = Vector((rnd(-.8, .8), rnd(-.7, .1), rnd(-1, .35)))
            last = BULB_COLS[(BULB_COLS.index(last) + random.choice((1, 2, 3))) % len(BULB_COLS)] if last else random.choice(BULB_COLS)
            stem = b + Vector((rnd(-1, 1), rnd(-1, 1), rnd(-1.6, .2))) * jitter
            tube([b, stem], .0022, wire, 0, 2)
            bulb(stem, d, last)
    for w in (a1, a2): tube(w, .0021, wire, 0, 2)

def lights():
    zc = CEIL - .035
    strand([(LEFT + .06, 3.6, zc), (LEFT + .07, 4.3, zc - .1), (LEFT + .09, 4.93, zc - .05)], .13, sag=.06)
    strand([(LEFT + .06, 4.94, zc), (-1.5, 4.93, zc - .02), (-1.12, 4.9, zc + .03), (-.35, 4.92, zc + .01)], .12, sag=.03)
    strand([(-.35, 4.92, zc + .01), (.25, 4.9, zc - .08), (.8, 4.93, zc - .11), (1.35, 4.9, zc + .0)], .105, sag=.12)
    strand([(-.3, 4.4, zc + .02), (.35, 4.3, zc + .03), (1.0, 4.45, zc), (1.55, 4.35, zc + .04), (RIGHT - .05, 4.5, zc)], .14, sag=.07)
    strand([(1.35, 4.9, zc), (1.9, 4.9, zc + .02), (RIGHT - .05, 4.94, zc - .06), (RIGHT - .06, 4.0, zc - .14)], .12, sag=.08)
    strand([(LEFT + .08, 4.9, zc - .02), (-1.25, 4.86, zc - .09), (-.7, 4.95, zc - .02)], .19, sag=.04, jitter=.02)
    strand([(.45, 4.95, zc - .02), (.95, 4.93, zc - .16), (1.2, 4.96, zc - .03), (1.75, 4.92, zc - .12), (2.2, 4.95, zc - .02)], .17, sag=.03, jitter=.022)
    strand([(LEFT + .07, 2.9, zc - .05), (LEFT + .06, 3.8, zc - .22), (LEFT + .08, 4.7, zc - .08)], .16, sag=.05)
    drop = [at(150, 75, 4.75), at(165, 125, 4.9), at(215, 160, 4.93), at(232, 205, 4.93), at(265, 232, 4.93)]
    strand(drop, .1)
    tube([drop[-1], at(300, 260, 4.96), at(330, 340, 4.97), at(315, 560, 4.97)], .0035, M("wire_green", "#0d2016", .55))

# ================================================================ amps
def grille_mat(name, a, b_, scale=260):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; L = nt.links.new; bs = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    def wave(axis, s):
        w = nt.nodes.new("ShaderNodeTexWave"); w.bands_direction = axis; w.inputs["Scale"].default_value = s
        w.inputs["Distortion"].default_value = .7; w.inputs["Detail Scale"].default_value = 3
        L(geo.outputs["Position"], w.inputs["Vector"]); return w.outputs["Fac"]
    mul = nt.nodes.new("ShaderNodeMath"); mul.operation = "MULTIPLY"
    L(wave("X", scale / 6), mul.inputs[0]); L(wave("Z", scale / 3.4), mul.inputs[1])
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position, e[0].color = .05, (*lin(a), 1); e[1].position, e[1].color = .6, (*lin(b_), 1)
    L(mul.outputs[0], r.inputs["Fac"]); L(r.outputs["Color"], bs.inputs["Base Color"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .8; bp.inputs["Distance"].default_value = .0015
    L(mul.outputs[0], bp.inputs["Height"]); L(bp.outputs["Normal"], bs.inputs["Normal"])
    bs.inputs["Roughness"].default_value = .6
    return m

def corners(T, w, d, h, r=.028):
    for i in (-1, 1):
        for j in (-1, 1):
            for k in (0, 1):
                c = Vector((i * (w / 2 - r * .5), j * (d / 2 - r * .5), k * h + (r * .5 if not k else -r * .5)))
                lathe(T @ Matrix.Translation(c), [(0, -r * .7), (r * .55, -r * .55), (r * .75, 0), (r * .55, r * .55), (0, r * .7)], CHROME, 12, False)

def strap_handle(T, x0, x1, y, z):
    leather = M("leather", "#19120e", .5, bump=.5, bscale=220, wear=("#4a3424", .25))
    tube([T @ Vector((x0, y, z)), T @ Vector((x0 + .03, y, z + .035)), T @ Vector(((x0 + x1) / 2, y, z + .042)), T @ Vector((x1 - .03, y, z + .035)), T @ Vector((x1, y, z))], .012, leather)
    for x in (x0, x1): box(T, (x, y, z + .006), (.05, .032, .012), CHROME, .003)

def milk_crate(T, w, d, h, col):
    m = M("crate_" + col, col, .45, wear=("#2a2a28", .2), bump=.15)
    for z in (.012, h * .34, h * .67, h - .016):
        for s in (-1, 1):
            box(T, (0, s * d / 2, z), (w, .016, .024 if z > h * .9 else .016), m)
            box(T, (s * w / 2, 0, z), (.016, d, .024 if z > h * .9 else .016), m)
    for i in range(8):
        x = -w / 2 + w * i / 7
        for s in (-1, 1): box(T, (x, s * d / 2, h / 2), (.011, .014, h), m, .002)
        y = -d / 2 + d * i / 7
        for s in (-1, 1): box(T, (s * w / 2, y, h / 2), (.014, .011, h), m, .002)
        box(T, (x, 0, .008), (.011, d, .012), m, .002)

def deluxe(loc, rz):
    """blackface 1x12 combo: tolex box, silver sparkle cloth, black control strip with its row of knobs"""
    T = frame(loc, rz); w, d, h = .62, .25, .45
    box(T, (0, .012, h / 2), (w, d - .024, h), TOLEX, .022)
    for x in (-w / 2 + .014, w / 2 - .014): box(T, (x, -d / 2 + .012, h / 2), (.028, .03, h), TOLEX, .008)
    for z in (.014, h - .014): box(T, (0, -d / 2 + .012, z), (w, .03, .028), TOLEX, .008)
    zp = h - .075
    box(T, (0, -d / 2 + .02, .175), (w - .05, .006, .29), grille_mat("silver_cloth", "#2a2c30", "#c4c8ce"), .001)
    for x0, z0, x1, z1 in ((-w / 2 + .03, .032, w / 2 - .03, .032), (-w / 2 + .03, .318, w / 2 - .03, .318), (-w / 2 + .03, .032, -w / 2 + .03, .318), (w / 2 - .03, .032, w / 2 - .03, .318)):
        tube([T @ Vector((x0, -d / 2 + .014, z0)), T @ Vector((x1, -d / 2 + .014, z1))], .0038, ALU, 0)
    panel = M("panel_black", "#0b0b0d", .22, grain=.1)
    box(T, (0, -d / 2 + .012, zp + .012), (w - .046, .012, .088), panel, .002)
    box(T, (0, -d / 2 + .006, zp - .034), (w - .046, .004, .004), ALU, .001)
    silver = M("panel_print", "#c9ccd0", .4, emit=.01)
    y = -d / 2 + .006
    for i, x in enumerate((-.228, -.19, -.152, -.114, -.064, -.026, .012, .05, .088)):
        knob(T, (x, y, zp + .006), .0118, .02, cap=ALU)
        text(T, (x, y - .0005, zp + .036), ["VOL", "TREB", "BASS", "VOL", "TREB", "BASS", "REV", "SPD", "INT"][i], .009, silver)
    for x in (-.272, -.254):
        cyl(T, (x, y - .004, zp + .003), .0075, .008, CHROME, 16, axis="y")
    text(T, (.19, y - .002, zp + .026), "Deluxe Reverb", .032, silver, SCRIPT)
    text(T, (.2, y - .002, zp - .002), "Fender  Electric Instruments", .0085, silver)
    lathe(T @ Matrix.Translation((.268, y, zp + .006)) @ Matrix.Rotation(math.pi / 2, 4, "X"), [(.012, 0), (.012, .006), (.008, .008), (.0075, .012), (.005, .016), (0, .018)], CHROME, 20)
    lathe(T @ Matrix.Translation((.268, y - .017, zp + .006)) @ Matrix.Rotation(math.pi / 2, 4, "X"), [(.0065, 0), (.0055, .004), (0, .006)], M("jewel", "#ff2408", .1, emit=7), 16, False)
    logo = M("logo", "#d2d5d8", .25, .4, emit=.06)
    text(T, (-.13, -d / 2 + .009, .235), "Fender", .098, M("logo_edge", "#050505", .3), SCRIPT, offset=.0042)
    text(T, (-.13, -d / 2 + .006, .235), "Fender", .098, logo, SCRIPT, offset=.0012)
    corners(T, w, d, h)
    strap_handle(T, -.13, .13, .01, h)
    for x in (-.22, .22): cyl(T, (x, -.03, -.008), .018, .016, RUBBER, 16)
    return T

def bass_rig(loc, rz):
    """8x10 with its valve head on top"""
    T = frame(loc, rz); w, d, h = .66, .4, 1.2
    box(T, (0, .02, h / 2), (w, d - .04, h), TOLEX, .03)
    for x in (-w / 2 + .02, w / 2 - .02): box(T, (x, -d / 2 + .02, h / 2), (.04, .045, h), TOLEX, .012)
    for z in (.02, h - .02): box(T, (0, -d / 2 + .02, z), (w, .045, .04), TOLEX, .012)
    cloth = grille_mat("black_cloth", "#060607", "#3a3c42", 200)
    box(T, (0, -d / 2 + .03, h / 2), (w - .07, .008, h - .07), cloth, .001)
    for sx in (-1, 1):
        for k in range(4):
            c = (sx * .14, -d / 2 + .034, .17 + k * .285)
            lathe(T @ Matrix.Translation(c) @ Matrix.Rotation(math.pi / 2, 4, "X"), [(.128, 0), (.125, .006), (.11, .0075)], cloth, 40, False)
    for z in (.035, h - .035): tube([T @ Vector((-w / 2 + .045, -d / 2 + .02, z)), T @ Vector((w / 2 - .045, -d / 2 + .02, z))], .0045, ALU, 0)
    box(T, (-.19, -d / 2 + .018, h - .14), (.13, .008, .13), ALU, .006)
    for k, r in enumerate((.052, .036, .02)):
        tube([T @ Vector((-.19 + r * math.cos(a / 24 * 6.283), -d / 2 + .0125, h - .14 + r * math.sin(a / 24 * 6.283))) for a in range(25)], .005, BLACK, 0)
    corners(T, w, d, h, .04)
    for x in (-.25, .25):
        for y in (-.12, .14):
            cyl(T, (x, y, -.035), .035, .03, RUBBER, 20, axis="x")
    hw, hd, hh = .6, .28, .27
    U = T @ Matrix.Translation((0, 0, h))
    for x in (-.24, .24): box(U, (x, 0, .008), (.04, .24, .016), RUBBER, .003)
    box(U, (0, .012, .016 + hh / 2), (hw, hd - .024, hh), TOLEX, .024)
    face = -hd / 2 + .006
    box(U, (0, face + .008, .178), (hw - .06, .012, .11), M("panel_steel", "#26282c", .3, .7, grain=.15), .002)
    box(U, (0, face + .006, .075), (hw - .06, .012, .08), cloth, .001)
    silver = M("panel_print", "#c9ccd0", .4, emit=.01)
    for i in range(9):
        x = -.2 + i * .048
        knob(U, (x, face, .162), .0125, .022, cap=ALU)
        text(U, (x, face - .001, .212), ["GAIN", "BASS", "MID", "FREQ", "TREB", "HI", "LO", "MST", "LIM"][i], .012, silver)
    text(U, (-.11, face - .001, .075), "Ampeg", .075, M("logo_w", "#d8dade", .3, .6), SCRIPT, offset=.0016)
    for x in (.235, .262): cyl(U, (x, face, .158), .006, .008, RED_LED if x > .25 else CHROME, 12, axis="y")
    corners(U @ Matrix.Translation((0, 0, .016)), hw, hd, hh, .032)
    strap_handle(U, -.11, .11, 0, .016 + hh)
    tube([U @ Vector((.2, .14, .1)), U @ Vector((.33, .16, -.02)), T @ Vector((.36, .18, .5)), T @ Vector((.28, .24, .03))], .006, RUBBER)

def pa_speaker():
    c = at(445, 215, 4.62); T = frame((c.x, c.y, 0), .24)
    body = M("pa_plastic", "#121214", .5, bump=.5, bscale=260)
    w, h, z = .4, .62, c.z
    # a tapered shell: wider at the face than the back
    vs = [T @ Vector((sx * (w / 2 if y < 0 else w / 3), y, z + sz * (h / 2 if y < 0 else h / 2 - .06))) for y in (-.12, .14) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    finish(bevelled(obj("pa", vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], body), .035, 4))
    holes = grille_mat("pa_grille", "#030303", "#2c2d30", 330)
    box(T, (0, -.128, z), (w - .05, .012, h - .06), holes, .006)
    box(T, (0, -.137, z - h / 2 + .09), (.05, .006, .038), ALU, .003)
    cyl(T, (.15, -.14, z + h / 2 - .05), .005, .006, M("led_g", "#20ff60", .3, emit=3), 10, axis="y")
    for sx in (-1, 1):
        box(T, (sx * (w / 2 - .02), .0, z), (.02, .1, .16), RUBBER, .01)
    post = z - h / 2
    cyl(T, (0, .02, post - .05), .028, .12, BLACK)
    cyl(T, (0, .02, post / 2), .017, post - .05, STEEL)
    for k in range(3):
        a = k * 2.094 + .5
        foot = Vector((.42 * math.cos(a), .02 + .42 * math.sin(a), .015))
        tube([T @ Vector((0, .02, .62)), T @ foot], .012, BLACK, 0)
        tube([T @ Vector((0, .02, .3)), T @ (foot * .5 + Vector((0, .01, .31)))], .007, BLACK, 0)
        cyl(T, foot, .022, .025, RUBBER, 14)
    for zz in (.62, .3, post - .1):
        cyl(T, (0, .02, zz), .032, .04, BLACK); knob(T, (.04, -.012, zz), .014, .018)
    tube([T @ Vector((.05, .15, z - .2)), T @ Vector((.12, .17, .9)), T @ Vector((.03, .06, .45)), T @ Vector((.1, .1, .02)), T @ Vector((.6, -.1, .008))], .006, RUBBER)

# ================================================================ drums
def legs(p, top, spread=.24, turn=0.0, r=.009):
    """tripod stand with braces, clamps and a two-stage tube"""
    base = Vector((p[0], p[1], 0))
    for k in range(3):
        a = turn + k * 2.094
        foot = base + Vector((spread * math.cos(a), spread * math.sin(a), .014))
        knee = base + Vector((0, 0, min(top * .42, .34)))
        tube([knee, foot], r, CHROME, 0)
        tube([base + Vector((0, 0, min(top * .2, .15))), knee.lerp(foot, .55)], r * .55, CHROME, 0)
        lathe(Matrix.Translation(foot), [(.014, -.012), (.016, .004), (.01, .016)], RUBBER, 12)
    mid = top * .62
    cyl(Matrix(), (p[0], p[1], mid / 2 + .05), r * 1.35, mid - .1, CHROME, 16)
    cyl(Matrix(), (p[0], p[1], (mid + top) / 2), r, top - mid, CHROME, 16)
    for z in (min(top * .42, .34), min(top * .2, .15), mid):
        cyl(Matrix(), (p[0], p[1], z), r * 2.1, .034, CHROME, 16)
        box(Matrix(), (p[0] + r * 2.6, p[1], z), (.022, .008, .012), STEEL, .002)

def drum(T, r, depth, shell, head, lugs=8, front_head=None):
    """axis along local z; T places the middle"""
    lathe(T, [(r - .006, -depth / 2), (r, -depth / 2), (r, depth / 2), (r - .006, depth / 2)], shell, 72, False)
    for s, hm in ((-1, head), (1, front_head or head)):
        z = s * depth / 2
        lathe(T @ Matrix.Translation((0, 0, z)), [(0, s * .004), (r * .6, s * .0045), (r - .004, s * .001)][::s], hm, 72, False)
        lathe(T, [(r + .001, z - .011), (r + .011, z - .009), (r + .011, z + .009), (r + .002, z + .011), (r - .004, z + .009), (r + .001, z - .011)], CHROME, 72, False)
        for i in range(lugs):
            a = 2 * math.pi * (i + .5) / lugs
            R = T @ Matrix.Rotation(a, 4, "Z")
            cyl(R, (r + .012, 0, z - s * .045), .0042, .09, CHROME, 10)
            box(R, (r + .011, 0, z - s * .002), (.022, .022, .014), CHROME, .004)
            box(R, (r + .009, 0, z - s * min(.105, depth * .34)), (.02, .022, .06 if depth > .2 else .035), CHROME, .007)

def cymbal(p, r, tilt, yaw=0.0):
    T = Matrix.Translation(Vector(p)) @ Euler((tilt, 0, yaw)).to_matrix().to_4x4()
    lathe_m = bpy.data.materials.get("cym")
    if not lathe_m:
        lathe_m = M("cym", "#b08c46", .24, 1, grain=.25, gscale=9, wear=("#453619", .35), wscale=6)
        lathe_m.name = "cym"
    prof = [(.0, .03), (r * .07, .029), (r * .16, .019), (r * .22, .011)]
    n = 46
    for i in range(n):                                              # the lathed rings that catch light
        f = .22 + .78 * i / (n - 1)
        prof.append((r * f, .011 * (1 - (f - .22) / .78) ** 1.3 + (.00045 if i % 2 else 0)))
    lathe(T, prof, lathe_m, 96, False)
    lathe(T @ Matrix.Translation((0, 0, -.0016)), prof, lathe_m, 96, False)
    lathe(T, [(r, -.0016), (r, .0)], lathe_m, 96, False)
    cyl(T, (0, 0, .034), .011, .012, BLACK); cyl(T, (0, 0, .047), .004, .022, CHROME)
    box(T, (0, 0, .045), (.028, .008, .006), CHROME, .002)

def drum_kit():
    wrap = M("wrap", "#1c1f26", .14, grain=.55, gscale=55, coat=1, wear=("#3a3f4a", .22), wscale=38)
    head = M("coated", "#8b8a84", .55, grain=.14, gscale=6, bump=.3, bscale=700, wear=("#5c594f", .3), wscale=8)
    reso = M("bass_front", "#706e68", .5, grain=.12, gscale=4, wear=("#66625a", .25), wscale=5, bump=.25)
    # kick: axis toward the camera, turned a little to the left
    c = at(1085, 800, 4.3); c.z = .292
    T = Matrix.Translation(c) @ Euler((math.pi / 2, 0, -.34)).to_matrix().to_4x4()
    drum(T, .28, .4, wrap, reso, 10)
    front = lambda x, y, lift=0.0: T @ Vector((x, y, .2 + .0055 + lift))     # local z is the head's face
    port = [front(.1 + .062 * math.cos(a / 40 * 6.283), .1 + .062 * math.sin(a / 40 * 6.283)) for a in range(40)]
    obj("port", [front(.1, .1)] + port, [(0, 1 + i, 1 + (i + 1) % 40) for i in range(40)], M("hole", "#030303", 1, spec=0))
    tube(port + port[:1], .0045, CHROME, 0)
    for k in range(70):                                                      # scuffs and old tape on the head
        a, r_ = rnd(0, 6.283), rnd(.19, .262)
        q_ = front(r_ * math.cos(a), r_ * math.sin(a), -.0006)
        tube([q_, q_ + T.to_3x3() @ Vector((rnd(-.016, .016), rnd(-.016, .016), 0))], rnd(.0004, .0011), M("scuff", "#3f3d38", .8), 0, 1)
    box(T @ Matrix.Translation((-.1, -.17, .207)) @ Matrix.Rotation(.3, 4, "Z"), (0, 0, 0), (.12, .045, .0008), CANVAS_TAPE, .0002)
    for sx in (-1, 1):
        a = T @ Vector((sx * .27, -.06, .08)); b = T @ Vector((sx * .43, -.29, .2)); b.z = .012
        tube([a, b], .009, CHROME, 0); lathe(Matrix.Translation(b), [(.012, -.01), (.016, .01), (.008, .022)], RUBBER, 12)
    # rack tom on the kick
    c = at(1160, 552, 4.36)
    T = Matrix.Translation(c) @ Euler((.42, .06, -.25)).to_matrix().to_4x4()
    drum(T, .162, .235, wrap, head, 6)
    top_ = Vector((at(1110, 0, 4.36).x, 4.36, .56))
    tube([top_, top_ + Vector((.0, 0, .12)), T @ Vector((-.02, 0, -.125))], .013, CHROME, 3)
    cyl(Matrix(), top_, .03, .045, CHROME, 20)
    # floor tom
    c = at(880, 660, 4.55)
    drum(Matrix.Translation(c), .2, .36, wrap, head, 8)
    for k in range(3):
        a = k * 2.094 + .6; d = Vector((math.cos(a), math.sin(a), 0))
        tube([c + d * .215 + Vector((0, 0, .07)), c + d * .24 + Vector((0, 0, -.1)), Vector((c.x + d.x * .28, c.y + d.y * .28, .012))], .007, CHROME, 0)
    # snare on its basket
    c = at(1345, 612, 4.3)
    drum(Matrix.Translation(c) @ Euler((.12, -.05, 0)).to_matrix().to_4x4(), .178, .14, M("snare_shell", "#9da2a8", .18, 1, grain=.2), head, 8)
    legs((c.x, c.y), c.z - .1, .2, .3)
    for k in range(3):
        a = k * 2.094 + 1.2
        tube([(c.x, c.y, c.z - .14), (c.x + .15 * math.cos(a), c.y + .15 * math.sin(a), c.z - .085), (c.x + .185 * math.cos(a), c.y + .185 * math.sin(a), c.z - .07)], .007, CHROME, 0)
    # cymbals: crash, ride, hats
    for (u, v, d, r, tilt, yaw) in ((835, 345, 4.52, .245, .24, .3), (1325, 362, 4.45, .255, .2, -.3)):
        p = at(u, v, d); cymbal(p, r, tilt, yaw)
        off = Vector((.1 if u > 1000 else -.06, .14, 0))
        base = Vector((p.x, p.y, 0)) + off
        legs((base.x, base.y), p.z - .2, .27, rnd(0, 2))
        tube([(base.x, base.y, p.z - .22), (base.x, base.y, p.z - .12), (p.x, p.y, p.z - .012)], .008, CHROME, 0)
        cyl(Matrix(), (base.x, base.y, p.z - .12), .019, .034, CHROME)
    p = at(1457, 462, 4.2)
    cymbal(p, .178, .03); cymbal(p + Vector((0, 0, -.028)), .178, math.pi - .0, 0)
    legs((p.x, p.y), p.z - .07, .24, 1.0)
    cyl(Matrix(), (p.x, p.y, p.z + .07), .004, .24, CHROME, 10)
    box(Matrix(), (p.x + .02, p.y - .17, .02), (.09, .26, .012), ALU, .004)
    box(Matrix(), (p.x + .02, p.y - .17, .034), (.075, .22, .006), RUBBER, .002)
    # kick pedal, and two sticks left on the floor tom
    st = M("hickory", "#8a6a42", .45, grain=.3, gscale=60)
    q = at(885, 588, 4.45)
    tube([q + Vector((-.17, -.04, .0)), q + Vector((.19, .06, .006))], .007, st, 0)
    tube([q + Vector((-.14, .07, .008)), q + Vector((.2, -.07, .012))], .007, st, 0)

# ================================================================ microphone on a boom
def mic():
    head = at(1402, 160, 3.7); grip = at(1558, 222, 3.82)
    d = (grip - head).normalized()
    T = Matrix.Translation(head) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    mesh = M("mic_mesh", "#8a8f95", .34, 1, bump=1.5, bscale=900)
    lathe(T, [(0, -.027), (.012, -.024), (.022, -.015), (.027, 0), (.024, .014), (.019, .022)], mesh, 40, False)
    for k in range(-2, 3):
        r = math.sqrt(max(0, .027 ** 2 - (k * .009) ** 2))
        lathe(T @ Matrix.Translation((0, 0, k * .009)), [(r, -.0006), (r + .0007, 0), (r, .0006)], CHROME, 40, False)
    lathe(T, [(.0215, .019), (.0225, .03), (.019, .034), (.0175, .06), (.0125, .15), (.012, .19), (.009, .196)], M("mic_body", "#2a2c30", .3, .8), 32)
    lathe(T, [(.0186, .086), (.0196, .09), (.0196, .122), (.0176, .128)], BLACK, 24)
    pivot = at(1585, 455, 3.8)
    clip = T @ Vector((0, .0, .11))
    elbow = at(1475, 215, 3.8)
    tube([clip, elbow, pivot, at(1682, 540, 3.77)], .0068, BLACK, 0)
    cyl(Matrix(), at(1676, 532, 3.772), .021, .07, BLACK, 20, axis="y")
    for p in (elbow, pivot):
        cyl(Matrix(), p, .019, .04, CHROME, 20, axis="y"); knob(Matrix(), p + Vector((0, -.022, 0)), .014, .018)
    base = at(1545, 1035, 3.86); base.z = 0
    tube([(pivot.x, pivot.y, pivot.z - .02), (base.x, base.y, .5)], .0085, STEEL, 0)
    tube([(base.x, base.y, .52), (base.x, base.y, .1)], .012, BLACK, 0)
    cyl(Matrix(), (base.x, base.y, .53), .021, .06, CHROME)
    box(Matrix(), (pivot.x + .004, pivot.y - .014, pivot.z - .17), (.03, .012, .09), PAPER_T, .002)   # tape on the stand
    for k, a in enumerate((2.75, -.55, 1.3)):
        foot = base + Vector((.33 * math.cos(a), .33 * math.sin(a), .012))
        tube([(base.x, base.y, .17), foot], .0095, BLACK, 0)
        cyl(Matrix(), foot, .017, .022, RUBBER, 14)
    cyl(Matrix(), (base.x, base.y, .17), .03, .06, BLACK)
    end = T @ Vector((0, 0, .196))
    path = [end, end + d * .06, at(1590, 330, 3.77), at(1600, 500, 3.73), at(1590, 700, 3.74), at(1600, 900, 3.76)]
    path += [(base.x + .12, base.y - .06, .02), (base.x + .3, base.y - .25, .008), (base.x + .7, base.y - .1, .008), (base.x + .6, base.y + .5, .008)]
    tube(path, .0042, RUBBER, 12)

# ================================================================ pedals
def footswitch(T, x, y, z):
    cyl(T, (x, y, z + .003), .0145, .006, CHROME, 20)
    lathe(T @ Matrix.Translation((x, y, z + .006)), [(.0085, 0), (.008, .012), (.0095, .014), (.009, .019), (0, .0205)], CHROME, 20)

def pedal_jacks(T, w, y, z, cable_to=None):
    out = []
    for s in (-1, 1):
        cyl(T, (s * w / 2, y, z), .0095, .008, CHROME, 16, axis="x")
        a = T @ Vector((s * (w / 2 + .002), y, z))
        out.append(jack_plug(a, T.to_3x3() @ Vector((s, 0, 0))))
    return out

def big_muff():
    c = at(1018, 1090, 3.72); T = frame((c.x, c.y, 0), -.07)
    steel = M("muff_steel", "#8e8c84", .36, .85, grain=.12, wear=("#4d4639", .16), wscale=28, bump=.1)
    w, d, h = .17, .2, .055
    box(T, (0, 0, h / 2 + .004), (w, d, h), steel, .008)
    z = h + .0045
    red = M("muff_red", "#8c1410", .4); ink = M("ink", "#0d0c0c", .45)
    for k, x in enumerate((-.05, 0, .05)):
        knob(T, (x, .052, z - .0005), .0165, .022, axis="z")
        text(T, (x, .083, z), ("VOLUME", "TONE", "SUSTAIN")[k], .0125, ink, stand=False)
    box(T, (0, -.004, z), (w - .022, .05, .001), M("muff_cream", "#b9b2a0", .4), .0004)
    text(T, (0, -.004, z + .0012), "BIG MUFF", .04, red, stand=False, offset=.0005)
    text(T, (.0, -.04, z), "electro-harmonix", .0145, ink, stand=False)
    footswitch(T, 0, -.068, z)
    cyl(T, (.055, -.066, z + .002), .0045, .004, RED_LED, 12)
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(T, (sx * (w / 2 - .011), sy * (d / 2 - .011), z), .0042, .002, CHROME, 10)
    return pedal_jacks(T, w, .03, .032)

def small_pedal(u, name, rz, body, label, treadle):
    c = at(u, 1092, 3.74); T = frame((c.x, c.y, 0), rz)
    w, d = .098, .15
    box(T, (0, .0, .022), (w, d, .042), body, .008)
    box(T, (0, .03, .048), (w - .004, .085, .016), body, .006)            # the raised knob deck
    z = .0562
    ink = M("ink", "#0d0c0c", .45); white = M("pedal_white", "#cfcfc4", .4, emit=.008)
    lab = ink if treadle else white
    for k, x in enumerate((-.028, 0, .028)):
        knob(T, (x, .05, z - .001), .0095 if k == 1 else .0115, .016, axis="z")
    text(T, (0, .017, z), label, .0215, lab, stand=False, offset=.0003)
    if treadle:                                                           # black rubber treadle
        box(T, (0, -.043, .049), (w - .012, .058, .012), RUBBER, .004)
        for i in range(6): box(T, (0, -.066 + i * .009, .056), (w - .022, .003, .002), BLACK, .0006)
        text(T, (0, -.043, .0575), "BOSS", .022, white, stand=False)
    else:                                                                 # square chrome switch
        box(T, (0, -.043, .047), (.052, .05, .01), CHROME, .004)
        text(T, (0, -.007, .0445), "TUBE SCREAMER", .0105, lab, stand=False)
    cyl(T, (0, .072, z + .002), .0038, .004, RED_LED if not treadle else M("led_dim", "#601008", .3), 10)
    return pedal_jacks(T, w, .03, .028)

def pedals():
    m = big_muff()
    ts = small_pedal(1165, "ts", .03, M("ts_green", "#1f7a52", .34, .6, grain=.1, wear=("#8e9490", .1), wscale=40), "TS9", False)
    ds = small_pedal(1300, "ds", .09, M("ds_orange", "#c56a12", .36, .3, grain=.1, wear=("#8b8b86", .12), wscale=42), "DS-1", True)
    def patch(a, b, sag):
        mid = a.lerp(b, .5) + Vector((rnd(-.02, .02), sag, -a.z * .6))
        tube([a, a + (a - b).normalized() * -.012 + Vector((0, sag * .4, -.008)), mid, b + Vector((0, sag * .4, -.008)), b], .0038, RUBBER, 10)
    patch(m[1], ts[0], -.09)
    patch(ts[1], ds[0], .1)
    # from the guitar, and back to the amp
    tube([m[0], m[0] + Vector((-.06, -.02, -.02)), at(900, 1135, 3.6) * 1.0, Vector((-.36, 3.72, .008)), Vector((-.3, 3.55, .008)), Vector((-.5, 3.45, .008)), Vector((-.66, 3.52, .05))], .0046, RUBBER, 12)
    tube([ds[1], ds[1] + Vector((.07, .02, -.02)), Vector((.62, 4.0, .008)), Vector((.2, 4.2, .008)), Vector((-.55, 4.15, .008)), Vector((-1.0, 4.12, .2)), Vector((-.95, 4.0, .72))], .0046, RUBBER, 12)

# ================================================================ your guitar
def trace_guitar():
    """the outline only, read from the photograph you supplied: no pixels of it appear in the render"""
    im = bpy.data.images.load(ROOT + "ai/my_guitar.png")
    w, h = im.size
    a = np.array(im.pixels[:], np.float32).reshape(h, w, 4)[::-1, :, :3]
    bg = a[2:12, 2:12].reshape(-1, 3).mean(0)
    mask = np.abs(a - bg).sum(2) > .09
    def rows(y0, y1, step):
        L, R = [], []
        for y in range(y0, y1, step):
            xs = np.flatnonzero(mask[y])
            if len(xs) > 4: L.append((float(xs[0]), float(y))); R.append((float(xs[-1]), float(y)))
        def calm(s):
            x = np.array([p[0] for p in s])
            x = np.array([np.median(x[max(0, i - 2):i + 3]) for i in range(len(x))])
            return [(float(v), p[1]) for v, p in zip(x, s)]
        return calm(L) + calm(R)[::-1]
    return rows(429, h - 8, 5), rows(8, 150, 4)

def guitar():
    body_px, head_px = trace_guitar()
    S = .00141
    def q(px, py): return ((px - 137) * S, (778 - py) * S)
    base = at(742, 1028, 3.52)
    T = frame((base.x, base.y, max(.15, base.z)), rz=.16, rx=-.13)
    amber = M("amber", "#663d14", .26, grain=.32, gscale=28, coat=.6, wear=("#59310f", .28), wscale=13)
    # the dark worn patch low on the bass side, and grime along that edge
    nt = amber.node_tree; L = nt.links.new; bs = nt.nodes["Principled BSDF"]
    src = bs.inputs["Base Color"].links[0].from_socket
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    spot = T @ Vector((q(34, 690)[0], -.02, q(34, 690)[1]))
    dist = nt.nodes.new("ShaderNodeVectorMath"); dist.operation = "DISTANCE"; L(geo.outputs["Position"], dist.inputs[0]); dist.inputs[1].default_value = spot
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 45; nz.inputs["Detail"].default_value = 8; L(geo.outputs["Position"], nz.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"; L(nz.outputs["Fac"], add.inputs[0]); add.inputs[1].default_value = .14; L(dist.outputs["Value"], add.inputs[2])
    mr = nt.nodes.new("ShaderNodeMapRange"); L(add.outputs[0], mr.inputs[0]); mr.inputs[1].default_value, mr.inputs[2].default_value = .115, .165; mr.inputs[3].default_value, mr.inputs[4].default_value = 1, 0
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(mr.outputs[0], mx.inputs[0]); L(src, mx.inputs[6]); mx.inputs[7].default_value = (*lin("#2b1a0e"), 1)
    L(mx.outputs[2], bs.inputs["Base Color"])
    maple = M("maple", "#916729", .28, grain=.22, gscale=35, coat=.5, wear=("#6d4a20", .22), wscale=24)
    guard = M("guard", "#a79a7a", .34, grain=.07, wear=("#9a8c6a", .1), wscale=30)
    white = M("pickup_white", "#999d99", .38, grain=.05)
    ink = M("ink", "#0d0c0c", .45)
    P = lambda px, py, y=0.0: T @ Vector((q(px, py)[0], y, q(px, py)[1]))
    slab(T, [q(*p) for p in body_px], -.021, .023, amber, .011)
    slab(T, [q(*p) for p in [(45, 466), (60, 458), (98, 470), (112, 484), (150, 508), (180, 504), (214, 504), (231, 516), (232, 540), (222, 572), (214, 605), (215, 640), (228, 668), (250, 696), (253, 710), (238, 714), (212, 700), (190, 678), (176, 654), (140, 648), (116, 646), (108, 622), (106, 590), (94, 560), (70, 532), (52, 505), (45, 484)]], -.0245, -.0208, guard, .0012)
    def rect(px0, py0, px1, py1, y0, y1, m, bev):
        slab(T, [q(px0, py1), q(px1, py1), q(px1, py0), q(px0, py0)], y0, y1, m, bev)
    def disc(px, py, r, y, h, m, bev=.001, seg=24):
        cyl(T, (q(px, py)[0], y, q(px, py)[1]), r * S, h, m, seg, bev, axis="y")
    for px, py in ((53, 470), (107, 484), (222, 512), (226, 560), (212, 626), (246, 702), (186, 668), (112, 638), (100, 563), (55, 508)):
        disc(px, py, 2.6, -.0252, .0016, CHROME, .0003, 12)
    for py0 in (514, 593):
        rect(100, py0, 172, py0 + 27, -.036, -.0244, white, .0038)
        for i in range(6): disc(108 + i * 11.2, py0 + 14, 3.2, -.0366, .0022, CHROME, .0004, 12)
    rect(106, 639, 171, 646, -.031, -.0244, CHROME, .0012)                      # bridge
    for i in range(6): rect(110 + i * 9.8, 636, 117 + i * 9.8, 655, -.038, -.030, CHROME, .0012)
    for px in (108, 169): disc(px, 650, 4, -.034, .008, CHROME)
    slab(T, [q(*p) for p in [(110, 681), (124, 677), (150, 677), (167, 682), (171, 700), (170, 742), (164, 750), (116, 750), (109, 742), (107, 700)]], -.0275, -.0228, CHROME, .0022)
    rect(118, 728, 160, 734, -.032, -.027, STEEL, .001)
    for i in range(6): disc(121 + i * 7.4, 731, 2, -.0335, .004, ink, 0, 10)
    for px, py in ((114, 687), (163, 687), (115, 743), (163, 743), (140, 683)): disc(px, py, 2.8, -.029, .002, STEEL, .0003, 10)
    tube([P(157, 694, -.031), P(160, 706, -.047), P(170, 726, -.052), P(192, 752, -.052), P(222, 778, -.05)], .0026, CHROME)   # trem arm: long, bare
    disc(224, 779, 5.4, -.05, .006, CHROME)
    for px, py in ((196, 619), (210, 654)):                                      # two flat metal knobs
        disc(px, py, 11, -.0262, .003, CHROME); disc(px, py, 9, -.033, .012, ALU, .0016, 40); disc(px, py, 4, -.0398, .0012, CHROME)
    disc(211, 540, 7, -.0258, .002, CHROME)                                      # toggle
    tube([P(211, 540, -.026), P(214, 535, -.043)], .0022, CHROME, 0)
    disc(214, 535, 3, -.044, .005, PLASTIC_W)
    disc(237, 690, 6, -.025, .004, CHROME); disc(237, 690, 2.6, -.0278, .001, ink, 0)
    # neck, frets, dots, head, tuners, strings
    slab(T, [q(*p) for p in [(111, 505), (154, 505), (132, 148), (101, 148)]], -.0315, -.008, maple, .007)
    def edge(py):
        f = (py - 148) / (505 - 148); return 101 + 10 * f, 132 + 22 * f
    nut, bridge = 150.0, 646.0
    fy = [bridge - (bridge - nut) * 2 ** (-n / 12) for n in range(22)]
    for y_ in fy[1:]:
        a_, b_ = edge(y_); tube([P(a_ + .8, y_, -.0322), P(b_ - .8, y_, -.0322)], .00095, CHROME, 0, 2)
    for n in (3, 5, 7, 9, 12, 15, 17, 19, 21):
        yy = (fy[n - 1] + fy[n]) / 2; a_, b_ = edge(yy)
        for xx in ((a_ + b_) / 2,) if n != 12 else (a_ + (b_ - a_) * .28, a_ + (b_ - a_) * .72):
            disc(xx, yy, 3.0, -.0318, .0008, ink, 0, 14)
    rect(101.5, 145, 131.5, 150, -.0362, -.031, PLASTIC_W, .001)
    slab(T, [q(*p) for p in head_px], -.027, -.012, maple, .003)
    for i in range(6):
        px, py = 104.0 - i * .9, 130 - i * 20.5
        post = (px + 6 + i * 1.0, py)
        disc(*post, 4, -.029, .004, CHROME)
        cyl(T, (q(*post)[0], -.034, q(*post)[1]), .0032, .014, CHROME, 12, axis="y")
        tube([P(post[0] - 4, py, -.019), P(px - 9, py, -.019)], .0032, CHROME, 0)
        lathe(T @ Matrix.Translation((q(px - 13, py)[0], -.019, q(px - 13, py)[1])) @ Matrix.Rotation(math.pi / 2, 4, "Y"), [(.003, -.007), (.0095, -.003), (.0095, .003), (.003, .007)], CHROME, 20)
    for i in range(6):
        post = (110.0 - .9 * i + i * 1.0, 130 - i * 20.5)
        tube([P(*post, -.040), P(104.5 + i * 4.8, 148, -.0368), P(115.5 + i * 9.8, 645, -.0405), P(121 + i * 7.4, 731, -.034)], .00058 - i * .00006, STEEL, 0, 2)
    # strap button, the cable out of the jack, and the stand under it
    cable_from = jack_plug(P(237, 690, -.027), T.to_3x3() @ Vector((.5, -.6, -.45)))
    tube([cable_from, cable_from + Vector((.05, -.05, -.06)), Vector((base.x + .26, base.y - .08, .008)), Vector((base.x + .12, base.y + .2, .008)), Vector((base.x - .3, base.y + .1, .008))], .0046, RUBBER, 12)
    foam = M("foam", "#0a0a0a", .95, bump=.6, bscale=500)
    B = frame((base.x, base.y, 0), .16)
    for sx in (-1, 1):
        tube([B @ Vector((sx * .2, -.17, .013)), B @ Vector((0, .09, .34))], .011, BLACK, 0)
        tube([B @ Vector((0, .09, .34)), B @ Vector((sx * .02, .13, .76))], .011, BLACK, 0)
        yoke = T @ Vector((sx * .115, 0, q(137 + sx * 80, 772)[1]))
        tube([B @ Vector((0, .09, .3)), yoke + Vector((0, .05, -.03)), yoke + Vector((0, -.05, -.026)), yoke + Vector((0, -.055, .02))], .01, foam, 0)
        lathe(Matrix.Translation(B @ Vector((sx * .2, -.17, .013))), [(.012, -.013), (.017, 0), (.012, .016)], RUBBER, 12)
    tube([B @ Vector((0, .09, .34)), B @ Vector((0, .34, .013))], .011, BLACK, 0)
    cyl(B, (0, .09, .34), .024, .05, BLACK)
    for sx in (-1, 1):
        tube([B @ Vector((sx * .02, .13, .75)), B @ Vector((sx * .075, .1, .77)), B @ Vector((sx * .08, .05, .77))], .011, foam, 0)

# ================================================================ cans, case, bags, crate, rug, floor litter
def can(T, label=True):
    r, h = .0331, .122
    lathe(T, [(0, .008), (.02, .004), (.027, .0), (.031, .002), (r, .012), (r, h - .016), (.0285, h - .006), (.027, h), (.025, h - .001), (.024, h - .005), (0, h - .006)],
          M("can_alu", "#b9bcc0", .24, 1), 48, False)
    cyl(T, (0, -.008, h - .004), .006, .002, ALU, 12)
    if not label: return
    gold = M("hl_gold", "#b48d3a", .3, .8, grain=.1, gscale=80)
    cream = M("hl_cream", "#d9d0b4", .4)
    lathe(T, [(r + .0003, .012), (r + .0003, h - .016)], gold, 64, False)
    def wrap(z0, z1, a0, a1, m, rr):
        n = 24; vs = []
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            for z in (z0, z1): vs.append(T @ Vector((rr * math.sin(a), -rr * math.cos(a), z)))
        finish(obj("label", vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], m), 80)
    wrap(.036, .09, -1.25, 1.25, cream, r + .0006)
    red = M("hl_red", "#8e1220", .4)
    for body, z, size, font, m in (("Miller", .075, .024, SCRIPT, red), ("HIGH LIFE", .052, .0135, BOLD, red), ("THE CHAMPAGNE OF BEERS", .041, .0055, BOLD, red)):
        o = text(Matrix(), (0, 0, 0), body, size, m, font, offset=.0002)
        o.matrix_world = Matrix()
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=2, use_grid_fill=True)
        for v in bm.verts:                                                  # bend the lettering round the can
            x, y = v.co.x, v.co.y; a = x / r
            v.co = T @ Vector(((r + .0011) * math.sin(a), -(r + .0011) * math.cos(a), z + y))
        bm.to_mesh(me); bm.free()
        me.materials.clear(); me.materials.append(m)
        link(bpy.data.objects.new("lbl", me)); bpy.data.objects.remove(o)

def road_case():
    """flight case in the near corner: laminate panels, aluminium edging, rivets, ball corners, a butterfly latch"""
    top = .6
    T = frame((-1.2, 2.55, 0), -.42)
    w, d = .7, .45
    ply = M("laminate", "#0f1012", .42, bump=.5, bscale=350, wear=("#55524c", .14), wscale=18, grain=.2)
    box(T, (0, 0, top / 2 + .05), (w - .014, d - .014, top - .1), ply, .002)
    alu = M("case_alu", "#868b90", .38, 1, grain=.2, wear=("#4a4640", .2), wscale=30, bump=.15)
    zs = (.06, top - .2, top)
    for z in zs:
        for sy in (-1, 1): box(T, (0, sy * d / 2, z), (w, .024, .028), alu, .006)
        for sx in (-1, 1): box(T, (sx * w / 2, 0, z), (.024, d, .028), alu, .006)
    for sx in (-1, 1):
        for sy in (-1, 1): box(T, (sx * w / 2, sy * d / 2, top / 2 + .03), (.028, .028, top - .06), alu, .006)
    for z in zs:
        for sx in (-1, 1):
            for sy in (-1, 1):
                lathe(T @ Matrix.Translation((sx * w / 2, sy * d / 2, z)), [(0, -.028), (.024, -.018), (.03, 0), (.024, .018), (0, .028)], CHROME, 16, False)
    for z in zs:
        for i in range(11):
            x = -w / 2 + .06 + i * (w - .12) / 10
            cyl(T, (x, -d / 2 - .0128, z), .0046, .0025, CHROME, 10, axis="y")
            cyl(T, (x, -d / 2, z + .0145), .0046, .0025, CHROME, 10)
        for i in range(6):
            y = -d / 2 + .06 + i * (d - .12) / 5
            cyl(T, (w / 2 + .0128, y, z), .0046, .0025, CHROME, 10, axis="x")
    for x in (-.16, .18):
        box(T, (x, -d / 2 - .012, top - .2), (.085, .008, .1), alu, .003)
        cyl(T, (x, -d / 2 - .019, top - .2), .022, .006, CHROME, 20, axis="y")
        box(T, (x, -d / 2 - .024, top - .2), (.036, .006, .011), STEEL, .002)
    for _ in range(3):                                                      # strips of old tape on the lid
        a = rnd(-.25, .25)
        box(T @ Matrix.Translation((rnd(-.2, .2), rnd(-.13, .13), top + .0006)) @ Matrix.Rotation(a, 4, "Z"), (0, 0, 0), (rnd(.08, .2), .046, .0008), CANVAS_TAPE, .0002)
    can(T @ Matrix.Translation((-.22, .05, top + .014)), False)

def soft(T, size, m, puff=.035, seed=1, sag=.3):
    """a stuffed fabric shape: a rounded box, swollen, creased, slumped"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=40, use_grid_fill=True)
    for v in bm.verts:
        p = v.co * 2
        k = (abs(p.x) ** 4 + abs(p.y) ** 4 + abs(p.z) ** 4) ** .25
        s = p / k
        co = Vector((s.x * size[0] / 2, s.y * size[1] / 2, s.z * size[2] / 2))
        co.x *= 1 + sag * max(0, -s.z) * .5 - sag * max(0, s.z) * .4
        n = mnoise.fractal(co * 9 + Vector((seed,) * 3), .9, 2.1, 5)
        fold = math.sin(co.z * 55 + mnoise.noise(co * 6) * 5) * .25
        v.co = co + s.normalized() * puff * (n + fold * .5)
    me = bpy.data.meshes.new("soft"); bm.to_mesh(me); bm.free(); me.materials.append(m)
    o = link(bpy.data.objects.new("soft", me)); o.matrix_world = T
    return finish(o, 60)

def zipper(T, pts):
    w = [T @ Vector(p) for p in pts]
    tube(w, .0042, M("zip", "#3b3d40", .4, .7, bump=1, bscale=900))
    box(Matrix.Translation(w[-1]), (0, -.004, -.014), (.008, .004, .03), CHROME, .0015)

def backpack():
    c = at(455, 975, 3.62)
    T = frame((c.x, c.y, .2), .25, -.08)
    soft(T, (.4, .24, .44), NYLON, .02, 4)
    soft(T @ Matrix.Translation((0, -.11, -.07)), (.3, .1, .24), NYLON2, .012, 9, .15)
    zipper(T, [(-.14, -.13, .02), (-.05, -.172, .05), (.07, -.17, .045), (.14, -.13, .0)])
    zipper(T, [(-.17, -.08, .12), (-.08, -.125, .18), (.08, -.125, .175), (.17, -.08, .1)])
    for sx in (-.11, .11):
        tube([T @ Vector((sx, .05, .2)), T @ Vector((sx * 1.2, -.05, .24)), T @ Vector((sx * 1.7, -.13, .1)), T @ Vector((sx * 1.8, -.12, -.16))], .012, NYLON, 6)
    box(T, (.17, -.145, -.13), (.026, .016, .05), PLASTIC_K, .005)

def gig_bag():
    c = at(1722, 650, 4.18)
    T = frame((c.x, c.y, 0), -.18, -.09, .05)
    # guitar-shaped outline, padded
    half = [(0, .03), (.17, .05), (.2, .16), (.19, .28), (.135, .39), (.13, .46), (.165, .54), (.15, .63), (.085, .69), (.06, .75), (.06, .92), (.085, .96), (.08, 1.08), (.0, 1.11)]
    pts = half + [(-x, z) for x, z in half[::-1][1:-1]]
    o = slab(T, pts, -.05, .05, NYLON, .045)
    o.modifiers["b"].segments = 6
    slab(T, [(x * .72, z * .46 + .05) for x, z in [(.0, .06), (.18, .09), (.2, .3), (.17, .55), (.1, .66), (-.1, .66), (-.17, .55), (-.2, .3), (-.18, .09)]], -.075, -.045, NYLON2, .022)
    zipper(T, [(-.11, -.077, .34), (-.02, -.079, .36), (.09, -.077, .345)])
    zipper(T, [(.075, -.052, .99), (.052, -.052, .8), (.11, -.052, .66), (.15, -.052, .52), (.12, -.052, .4)])
    for sx in (-1, 1):
        tube([T @ Vector((sx * .03, -.06, .68)), T @ Vector((sx * .09, -.085, .5)), T @ Vector((sx * .11, -.07, .2))], .011, NYLON, 6)
    tube([T @ Vector((-.04, -.055, .98)), T @ Vector((0, -.085, 1.02)), T @ Vector((.04, -.055, .98))], .009, RUBBER, 6)

def litter():
    c = at(1975, 900, 4.12)
    T = frame((c.x, c.y, 0), -.12)
    milk_crate(T, .34, .34, .3, "#15161a")
    orange = M("ext_orange", "#c0480a", .45, wear=("#5a3014", .25))
    for k in range(13):                                                     # a coiled extension lead stuffed in the top
        cx, cy, z = rnd(-.03, .03), rnd(-.03, .03), .19 + k * .011
        rr = rnd(.09, .135)
        tube([T @ Vector((cx + rr * math.cos(a), cy + rr * math.sin(a), z + rnd(-.012, .012))) for a in [i * .785 + k for i in range(10)]], .0065, orange, 6, 3)
    tube([T @ Vector((.1, -.08, .3)), T @ Vector((.15, -.19, .31)), T @ Vector((.19, -.2, .12)), T @ Vector((.12, -.3, .012))], .0065, orange)
    # power strip with its plugs
    p = at(1800, 1068, 3.66)
    S_ = frame((p.x, p.y, 0), -.3)
    off = M("strip", "#8d8a80", .45, wear=("#4a463c", .2), wscale=40)
    box(S_, (0, 0, .021), (.36, .056, .038), off, .009)
    for i in range(5):
        x = -.13 + i * .05
        box(S_, (x, 0, .041), (.03, .034, .003), M("socket", "#242424", .5), .002)
    cyl(S_, (.15, 0, .042), .0085, .006, RED_LED, 16)
    for i, x in enumerate((-.13, -.03, .07)):
        box(S_, (x, 0, .058), (.036, .03, .034), PLASTIC_K, .007)
        tube([S_ @ Vector((x, 0, .075)), S_ @ Vector((x + rnd(-.05, .05), rnd(.02, .08), .11)), S_ @ Vector((x + rnd(-.1, .1), .16, .012)), S_ @ Vector((x + rnd(-.4, .2), rnd(.3, .55), .008))], .0045, RUBBER)
    tube([S_ @ Vector((.18, 0, .02)), S_ @ Vector((.25, 0, .012)), S_ @ Vector((.4, -.05, .008)), S_ @ Vector((.8, .1, .008))], .0065, M("cord_grey", "#55575a", .5))
    # empties
    for u, v, d, yaw, stand in ((1378, 885, 4.4, .7, False), (1925, 990, 3.8, -.4, False), (1432, 862, 4.55, 0, True)):
        p = at(u, v, d)
        if stand: T_ = frame((p.x, p.y, 0))
        else: T_ = frame((p.x, p.y, .034), yaw, 0, math.pi / 2)
        can(T_, stand)
    for _ in range(70):                                                     # caps, grit, a few picks
        x, y = rnd(-1.6, 2.1), rnd(3.4, 4.8)
        r = rnd(.003, .012)
        cyl(frame((x, y, .017), rnd(0, 3), rnd(-.2, .2)), (0, 0, 0), r, .002, random.choice((CHROME, PAPER_T, BLACK, BRONZE, PAPER_T)), 8, .0005)
    for a, b in (((.36, 3.78), (.62, 3.72)), ((.72, 3.95), (.98, 3.9)), ((-1.2, 3.7), (-.95, 3.78))):
        mid = Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, .018))
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        box(frame(mid, ang), (0, 0, 0), (math.dist(a, b), .05, .0012), CANVAS_TAPE, .0004)
    for k in range(6):                                                      # more cable, because there is always more cable
        x, y = rnd(-1.2, 1.8), rnd(3.6, 4.7)
        pts = [Vector((x, y, .02))]
        for i in range(6): pts.append(pts[-1] + Vector((rnd(-.38, .38), rnd(-.22, .22), 0)))
        for p in pts:
            p.y = min(4.9, max(3.45, p.y)); p.z = .016 + rnd(0, .01)
        tube(pts, rnd(.0035, .0055), RUBBER, 10, 3)

def rug():
    """an old patterned rug: border bands, a field of medallions, worn to the threads in places"""
    W_, D_, N = 1024, 768, None
    u, v = np.meshgrid(np.linspace(0, 1, W_), np.linspace(0, 1, D_))
    col = np.zeros((D_, W_, 3), np.float32)
    def paint(mask, hx): col[mask] = [int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    paint(u >= 0, "#4a1d1a")
    e = np.minimum(np.minimum(u, 1 - u) * 4 / 3, np.minimum(v, 1 - v))
    cell = lambda k, a, b: (np.abs((a * k) % 1 - .5), np.abs((b * k) % 1 - .5))
    du, dv = cell(9, u * 4 / 3, v)
    paint((du + dv < .34) & (e > .16), "#1d2438")
    paint((du + dv < .2) & (e > .16), "#8a7050")
    paint((np.maximum(du, dv) < .07) & (e > .16), "#5a2018")
    r = np.hypot((u - .5) * 4 / 3, v - .5); ang = np.arctan2(v - .5, (u - .5) * 4 / 3)
    edge = .2 + .035 * np.abs(np.sin(ang * 8))
    paint(r < edge, "#1d2438"); paint(r < edge - .025, "#8a7050"); paint(r < edge - .05, "#54201a"); paint(r < .06 + .02 * np.abs(np.sin(ang * 6)), "#20283c")
    for lo, hi, hx in ((0, .02, "#6b5a40"), (.02, .045, "#1d2438"), (.045, .1, "#3e1714"), (.1, .125, "#8a7050"), (.125, .16, "#1d2438")):
        paint((e >= lo) & (e < hi), hx)
    d2u, d2v = cell(34, u * 4 / 3, v)
    paint((e > .05) & (e < .095) & (d2u + d2v < .3), "#8a7050")
    rs = np.random.default_rng(3)
    def cloud(k):
        g = rs.random((k + 1, k + 1))
        xi, yi = u * k, v * k; x0, y0 = np.minimum(xi.astype(int), k - 1), np.minimum(yi.astype(int), k - 1); fx, fy = xi - x0, yi - y0
        return (g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx) * (1 - fy) + (g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx) * fy
    worn = np.clip((cloud(7) * .6 + cloud(23) * .4 - .52) * 4, 0, .75)[..., None]
    col = col * (1 - worn) + np.array((.33, .29, .23), np.float32) * worn
    col *= (.82 + .36 * rs.random((D_, W_)))[..., None] * (.7 + .6 * cloud(4))[..., None]
    img = bpy.data.images.new("rug", W_, D_, alpha=True)
    img.pixels.foreach_set(np.concatenate([np.clip(col, 0, 1), np.ones((D_, W_, 1))], 2).astype(np.float32).ravel())
    img.pack()
    m = bpy.data.materials.new("rug"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .95; b.inputs["Specular IOR Level"].default_value = .15
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 260
    geo = nt.nodes.new("ShaderNodeNewGeometry"); nt.links.new(geo.outputs["Position"], n.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1; bp.inputs["Distance"].default_value = .006
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    w, d, nx, ny = 2.3, 1.75, 120, 90
    T = frame((.18, 4.02, 0), .05)
    vs, fs, uvs = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = (i / nx - .5) * w, (j / ny - .5) * d
            z = .006 + .005 * max(0, mnoise.noise(Vector((x * 2.6, y * 3.4, 1.7))))
            vs.append(T @ Vector((x, y, z))); uvs.append((i / nx, j / ny))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i; fs.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new("rug"); me.from_pydata([tuple(p) for p in vs], [], fs); me.materials.append(m)
    lay = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices: lay.data[li].uv = uvs[me.loops[li].vertex_index]
    finish(link(bpy.data.objects.new("rug", me)), 70)
    for i in range(0, 150):
        x = (i / 149 - .5) * w
        for s in (-1, 1):
            tube([T @ Vector((x, s * d / 2, .006)), T @ Vector((x + rnd(-.012, .012), s * (d / 2 + rnd(.02, .045)), .003))], .0014, M("fringe", "#6e6450", .9), 0, 1)

# ================================================================ a hundred years of the same walls
def walls_and_junk():
    crack = M("crack", "#0b0b0a", 1)
    for u, v, n in ((905, 250, 8),):
        p = at(u, v, BACK - .022); pts = [p]
        for i in range(n):
            p = p + Vector((rnd(-.035, .045), 0, rnd(-.075, -.015))); pts.append(p)
        tube(pts, .001, crack, 0, 1)
    for u, v in ((760, 330), (1130, 385), (1610, 300), (940, 190), (1290, 215)):       # nails from forgotten things
        cyl(Matrix(), at(u, v, BACK - .03), .006, .02, STEEL, 8, axis="y")
    # the cast iron drain stack and a breaker panel, right of the drums
    iron = M("cast_iron", "#2b2a29", .6, .7, bump=1, bscale=160, wear=("#5a3418", .3), wscale=8)
    x = at(1600, 300, 4.9).x
    cyl(Matrix(), (x, 4.9, 1.0), .055, 2.1, iron, 32)
    for z in (.32, 1.02, 1.66): cyl(Matrix(), (x, 4.9, z), .068, .06, iron, 32, .006)
    tube([(x, 4.9, .5), (x - .11, 4.9, .62), (x - .17, 4.93, .66), (x - .19, 5.02, .66)], .042, iron)
    c = at(1545, 440, BACK - .05)
    box(Matrix(), c, (.24, .07, .34), M("panel_grey", "#5a5e60", .45, .6, wear=("#54331c", .22), wscale=14), .008)
    box(Matrix(), c + Vector((0, -.04, -.005)), (.19, .012, .28), M("panel_door", "#4d5153", .4, .6, wear=("#54331c", .18)), .004)
    cyl(Matrix(), c + Vector((.07, -.05, 0)), .008, .012, CHROME, 12, axis="y")
    for dx in (-.06, .05): tube([c + Vector((dx, 0, .17)), c + Vector((dx, .02, .5)), c + Vector((dx + .03, .02, 1.0))], .01, STEEL, 0)
    # paint cans on the footing, a broom in the corner, a folding chair against the wall
    for u, d, r, h in ((600, 4.82, .085, .19), (660, 4.86, .07, .15), (622, 4.8, .06, .09)):
        p = at(u, 900, d); z = h / 2 if r > .065 else .19 + h / 2
        cyl(Matrix(), (p.x, d, z), r, h, M("tin", "#8b8e8c", .35, .9, wear=("#5a3a20", .3), wscale=14), 32, .006)
        cyl(Matrix(), (p.x, d, z), r + .001, h * .55, M("tin_label", "#55606a", .7, grain=.2), 32)
        for s in (-1, 1): lathe(Matrix.Translation((p.x, d, z + s * h / 2)), [(r - .004, -.004), (r + .003, 0), (r - .004, .004)], STEEL, 32, False)
    st = M("broom_wood", "#5a4228", .6, grain=.3, gscale=40)
    a = at(548, 290, 4.93); b = Vector((at(585, 800, 4.7).x, 4.7, .2))
    tube([a, b], .013, st, 0)
    box(frame(b, ry=-.06), (0, 0, -.035), (.2, .045, .05), M("broom_head", "#6a1c14", .6), .006)
    bristle = M("bristle", "#8a7444", .9)
    for i in range(90):
        x0 = rnd(-.095, .095)
        tube([b + Vector((x0, rnd(-.018, .018), -.055)), b + Vector((x0 * 1.35 + rnd(-.012, .012), rnd(-.03, .03), -.19 + rnd(-.008, .012)))], .0014, bristle, 0, 1)
    ch = M("chair", "#3b3833", .4, .8, wear=("#6a4a2a", .2))
    C_ = frame((at(1500, 900, 4.8).x, 4.82, 0), .1, -.11)
    for sx in (-.19, .19):
        tube([C_ @ Vector((sx, -.06, .012)), C_ @ Vector((sx, 0, .78)), C_ @ Vector((sx * .8, .01, .85))], .012, ch, 4)
        tube([C_ @ Vector((sx, .05, .012)), C_ @ Vector((sx, -.03, .5))], .011, ch, 0)
    for z, hh in ((.76, .1), (.45, .05)):
        box(C_, (0, -.012, z), (.38, .022, hh), ch, .008)
    # a spare cymbal bag and a kick-drum's worth of rag, tucked behind
    p = at(742, 800, 4.75)
    cyl(frame((p.x, 4.8, .27), rx=-.16), (0, 0, 0), .26, .07, NYLON2, 64, .028, axis="y")

# ================================================================ build
room(); lights(); rug()
T_amp_pos = at(318, 800, 3.95)
crate_T = frame((T_amp_pos.x, T_amp_pos.y, 0), .14)
milk_crate(crate_T, .46, .3, .3, "#3a1512")
deluxe((T_amp_pos.x, T_amp_pos.y, .312), .14)
can(frame((T_amp_pos.x - .06, T_amp_pos.y - .03, .762), .5))
pa_speaker(); drum_kit(); mic(); pedals(); guitar(); backpack(); road_case(); gig_bag(); litter()
bass_rig((at(1852, 500, 4.55).x, 4.55, .05), -.3)
walls_and_junk()

# ---------------------------------------------------------------- light and camera
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)

def area(loc, aim, energy, color, size, name="a"):
    if GROUP is not None: return
    L = bpy.data.lights.new(name, "AREA"); L.energy, L.color, L.size = energy, color, size
    o = link(bpy.data.objects.new(name, L)); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = o.visible_transmission = False

area((-1.5, 1.6, 1.9), (.2, 4.4, .5), 34, (.72, .82, 1.0), 1.1)        # spill down the stairs behind you
area((1.9, 2.4, 1.85), (.6, 4.4, .4), 14, (1.0, .78, .55), .6)          # a bare bulb, out of shot
area((.1, 3.3, 1.93), (.1, 4.3, 0), 9, (.8, .86, 1.0), .8)
area((-.65, 5.25, 1.75), (-.3, 4.0, .6), 2.0, (1.0, .5, .18), .3)      # streetlamp through the window

cam = bpy.data.cameras.new("c"); cam.lens, cam.sensor_width = 40, 36
cam.shift_y = (V0 - 576) / 2048
cam.dof.use_dof, cam.dof.focus_distance, cam.dof.aperture_fstop = True, 3.9, 3.2
co = link(bpy.data.objects.new("c", cam)); co.location = (0, 0, H); co.rotation_euler = (math.pi / 2, 0, 0); sc.camera = co

sc.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "METAL"; prefs.get_devices()
for dv in prefs.devices: dv.use = True
cy = sc.cycles
cy.device, cy.samples, cy.use_denoising, cy.use_adaptive_sampling = "GPU", SAMPLES, True, True
cy.sample_clamp_indirect, cy.use_light_tree, cy.max_bounces = 4.0, True, 6
sc.render.resolution_x, sc.render.resolution_y = WIDTH, WIDTH * 9 // 16
sc.view_settings.view_transform = "AgX"
sc.view_settings.exposure = .25
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = OUT
import os
if os.environ.get("SAVE"): bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE"]); sys.exit(0)
bpy.ops.render.render(write_still=True)
print("DONE", OUT, "bulbs", bulb_count[0])
