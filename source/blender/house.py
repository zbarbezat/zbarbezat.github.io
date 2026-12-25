"""The hero rowhouse, modelled for real and seen through the same camera as the street photo.
Run:  blender -b --disable-autoexec -P house.py -- OUT.png [SCALE] [SAMPLES]
Renders only the house (transparent elsewhere) at 2560x1440*SCALE, cropped to BOX."""
import bpy, bmesh, json, math, random, sys
from mathutils import Vector, Matrix

ROOT = "/Users/zak/src/site-redesign/"
TEX = ROOT + "blender/assets/tex/"
argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
SCALE = float(argv[1]) if len(argv) > 1 else 1.0
SAMPLES = int(argv[2]) if len(argv) > 2 else 96
random.seed(7)

# ---------------------------------------------------------------- camera (matches the photo)
W, H, F, HOR, YAW = 2560, 1440, 2844.0, 1050.0, 45.75
CAMH, C = 1.02, 26.3                       # metres: camera height, depth of the facade on the centre line
M = 1.0 / math.tan(math.radians(YAW))      # facade: Y = C + M * X

def wall_point(u, v):
    k = (u - W / 2) / F
    y = C / (1 - M * k)
    return k * y, y, CAMH + (HOR - v) * y / F

AXIS = Vector((1, M, 0)).normalized()      # along the facade, to the right
OUTN = Vector((M, -1, 0)).normalized()     # out of the wall, toward the street
ORIGIN = Vector((0, C, 0))

def sz(u, v):
    x, y, z = wall_point(u, v)
    return (Vector((x, y, 0)) - ORIGIN).dot(AXIS), z

def P(s, z, d=0.0):
    """facade coordinates -> world. d is distance in front of the wall (negative = recessed)."""
    return ORIGIN + AXIS * s + OUTN * d + Vector((0, 0, z))

def project(p):
    return (W / 2 + F * p.x / p.y, HOR - F * (p.z - CAMH) / p.y)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def link(o):
    sc.collection.objects.link(o)
    return o

# ---------------------------------------------------------------- materials
def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"]

def node(nt, kind, **kw):
    n = nt.nodes.new(kind)
    for k, v in kw.items():
        setattr(n, k, v)
    return n

def noise(nt, vec, scale, detail=6, rough=.6):
    n = node(nt, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    nt.links.new(vec, n.inputs["Vector"])
    return n.outputs["Fac"]

def ramp(nt, fac, stops):
    r = node(nt, "ShaderNodeValToRGB")
    el = r.color_ramp.elements
    while len(el) < len(stops):
        el.new(.5)
    for e, (p, c) in zip(el, stops):
        e.position = p
        e.color = (c, c, c, 1) if isinstance(c, (int, float)) else (*c, 1)
    nt.links.new(fac, r.inputs["Fac"])
    return r.outputs["Color"]

def mix(nt, a, b, fac, blend="MIX"):
    n = node(nt, "ShaderNodeMix", data_type="RGBA", blend_type=blend)
    for sock, val in ((n.inputs[6], a), (n.inputs[7], b), (n.inputs[0], fac)):
        if isinstance(val, (int, float)):
            sock.default_value = val
        elif isinstance(val, tuple):
            sock.default_value = (*val, 1)
        else:
            nt.links.new(val, sock)
    return n.outputs[2]

def bump(nt, b, height, strength, dist=.01):
    n = node(nt, "ShaderNodeBump")
    n.inputs["Strength"].default_value = strength
    n.inputs["Distance"].default_value = dist
    nt.links.new(height, n.inputs["Height"])
    nt.links.new(n.outputs["Normal"], b.inputs["Normal"])

def position(nt):
    return node(nt, "ShaderNodeNewGeometry").outputs["Position"]

def brick_mat():
    """photo brick on facade UVs (metres), with soot, patching and a darker base"""
    m, nt, b = new_mat("brick")
    uv = node(nt, "ShaderNodeUVMap").outputs["UV"]
    mp = node(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / 1.75, 1 / 1.75, 1)
    nt.links.new(uv, mp.inputs["Vector"])
    def img(name, data=False):
        t = node(nt, "ShaderNodeTexImage")
        t.image = bpy.data.images.load(TEX + "red_brick/" + name)
        if data:
            t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs[0], t.inputs["Vector"])
        return t.outputs["Color"]
    hs = node(nt, "ShaderNodeHueSaturation")
    hs.inputs["Hue"].default_value = .502
    hs.inputs["Saturation"].default_value = 1.06
    hs.inputs["Value"].default_value = .53
    gam = node(nt, "ShaderNodeGamma")
    gam.inputs["Gamma"].default_value = 1.22
    nt.links.new(img("diff.jpg"), gam.inputs["Color"])
    nt.links.new(gam.outputs[0], hs.inputs["Color"])
    pos = position(nt)
    col = mix(nt, hs.outputs["Color"], ramp(nt, noise(nt, pos, .55), [(.34, .84), (.66, 1.1)]), 1.0, "MULTIPLY")
    col = mix(nt, col, ramp(nt, noise(nt, pos, 3.2), [(.4, .93), (.62, 1.05)]), 1.0, "MULTIPLY")
    sep = node(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(pos, sep.inputs[0])
    low = node(nt, "ShaderNodeMapRange")
    low.inputs["From Min"].default_value = .4
    low.inputs["From Max"].default_value = 2.6
    low.inputs["To Min"].default_value = .72
    low.inputs["To Max"].default_value = 1.0
    nt.links.new(sep.outputs["Z"], low.inputs["Value"])
    grey = node(nt, "ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(low.outputs[0], grey.inputs[i])
    col = mix(nt, col, grey.outputs[0], 1.0, "MULTIPLY")
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = .86
    nm = node(nt, "ShaderNodeNormalMap")
    nm.inputs["Strength"].default_value = .9
    nt.links.new(img("nor.jpg", True), nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m

def stone(name, base, dark, scale=9, rough=.72, grain=.35, veins=None):
    m, nt, b = new_mat(name)
    pos = position(nt)
    col = mix(nt, base, dark, ramp(nt, noise(nt, pos, scale * .25), [(.45, 0), (.72, .8)]))
    col = mix(nt, col, ramp(nt, noise(nt, pos, scale * 9, 2), [(.3, .82), (.7, 1.14)]), 1.0, "MULTIPLY")
    if veins:
        warp = node(nt, "ShaderNodeTexNoise")
        warp.inputs["Scale"].default_value = 2.4
        warp.inputs["Detail"].default_value = 8
        warp.inputs["Distortion"].default_value = 2.2
        nt.links.new(pos, warp.inputs["Vector"])
        col = mix(nt, col, veins, ramp(nt, warp.outputs["Fac"], [(.47, 0), (.5, .85), (.53, 0)]))
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bump(nt, b, noise(nt, pos, scale * 4), grain, .012)
    return m

def paint(name, color, rough=.45, wear=.25, metal=0.0):
    m, nt, b = new_mat(name)
    pos = position(nt)
    col = mix(nt, color, tuple(c * .55 for c in color), ramp(nt, noise(nt, pos, 5), [(.48, 0), (.68, wear * 2)]))
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(ramp(nt, noise(nt, pos, 14), [(.3, rough * .8), (.7, min(1, rough * 1.25))]), b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = metal
    bump(nt, b, noise(nt, pos, 60), .12, .004)
    return m

plate_img = bpy.data.images.load(ROOT + "street/plate.jpg")

def photo_mat(name, strength, tint=(1, 1, 1)):
    """whatever is behind the glass: cut from the photo, lit from within, seen through a faint reflection"""
    m, nt, b = new_mat(name)
    t = node(nt, "ShaderNodeTexImage", extension="EXTEND")
    t.image = plate_img
    nt.links.new(node(nt, "ShaderNodeUVMap").outputs["UV"], t.inputs["Vector"])
    col = mix(nt, t.outputs["Color"], tint, 1.0, "MULTIPLY")
    em = node(nt, "ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(col, em.inputs["Color"])
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m

def glass_mat():
    m, nt, b = new_mat("glass")
    out = nt.nodes["Material Output"]
    gl = node(nt, "ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = .03
    pos = position(nt)
    n = node(nt, "ShaderNodeBump")
    n.inputs["Strength"].default_value = .25
    n.inputs["Distance"].default_value = .06
    nt.links.new(noise(nt, pos, 2.2, 1), n.inputs["Height"])
    nt.links.new(n.outputs["Normal"], gl.inputs["Normal"])
    fr = node(nt, "ShaderNodeFresnel")
    fr.inputs["IOR"].default_value = 1.5
    mx = node(nt, "ShaderNodeMixShader")
    nt.links.new(fr.outputs[0], mx.inputs["Fac"])
    nt.links.new(node(nt, "ShaderNodeBsdfTransparent").outputs[0], mx.inputs[1])
    nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m

def frosted(name, color, strength):
    m, nt, b = new_mat(name)
    pos = position(nt)
    col = mix(nt, color, tuple(c * .45 for c in color), ramp(nt, noise(nt, pos, 1.6, 2), [(.35, 0), (.7, 1)]))
    col = mix(nt, col, ramp(nt, noise(nt, pos, 70, 2), [(.35, .78), (.65, 1.18)]), 1.0, "MULTIPLY")
    nt.links.new(col, b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = strength
    b.inputs["Base Color"].default_value = (.05, .04, .03, 1)
    b.inputs["Roughness"].default_value = .25
    return m

def occlude(m, dist, floor=.28):
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    src = b.inputs["Base Color"].links[0].from_socket
    ao = node(nt, "ShaderNodeAmbientOcclusion", samples=8)
    ao.inputs["Distance"].default_value = dist
    nt.links.new(mix(nt, src, ramp(nt, ao.outputs["AO"], [(.35, floor), (.95, 1.0)]), 1.0, "MULTIPLY"), b.inputs["Base Color"])

BRICK = brick_mat()
LIMESTONE = stone("lintel", (.34, .31, .24), (.16, .145, .11))
BASE = stone("basestone", (.17, .15, .125), (.07, .062, .052), 6, .8, .6)
MARBLE = stone("marble", (.50, .47, .37), (.30, .28, .22), 7, .38, .12, veins=(.20, .20, .21))
FRAME = paint("frame", (.25, .23, .175), .5, .3)
CORNICE = paint("cornice", (.40, .37, .25), .55, .5)
DOOR = paint("door", (.011, .014, .012), .3, .15)
IRON = paint("iron", (.009, .009, .010), .38, .3, .6)
BRASS = paint("brass", (.55, .36, .11), .28, .5, 1.0)
PIPE = paint("pipe", (.30, .29, .26), .5, .35, .3)
MORTAR = paint("mortar", (.16, .14, .12), .9, .2)
GLASS = glass_mat()
occlude(CORNICE, .22, .22)
occlude(BRICK, .14, .55)
for m_ in (LIMESTONE, BASE, MARBLE, FRAME):
    occlude(m_, .09, .45)

# ---------------------------------------------------------------- geometry helpers
def mesh_obj(name, verts, faces, mat, uvs=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    if uvs:
        layer = me.uv_layers.new(name="UVMap")
        i = 0
        for poly in me.polygons:
            for vi in poly.vertices:
                layer.data[i].uv = uvs[vi]
                i += 1
    for p in me.polygons:
        p.use_smooth = smooth
    return link(bpy.data.objects.new(name, me))

def box(s0, s1, z0, z1, d0, d1, mat, bevel=.008, name="box"):
    """a box in facade space; d0 = back, d1 = front"""
    v = [P(s, z, d) for d in (d0, d1) for z in (z0, z1) for s in (s0, s1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh_obj(name, v, f, mat)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    if bevel:
        md = o.modifiers.new("b", "BEVEL")
        md.width = bevel
        md.segments = 2
        md.limit_method = "ANGLE"
    return o

def wall(s0, s1, z0, z1, holes, mat, d=0.0, name="wall"):
    """a flat wall with rectangular holes, UVs in metres so brick courses stay level everywhere"""
    ss = sorted({s0, s1, *[h[i] for h in holes for i in (0, 1) if s0 < h[i] < s1]})
    zs = sorted({z0, z1, *[h[i] for h in holes for i in (2, 3) if z0 < h[i] < z1]})
    verts, faces, uvs = [], [], []
    for a, b in zip(ss, ss[1:]):
        for c, e in zip(zs, zs[1:]):
            ms, mz = (a + b) / 2, (c + e) / 2
            if any(h[0] < ms < h[1] and h[2] < mz < h[3] for h in holes):
                continue
            n = len(verts)
            for s, z in ((a, c), (b, c), (b, e), (a, e)):
                verts.append(P(s, z, d))
                uvs.append((s, z))
            faces.append((n, n + 1, n + 2, n + 3))
    return mesh_obj(name, verts, faces, mat, uvs)

def reveals(h, depth, mat, d=0.0):
    """the four inside faces of an opening"""
    s0, s1, z0, z1 = h
    for quad, uv in (
        (((s0, z0, d), (s0, z1, d), (s0, z1, d - depth), (s0, z0, d - depth)), ((0, z0), (0, z1), (depth, z1), (depth, z0))),
        (((s1, z0, d), (s1, z0, d - depth), (s1, z1, d - depth), (s1, z1, d)), ((0, z0), (depth, z0), (depth, z1), (0, z1))),
        (((s0, z1, d), (s1, z1, d), (s1, z1, d - depth), (s0, z1, d - depth)), ((s0, 0), (s1, 0), (s1, depth), (s0, depth))),
        (((s0, z0, d), (s0, z0, d - depth), (s1, z0, d - depth), (s1, z0, d)), ((s0, 0), (s0, depth), (s1, depth), (s1, 0))),
    ):
        mesh_obj("reveal", [P(*q) for q in quad], [(0, 1, 2, 3)], mat, list(uv))

def tube(points, radius, mat, name="tube", res=4):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = res
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for pt, co in zip(sp.points, points):
        pt.co = (*co, 1)
    cu.materials.append(mat)
    return link(bpy.data.objects.new(name, cu))

def photo_plane(quad_px, s0, s1, z0, z1, d, mat, inset=4):
    """a plane behind an opening, showing the matching patch of the photo"""
    tl, tr, br, bl = [Vector((u, v)) for u, v in quad_px]
    c = (tl + tr + br + bl) / 4
    q = [p + (c - p).normalized() * inset for p in (bl, br, tr, tl)]
    verts = [P(s0, z0, d), P(s1, z0, d), P(s1, z1, d), P(s0, z1, d)]
    return mesh_obj("inside", verts, [(0, 1, 2, 3)], mat, [(p.x / W, 1 - p.y / H) for p in q])

# ---------------------------------------------------------------- openings, from the facade grid
G = json.load(open(ROOT + "street/grid.json"))

def opening(key):
    pts = [sz(u, v) for u, v in G[key]]
    s0, s1 = (pts[0][0] + pts[3][0]) / 2, (pts[1][0] + pts[2][0]) / 2
    z1, z0 = (pts[0][1] + pts[1][1]) / 2, (pts[2][1] + pts[3][1]) / 2
    return [s0, s1, z0, z1]

left_up, right_up, front, door = (opening(k) for k in ("C0", "C1", "gC", "dC"))
# one size per kind, columns centred on each other
cl, cr = (door[0] + door[1]) / 2, (front[0] + front[1]) / 2
up_w, up_z0, up_z1 = (right_up[1] - right_up[0]), (left_up[2] + right_up[2]) / 2, (left_up[3] + right_up[3]) / 2
left_up = [cl - up_w / 2, cl + up_w / 2, up_z0, up_z1]
right_up = [cr - up_w / 2, cr + up_w / 2, up_z0, up_z1]

S0, S1 = sz(893, 600)[0], sz(1384, 600)[0]           # party walls
Z_CORNICE = sz(1150, 196)[1]                         # underside of the cornice
Z_TOP = sz(1150, 108)[1]
Z_STONE = door[2] - .02                              # stone base runs up to the threshold
base_h = [sz(1198, 1117)[0], sz(1343, 1117)[0], sz(1270, 1117)[1], sz(1270, 1022)[1]]
holes = [left_up, right_up, front, door, base_h]

# ---------------------------------------------------------------- walls
wall(S0, S1, Z_STONE, Z_CORNICE, holes, BRICK)
for h in (left_up, right_up, front, door):
    reveals(h, .16, BRICK)
# stone base, coursed blocks with tight joints
course = (Z_STONE - 0) / 3
for i in range(3):
    z0, z1 = i * course, (i + 1) * course
    x = S0 - random.random() * .6
    while x < S1:
        w = random.uniform(.8, 1.35)
        a, b = max(x, S0), min(x + w - .008, S1)
        x += w
        if b - a < .05:
            continue
        pieces = [(a, b, z0 + .004, z1 - .004)]
        if a < base_h[1] and b > base_h[0] and z0 < base_h[3] and z1 > base_h[2]:     # notch for the basement window
            pieces = [(a, min(b, base_h[0]), z0 + .004, z1 - .004), (max(a, base_h[1]), b, z0 + .004, z1 - .004),
                      (max(a, base_h[0]), min(b, base_h[1]), z0 + .004, min(z1, base_h[2]) - .004),
                      (max(a, base_h[0]), min(b, base_h[1]), max(z0, base_h[3]) + .004, z1 - .004)]
        for p0, p1, q0, q1 in pieces:
            if p1 - p0 > .03 and q1 - q0 > .03:
                box(p0, p1, q0, q1, -.05, .045, BASE, .012)
wall(S0, S1, 0, Z_STONE, [base_h], MORTAR, d=-.01, name="joints")
reveals(base_h, .18, BASE, d=.045)
box(S0, S1, Z_STONE - .06, Z_STONE, -.02, .085, BASE, .012)

# ---------------------------------------------------------------- stone lintels and sills
def dressing(h, sill=True):
    s0, s1, z0, z1 = h
    box(s0 - .13, s1 + .13, z1 + .005, z1 + .235, -.04, .035, LIMESTONE, .012)
    if sill:
        box(s0 - .12, s1 + .12, z0 - .135, z0, -.14, .085, LIMESTONE, .014)

for h in (left_up, right_up, front):
    dressing(h)
dressing(door, sill=False)

# ---------------------------------------------------------------- windows: frame, two sashes, glass, what's inside
def window(h, quad_key, inside, lit):
    s0, s1, z0, z1 = h
    f = .065
    for a, b, c, e in ((s0, s0 + f, z0, z1), (s1 - f, s1, z0, z1), (s0 + f, s1 - f, z1 - f, z1), (s0 + f, s1 - f, z0, z0 + f * .8)):
        box(a, b, c, e, -.17, -.055, FRAME, .007)
    zm = z0 + (z1 - z0) * .49
    for (a, b, c, e, d) in ((s0 + f, s1 - f, zm - .02, z1 - f, -.085), (s0 + f, s1 - f, z0 + f * .8, zm + .025, -.11)):
        r = .042
        for p, q, u, v in ((a, a + r, c, e), (b - r, b, c, e), (a + r, b - r, e - r, e), (a + r, b - r, c, c + r * 1.25)):
            box(p, q, u, v, d - .035, d, FRAME, .004)
        mesh_obj("pane", [P(a + r, c + r, d - .018), P(b - r, c + r, d - .018), P(b - r, e - r, d - .018), P(a + r, e - r, d - .018)],
                 [(0, 1, 2, 3)], GLASS)
    photo_plane(G[quad_key], s0, s1, z0, z1, -.2, inside)

window(left_up, "C0", photo_mat("in_dim", .55), False)
window(right_up, "C1", photo_mat("in_study", .98, (1.0, .97, .92)), True)
window(front, "gC", photo_mat("in_front", .95, (1.0, .97, .92)), True)

# ---------------------------------------------------------------- front door and transom
s0, s1, z0, z1 = door
j = .075
zt = z1 - (z1 - z0) * .215                   # transom bar
for a, b, c, e in ((s0, s0 + j, z0, z1), (s1 - j, s1, z0, z1), (s0 + j, s1 - j, z1 - j, z1), (s0 + j, s1 - j, zt - .05, zt + .05)):
    box(a, b, c, e, -.16, -.03, FRAME, .009)
box(s0 + j, s1 - j, zt - .065, zt - .045, -.16, -.012, FRAME, .005)
for a, b, c, e in ((s0 + j, s0 + j + .04, zt + .05, z1 - j), (s1 - j - .04, s1 - j, zt + .05, z1 - j),
                   (s0 + j, s1 - j, z1 - j - .04, z1 - j), (s0 + j, s1 - j, zt + .05, zt + .09)):
    box(a, b, c, e, -.15, -.09, DOOR, .004)
mesh_obj("transom", [P(s0 + j, zt, -.14), P(s1 - j, zt, -.14), P(s1 - j, z1, -.14), P(s0 + j, z1, -.14)],
         [(0, 1, 2, 3)], frosted("transom_glass", (.92, .33, .045), .66))
a, b, top = s0 + j + .006, s1 - j - .006, zt - .065
box(a, b, z0 + .02, top, -.16, -.11, DOOR, .004)
stile = .135
light = [a + stile, b - stile, z0 + (top - z0) * .47, top - .15]
mesh_obj("doorglass", [P(light[0], light[2], -.104), P(light[1], light[2], -.104), P(light[1], light[3], -.104), P(light[0], light[3], -.104)],
         [(0, 1, 2, 3)], frosted("door_glass", (.88, .33, .048), .56))

def moulding(r, d, w=.028):
    p, q, u, v = r
    for x0, x1, y0, y1 in ((p - w, p, u - w, v + w), (q, q + w, u - w, v + w), (p, q, v, v + w), (p, q, u - w, u)):
        box(x0, x1, y0, y1, d - .012, d + .022, DOOR, .011)

moulding(light, -.11)
mid = (a + b) / 2
for r in ([a + stile, mid - .045, z0 + .2, z0 + (top - z0) * .34], [mid + .045, b - stile, z0 + .2, z0 + (top - z0) * .34]):
    moulding(r, -.11)
    box(r[0] + .035, r[1] - .035, r[2] + .035, r[3] - .035, -.12, -.092, DOOR, .016)
zs = z0 + (top - z0) * .405
box(mid - .19, mid + .19, zs - .045, zs + .045, -.11, -.092, BRASS, .008)
box(mid - .15, mid + .15, zs - .012, zs + .012, -.095, -.088, IRON, .003)

def ball(s, z, d, r, mat):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=r)
    me = bpy.data.meshes.new("ball")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    o = link(bpy.data.objects.new("ball", me))
    o.location = P(s, z, d)
    return o

box(b - .1, b - .045, z0 + .9, z0 + 1.14, -.11, -.096, BRASS, .006)
ball(b - .072, z0 + .98, -.055, .036, BRASS)
ball(b - .072, z0 + 1.28, -.095, .028, BRASS)
box(s0, s1, z0 - .02, z0 + .035, -.16, .06, MARBLE, .008)                 # threshold

# ---------------------------------------------------------------- basement window with blinds and bars
s0, s1, z0, z1 = base_h
for a, b, c, e in ((s0, s0 + .05, z0, z1), (s1 - .05, s1, z0, z1), (s0, s1, z1 - .05, z1), (s0, s1, z0, z0 + .05),
                   ((s0 + s1) / 2 - .025, (s0 + s1) / 2 + .025, z0, z1)):
    box(a, b, c, e, -.16, -.07, FRAME, .006)
photo_plane([(1199, 1023), (1343, 1023), (1343, 1116), (1199, 1117)], s0, s1, z0, z1, -.19, photo_mat("in_base", .85), 2)
mesh_obj("bpane", [P(s0, z0, -.1), P(s1, z0, -.1), P(s1, z1, -.1), P(s0, z1, -.1)], [(0, 1, 2, 3)], GLASS)
n = 9
for i in range(1, n):
    x = s0 + (s1 - s0) * i / n
    tube([P(x, z0, -.015), P(x, z1, -.015)], .009, IRON, res=2)
for z in (z0 + .12, z1 - .12):
    tube([P(s0, z, -.015), P(s1, z, -.015)], .009, IRON, res=2)

# ---------------------------------------------------------------- marble stoop
RISERS = 7
rise = door[2] / RISERS
sa, sb = door[0] - .12, door[1] + .12
TREAD, LAND = .255, .34
for i in range(RISERS):
    top = door[2] - i * rise                  # step i, counted down from the threshold
    out = LAND + i * TREAD
    grow = .012 * i
    box(sa - grow, sb + grow, max(0, top - rise), top - .045, -.02, out, MARBLE, .01)
    box(sa - grow - .018, sb + grow + .018, top - .045, top, -.02, out + .028, MARBLE, .014)
foot = LAND + (RISERS - 1) * TREAD

# ---------------------------------------------------------------- wrought iron rails
def rail(s, lean):
    h = .9
    top_d, bot_d = .05, foot - .08
    z_top, z_bot = door[2] + h, rise + h - .06
    s_bot = s + lean
    def at(t, drop=0.0):
        return P(s + lean * t, z_top + (z_bot - z_top) * t - drop, top_d + .2 + (bot_d - top_d - .2) * t)
    hand = [P(s, z_top, top_d)] + [at(i / 10) for i in range(11)]
    curl = []
    end = at(1)
    for k in range(1, 15):
        t = k / 14 * math.pi * 1.6
        r = .085 * (1 - k / 22)
        curl.append(end + OUTN * (math.sin(t) * r) + Vector((0, 0, -(1 - math.cos(t)) * r)))
    tube(hand + curl, .022, IRON)
    tube([at(i / 10, h - .14) for i in range(11)], .012, IRON)
    nbar = 13
    for k in range(nbar + 1):
        t = k / nbar
        d = top_d + .2 + (bot_d - top_d - .2) * t
        step = min(RISERS - 1, max(0, int((d - LAND) / TREAD + 1)))
        floor = door[2] - step * rise
        p = at(t)
        q = Vector((p.x, p.y, floor))
        tube([q, p], .0105 if k not in (0, nbar) else .02, IRON, res=2)
        if k in (4, 9):                                   # a pair of scrolls
            c = p.lerp(q, .5)
            for sign in (1, -1):
                pts = []
                for j_ in range(22):
                    a_ = j_ / 21 * math.pi * 2.6
                    r = .085 * (1 - j_ / 27)
                    pts.append(c + Vector((0, 0, sign * (.09 - r * math.cos(a_)))) + OUTN * (sign * r * math.sin(a_) * .8))
                tube(pts, .008, IRON, res=2)
    ball(s, z_top, top_d, .035, IRON)

rail(sa + .05, -.07)
rail(sb - .05, .07)

# ---------------------------------------------------------------- bracketed cornice
def profile(s0, s1, pts, mat, name="profile"):
    """extrude a (depth, height) outline along the facade"""
    n = len(pts)
    verts = [P(s, z, d) for s in (s0, s1) for d, z in pts]
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    faces += [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    o = mesh_obj(name, verts, faces, mat)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    md = o.modifiers.new("b", "BEVEL")
    md.width = .007
    md.limit_method = "ANGLE"
    return o

zc, ht = Z_CORNICE, Z_TOP - Z_CORNICE
def Z(f):
    return zc + ht * f
profile(S0, S1, [(0, Z(-.02)), (.09, Z(-.02)), (.09, Z(.04)), (.06, Z(.09)), (.05, Z(.13)), (0, Z(.13))], CORNICE)   # bed mould
profile(S0, S1, [(0, Z(.13)), (.055, Z(.13)), (.055, Z(.6)), (0, Z(.6))], CORNICE)                                     # frieze
profile(S0, S1, [(0, Z(.6)), (.12, Z(.6)), (.14, Z(.65)), (.31, Z(.68)), (.31, Z(.8)), (.35, Z(.83)), (.36, Z(.89)),
                 (.40, Z(.93)), (.41, Z(.98)), (0, Z(.98))], CORNICE)                                                  # crown
box(S0, S1, Z(.98), Z(1.03), 0, .43, IRON, .006)
count = 6
brackets = [S0 + .14 + i * (S1 - S0 - .28) / (count - 1) for i in range(count)]
for x in brackets:                                                                   # scrolled modillions
    outline = [(0, Z(.04)), (.085, Z(.06)), (.11, Z(.12)), (.095, Z(.2)), (.07, Z(.27)), (.11, Z(.36)), (.19, Z(.44)),
               (.28, Z(.5)), (.31, Z(.56)), (.31, Z(.68)), (0, Z(.66))]
    profile(x - .065, x + .065, outline, CORNICE)
    profile(x - .03, x + .03, [(d + .018 if d else 0, z) for d, z in outline], CORNICE)
for a, b in zip(brackets, brackets[1:]):                                             # frieze panels and dentils
    p, q = a + .17, b - .17
    for x0, x1, y0, y1 in ((p, q, Z(.47), Z(.5)), (p, q, Z(.2), Z(.23)), (p, p + .03, Z(.23), Z(.47)), (q - .03, q, Z(.23), Z(.47))):
        box(x0, x1, y0, y1, .02, .085, CORNICE, .008)
x = S0 + .04
while x < S1 - .06:
    if all(abs(x + .025 - c) > .1 for c in brackets):
        box(x, x + .055, Z(.54), Z(.605), .03, .105, CORNICE, .005)
    x += .11
for x0, x1 in ((S0, S0 + .09), (S1 - .09, S1)):                                      # end blocks
    box(x0, x1, Z(-.05), Z(1.03), 0, .42, CORNICE, .012)

# ---------------------------------------------------------------- downpipe and porch lantern
px = S1 - .11
tube([P(px + .02, Z(.6), .22), P(px, Z(.0), .09), P(px, .62, .09), P(px + .03, .5, .1), P(px + .03, .2, .1), P(px + .07, .07, .2)], .048, PIPE)
z = Z_CORNICE - .4
while z > .5:
    box(px - .075, px + .075, z, z + .035, 0, .145, PIPE, .006)
    z -= 1.45

lx, lz = (door[1] + front[0]) / 2, door[2] + 1.78
box(lx - .07, lx + .07, lz - .02, lz + .2, 0, .025, IRON, .006)
tube([P(lx, lz + .13, .02), P(lx, lz + .26, .09), P(lx, lz + .24, .17)], .012, IRON)
lglass = frosted("lantern_glass", (1.0, .58, .2), 7.0)

def frustum(s, d, z0, z1, r0, r1, mat, sides=6, name="frustum"):
    verts = []
    for r, z in ((r0, z0), (r1, z1)):
        for k in range(sides):
            a = 2 * math.pi * (k + .5) / sides
            verts.append(P(s + r * math.cos(a), z, d + r * math.sin(a)))
    faces = [(k, (k + 1) % sides, sides + (k + 1) % sides, sides + k) for k in range(sides)]
    faces += [tuple(range(sides))[::-1], tuple(range(sides, 2 * sides))]
    mesh_obj(name, verts, faces, mat)
    return verts

body = frustum(lx, .19, lz - .07, lz + .17, .07, .115, lglass)
for k in range(6):
    tube([body[k], body[6 + k]], .008, IRON, res=2)
tube(body[:6] + body[:1], .01, IRON, res=2)
tube(body[6:] + body[6:7], .012, IRON, res=2)
frustum(lx, .19, lz + .17, lz + .2, .15, .14, IRON)
frustum(lx, .19, lz + .2, lz + .29, .13, .035, IRON)
ball(lx, lz + .31, .19, .024, IRON)
frustum(lx, .19, lz - .12, lz - .07, .025, .075, IRON)
ball(lx, lz - .135, .19, .02, IRON)

# ---------------------------------------------------------------- what the street throws back, and light
def light(kind, loc, energy, color, size=0.0, target=None):
    d = bpy.data.lights.new(kind, kind)
    d.energy, d.color = energy, color
    if kind == "AREA":
        d.size = size
    else:
        d.shadow_soft_size = size
    o = link(bpy.data.objects.new(kind, d))
    o.location = loc
    if target:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o

mid_s = (S0 + S1) / 2
light("POINT", P(lx, lz + .04, .3), 90, (1.0, .46, .12), .04)
light("AREA", P(S1 + 9.0, 7.2, 4.5), 520, (1.0, .55, .18), .35, P(mid_s, 2.0, 0))     # sodium streetlamp, up the block
light("AREA", P(mid_s - 4.0, 9.0, 9.0), 70, (.70, .88, 1.0), 4.0, P(mid_s, 4.0, 0)) # soft skylight
light("AREA", P(mid_s, .15, 4.0), 30, (1.0, .74, .44), 3.0, P(mid_s, 3.0, 0))         # bounce off the pavement
for h, e in ((right_up, 7), (front, 11), (door, 5), (base_h, 4)):                    # spill from lit openings
    light("AREA", P((h[0] + h[1]) / 2, (h[2] + h[3]) / 2, .08), e, (1.0, .58, .24), .7, P((h[0] + h[1]) / 2, (h[2] + h[3]) / 2 - .5, 1.0))
# pavement: catches shadows and gives the steps something to bounce off
ground = mesh_obj("ground", [P(S0 - 3, 0, -.05), P(S1 + 3, 0, -.05), P(S1 + 3, 0, 9), P(S0 - 3, 0, 9)], [(0, 1, 2, 3)], BASE)
ground.visible_camera = False

world = bpy.data.worlds.new("w")
sc.world = world
world.use_nodes = True
wt = world.node_tree
env = wt.nodes.new("ShaderNodeTexEnvironment")
env.image = bpy.data.images.load(ROOT + "blender/assets/hdri/qwantani_dusk_2_puresky_2k.hdr")
tc, mp = wt.nodes.new("ShaderNodeTexCoord"), wt.nodes.new("ShaderNodeMapping")
mp.inputs["Rotation"].default_value = (0, 0, math.radians(60))
wt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
wt.links.new(mp.outputs[0], env.inputs["Vector"])
tint = wt.nodes.new("ShaderNodeMix")
tint.data_type, tint.blend_type = "RGBA", "MULTIPLY"
tint.inputs[0].default_value = 1.0
tint.inputs[7].default_value = (.70, .90, 1.0, 1)
wt.links.new(env.outputs[0], tint.inputs[6])
bg = wt.nodes["Background"]
wt.links.new(tint.outputs[2], bg.inputs["Color"])
bg.inputs["Strength"].default_value = .30

# ---------------------------------------------------------------- render
cam = bpy.data.cameras.new("c")
cam.lens = 36 * F / W
cam.sensor_width = 36
cam.shift_y = (HOR - H / 2) / W
cam.dof.use_dof = False
co = link(bpy.data.objects.new("c", cam))
co.location = (0, 0, CAMH)
co.rotation_euler = (math.radians(90), 0, 0)
sc.camera = co

sc.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "METAL"
prefs.get_devices()
for dev in prefs.devices:
    dev.use = True
sc.cycles.device = "GPU"
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = int(W * SCALE), int(H * SCALE)
sc.render.film_transparent = True
BOX = (860, 0, 1440, 1220)
sc.render.use_border = True
sc.render.use_crop_to_border = True
sc.render.border_min_x, sc.render.border_max_x = BOX[0] / W, BOX[2] / W
sc.render.border_min_y, sc.render.border_max_y = 1 - BOX[3] / H, 1 - BOX[1] / H
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "None"
sc.view_settings.exposure = .42
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("DONE", OUT, "openings", [[round(x, 2) for x in h] for h in holes], "cornice", round(Z_CORNICE, 2), round(Z_TOP, 2))
