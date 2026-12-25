"""The small things, exec'd by block.py after the houses are built and before the bricks are meshed.
Everything here is a separate asset: curtains, blinds, a cat, hardware, roof clutter, services, pavement wear."""
from mathutils import Vector, noise as mnoise

def plain(name, color, rough=.7, metal=0.0, emit=0.0, speck=.3):
    m, nt, b = new_mat(name)
    pos = position(nt)
    col = mix(nt, color, tuple(c * .6 for c in color), ramp(nt, noise(nt, pos, 18, 5), [(.45, 0), (.65, speck * 2)]))
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        nt.links.new(col, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    bump(nt, b, noise(nt, pos, 90, 3), .25, .003)
    occlude(m, .08, .45)
    return m

LINEN = plain("linen", (.42, .39, .32), .9)
LACE = plain("lace", (.55, .53, .47), .95, emit=.04)
ROSE = plain("drape_red", (.11, .028, .022), .85)
SAGE = plain("drape_sage", (.075, .10, .065), .85)
def lit_cloth():
    """lamp behind thin cloth: brighter low and near the lamp, darker down each fold"""
    m, nt, b = new_mat("lit_curtain")
    pos = position(nt)
    along = node(nt, "ShaderNodeVectorMath", operation="DOT_PRODUCT")
    along.inputs[1].default_value = AXIS
    nt.links.new(pos, along.inputs[0])
    comb = node(nt, "ShaderNodeCombineXYZ")
    nt.links.new(along.outputs["Value"], comb.inputs["X"])
    folds = ramp(nt, noise(nt, comb.outputs[0], 16, 1), [(.36, .22), (.64, 1.0)])
    glow = ramp(nt, noise(nt, pos, 1.7, 2), [(.35, (.20, .075, .018)), (.68, (.85, .46, .16))])
    col = mix(nt, glow, folds, 1.0, "MULTIPLY")
    nt.links.new(col, b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = .55
    b.inputs["Base Color"].default_value = (.05, .03, .015, 1)
    return m

WARMCLOTH = lit_cloth()
SLAT = plain("slat", (.34, .33, .29), .5)
TERRA = plain("terracotta", (.24, .085, .042), .8)
LEAFG = plain("evergreen", (.018, .050, .022), .65)
STEM = plain("dry_stem", (.13, .075, .035), .9)
FUR = plain("fur", (.010, .008, .007), .92)
FUR2 = plain("fur_bib", (.35, .32, .27), .95)
EYE = plain("cat_eye", (.45, .30, .03), .2, emit=.6)
CABLE = plain("cable", (.012, .012, .012), .55)
DISH = plain("dish", (.30, .30, .29), .42, .35)
GUM = plain("gum", (.030, .027, .025), .6)
CRACK = plain("crack", (.022, .018, .014), .95)
CAST_IRON = paint("cast_iron", (.045, .035, .026), .55, .5, .6)
POT = plain("chimney_pot", (.19, .075, .040), .8)

def poly(pts, mat, name="poly", smooth=False):
    return mesh_obj(name, [P(*p) for p in pts], [tuple(range(len(pts)))], mat, smooth=smooth)

# ---------------------------------------------------------------- cloth, blinds
def curtain(s0, s1, z0, z1, mat, gather=0.0, d=-.165, folds=7, side=1, phase=0.0):
    """a hanging panel with real folds; gather pulls the hem toward `side` like a tie-back"""
    nx, nz = 36, 26
    verts, faces = [], []
    for j in range(nz + 1):
        t = j / nz
        z = z1 + (z0 - z1) * t
        pinch = gather * math.sin(min(1.0, t / .72) * math.pi / 2) ** 2
        for i in range(nx + 1):
            u = i / nx
            x = s0 + (s1 - s0) * u
            x = x + (s0 - x) * pinch if side < 0 else x + (s1 - x) * pinch
            fold = math.sin(u * folds * 2 * math.pi + phase + 1.3 * math.sin(u * 9)) * (.011 + .007 * t)
            fold += .004 * mnoise.noise(Vector((u * 9, t * 5, phase)))
            verts.append(P(x, z + (.008 * math.sin(u * folds * 2 * math.pi) if j == nz else 0), d + fold))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    return mesh_obj("curtain", verts, faces, mat, smooth=True)

def blinds(s0, s1, z0, z1, drop, tilt=.55, d=-.16):
    z = z1 - .03
    stop = z1 - (z1 - z0) * drop
    while z > stop:
        dz, dd = .019 * math.sin(tilt), .019 * math.cos(tilt)
        sag = rnd(-.003, .003)
        poly([(s0, z - dz + sag, d + dd), (s1, z - dz - sag, d + dd), (s1, z + dz - sag, d - dd), (s0, z + dz + sag, d - dd)], SLAT, "slat")
        z -= .042
    box(s0, s1, stop - .025, stop, d - .02, d + .02, SLAT, .006)
    for x in (s0 + (s1 - s0) * .18, s0 + (s1 - s0) * .82):
        tube([P(x, z1, d + .022), P(x, stop, d + .022)], .0022, LINEN, res=1)
    tube([P(s1 - .07, z1, d + .03), P(s1 - .065, stop - rnd(.12, .35), d + .03)], .0025, LINEN, res=1)

def shade(s0, s1, z0, z1, drop, mat, d=-.155):
    low = z1 - (z1 - z0) * drop
    poly([(s0, low, d), (s1, low, d), (s1, z1, d), (s0, z1, d)], mat, "shade")
    box(s0, s1, low - .02, low, d - .012, d + .012, mat, .006)
    tube([P((s0 + s1) / 2, low - .02, d), P((s0 + s1) / 2, low - .09, d)], .002, LINEN, res=1)
    ring((s0 + s1) / 2, low - .108, d, .016, .016, .003, BRASS, n=16)

# what each window wears; C1 and gC keep their photographed rooms
DRESS = {"A0": "lace", "A1": "lit", "B0": "shade", "B1": "drapes_sage", "C0": "lace", "D0": "blinds", "D1": "drapes_red",
         "E0": "lace", "E1": "shade", "F0": "blinds", "F1": "lace", "G0": "shade", "G1": "blinds", "H0": "lace", "H1": "shade",
         "gA": "blinds", "gB": "drapes_red", "gD": "lace", "gE": "blinds", "gF": "drapes_sage", "gG0": "lace", "gG1": "shade", "gH": "blinds"}
random.seed(41)
for key, kind in DRESS.items():
    s0, s1, z0, z1 = opening(key)
    a, b, c, e = s0 + .07, s1 - .07, z0 + .06, z1 - .07
    w = b - a
    if kind == "lace":
        curtain(a, a + w * .56, c, e, LACE, .42, folds=5, side=-1, phase=rnd(0, 6))
        curtain(b - w * .56, b, c, e, LACE, .42, folds=5, side=1, phase=rnd(0, 6))
    elif kind.startswith("drapes"):
        m = ROSE if kind.endswith("red") else SAGE
        curtain(a, a + w * .36, c, e, m, .3, d=-.155, folds=3, side=-1, phase=rnd(0, 6))
        curtain(b - w * .36, b, c, e, m, .3, d=-.155, folds=3, side=1, phase=rnd(0, 6))
        tube([P(a - .02, e - .01, -.14), P(b + .02, e - .01, -.14)], .012, BRASS, res=2)
    elif kind == "blinds":
        blinds(a, b, c, e, rnd(.35, .92), rnd(.3, .8))
    elif kind == "shade":
        shade(a, b, c, e, rnd(.25, .6), LINEN)
    elif kind == "lit":
        curtain(a, a + w * .58, c, e, WARMCLOTH, .04, folds=5, side=-1, phase=1.0)
        curtain(b - w * .55, b, c, e, WARMCLOTH, .02, d=-.172, folds=5, side=1, phase=4.0)

# ---------------------------------------------------------------- the cat in our front window
def blob(s, z, d, rs, rz, rd, mat, lean=0.0):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=16, radius=1.0)
    me = bpy.data.meshes.new("blob")
    for v in bm.verts:
        x, y, zz = v.co
        v.co = P(s + x * rs + zz * rz * lean, z + zz * rz, d + y * rd) - Vector()
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return link(bpy.data.objects.new("blob", me))

def cat(s, z, d):
    parts = [blob(s, z + .085, d, .105, .10, .06, FUR), blob(s + .03, z + .17, d, .072, .12, .05, FUR, .25),
             blob(s + .062, z + .30, d, .063, .056, .05, FUR)]
    for dx, lean in ((-.038, -.5), (.040, .45)):
        tip = (s + .062 + dx + lean * .018, z + .385, d)
        poly([(s + .062 + dx - .022, z + .332, d), (s + .062 + dx + .022, z + .336, d), tip], FUR, "ear")
    for dx in (.062, .11):
        tube([P(s + dx, z + .17, d + .035), P(s + dx + .004, z + .015, d + .045)], .019, FUR, res=4)
        blob(s + dx + .012, z + .014, d + .05, .024, .015, .022, FUR)
    blob(s + .078, z + .19, d + .045, .026, .05, .012, FUR2)
    for dx in (.042, .082):
        blob(s + dx, z + .308, d + .05, .009, .007, .004, EYE)
    tail = [P(s - .08, z + .04, d), P(s - .15, z + .015, d + .03), P(s - .185, z + .02, d + .07), P(s - .17, z - .05, d + .1),
            P(s - .15, z - .12, d + .1), P(s - .158, z - .17, d + .1), P(s - .185, z - .19, d + .1)]
    tube(tail, .018, FUR, res=4)
    for dx, dz in ((.01, .0), (.012, -.012)):
        tube([P(s + .095, z + .29 + dz, d + .048), P(s + .15, z + .292 + dz * 3, d + .05)], .0009, FUR2, res=1)
        tube([P(s + .03, z + .29 + dz, d + .048), P(s - .025, z + .292 + dz * 3, d + .05)], .0009, FUR2, res=1)
    return parts

front_ = opening("gC")
cat(front_[0] + .34, front_[2] + .02, -.135)

# ---------------------------------------------------------------- door hardware, numbers, mailboxes
def numbers(text, s, z, d, size, mat):
    cu = bpy.data.curves.new("num", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude = text, size, "CENTER", "CENTER", .004
    cu.materials.append(mat)
    o = link(bpy.data.objects.new("num", cu))
    o.location = P(s, z, d)
    o.rotation_euler = (math.radians(90), 0, math.atan2(AXIS.y, AXIS.x))
    return o

# ---- house numbers: each front bought its own, decades apart
GILT = plain("gilt", (.75, .55, .18), .3, 1.0, emit=.07, speck=.35)
SHADOW = plain("num_black", (.006, .005, .004), .4)
CHROME = plain("chrome", (.42, .46, .50), .18, .9, speck=.12)
CREAM = plain("bakelite", (.78, .63, .26), .35, emit=.05, speck=.1)
BRONZE = plain("bronze", (.050, .032, .018), .5, .5)
BRASSY = plain("brass_num", (.72, .48, .14), .32, 1.0, emit=.04)
ENAMEL = plain("enamel", (.72, .70, .62), .15, speck=.08)
COBALT = plain("cobalt", (.012, .030, .16), .2)
FOIL = plain("foil", (.80, .62, .22), .22, 1.0, emit=.08)
SERIF = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Georgia Bold.ttf")
SLAB = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Rockwell.ttc") if __import__("os").path.exists("/System/Library/Fonts/Supplemental/Rockwell.ttc") else SERIF

def lettering(text, s, z, d, size, mat, font=SERIF, offset=0.0):
    o = numbers(text, s, z, d, size, mat)
    o.data.font, o.data.offset = font, offset
    return o

def plate_shape(s, z, outline, d, depth, mat):
    n = len(outline)
    verts = [P(s + x, z + y, dd) for dd in (d, d + depth) for x, y in outline]
    faces = [tuple(range(n, 2 * n)), tuple(range(n))[::-1]] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    mesh_obj("plate", verts, faces, mat)
    tube([P(s + x, z + y, d + depth) for x, y in outline + outline[:1]], .007, mat, res=2)

STROKES = {"0": [(0, .2), (0, .8), (.25, 1), (.75, 1), (1, .8), (1, .2), (.75, 0), (.25, 0), (0, .2)],
           "1": [(.2, .78), (.6, 1), (.6, 0)],
           "2": [(0, .8), (.25, 1), (.75, 1), (1, .8), (1, .62), (0, 0), (1, 0)],
           "3": [(0, .95), (.7, 1), (.95, .8), (.7, .55), (.35, .5), (.7, .48), (1, .22), (.72, 0), (0, .05)],
           "5": [(.95, 1), (.1, 1), (.05, .55), (.7, .58), (1, .35), (.95, .15), (.7, 0), (0, .05)],
           "7": [(0, 1), (1, 1), (.35, 0)],
           "9": [(1, .65), (.75, .45), (.25, .45), (0, .65), (0, .82), (.25, 1), (.75, 1), (1, .8), (1, .2), (.7, 0), (.1, .03)]}

def studded(text, s, z):
    """the scalloped mirror plate with reflector-button numerals"""
    w, h = .36, .15
    top = [(-w, h * .95), (-w * .8, h * .72), (-w * .5, h * 1.08), (0, h * .86), (w * .5, h * 1.08), (w * .8, h * .72), (w, h * .95)]
    outline = [(-w, -h * .95), (-w * .8, -h * .72), (-w * .5, -h * 1.08), (0, -h * .86), (w * .5, -h * 1.08), (w * .8, -h * .72), (w, -h * .95), (w * .86, 0)]
    outline += top[::-1] + [(-w * .86, 0)]
    plate_shape(s, z, outline, .012, .016, CHROME)
    gw, gh, step = .085, .165, .135
    for i, ch in enumerate(text):
        x0 = s - step * 1.5 + i * step - gw / 2
        pts = [(x0 + px * gw, z - gh / 2 + py * gh) for px, py in STROKES[ch]]
        tube([P(a, b, .044) for a, b in pts], .019, CREAM, res=3)
        left = 0.0
        for (a, b), (c, e) in zip(pts, pts[1:]):
            seg = math.hypot(c - a, e - b)
            while left < seg:
                k = left / seg
                ball(a + (c - a) * k, b + (e - b) * k, .062, .0095, SHADOW, 8)
                left += .037
            left -= seg
    for x in (-w * .9, w * .9):
        ball(s + x, z, .03, .011, IRON, 8)

def arched(text, s, z):
    w, h = .34, .13
    outline = [(-w, -h), (w, -h), (w, h * .7), (w * .52, h * .7)]
    outline += [(w * .52 * math.cos(a), h * .7 + .085 * math.sin(a)) for a in [math.pi * k / 14 for k in range(1, 14)]]
    outline += [(-w * .52, h * .7), (-w, h * .7)]
    plate_shape(s, z, outline, .012, .018, BRONZE)
    inner = [(x * .92, y * .86 + .004) for x, y in outline]
    tube([P(s + x, z + y, .034) for x, y in inner + inner[:1]], .0085, BRASSY, res=2)
    lettering(text, s, z + .004, .036, .2, BRASSY)
    for x in (-w * .83, w * .83):
        ball(s + x, z, .036, .012, BRASSY, 8)

def tiles(text, s, z):
    for i, ch in enumerate(text):
        x = s - .2025 + i * .135
        box(x - .064, x + .064, z - .085, z + .085, .008, .026, ENAMEL, .012)
        for dz in (-.064, .064):
            box(x - .05, x + .05, z + dz - .005, z + dz + .005, .026, .029, COBALT, .001)
        lettering(ch, x, z, .03, .135, COBALT, SLAB)

def iron_stack(text, s, z):
    for i, ch in enumerate(text):
        lettering(ch, s, z + .28 - i * .185, .03, .2, IRON if i < 0 else SHADOW, SLAB, .004)
        for dz in (.05, -.05):
            ball(s, z + .28 - i * .185 + dz, .036, .006, CHROME, 8)

def beside(key, half):
    """a clear bit of brick next to the door"""
    d_, (ur, *_r) = opening("d" + key), HOUSES[key]
    S0, S1 = sz(max(0, ur[0]), 600)[0], sz(ur[1], 600)[0]
    glass = [opening(k) for k in G if k.startswith("g" + key)]
    def room(x):
        gaps = [x - half - S0, S1 - (x + half), max(d_[0] - (x + half), (x - half) - d_[1])]
        gaps += [max(g[0] - (x + half), (x - half) - g[1]) for g in glass]
        return min(gaps)
    return max((d_[1] + half + .08, d_[0] - half - .08), key=room)

STYLE = {"A": "foil", "B": "studded", "C": "gilt", "D": "tiles", "E": "arched", "F": "studded", "G": "iron", "H": "foil"}
for i, key in enumerate("ABCDEFGH"):
    s0, s1, z0, z1 = opening("d" + key)
    zt = z1 - (z1 - z0) * .215
    text, mid, zn, style = str(2207 + 2 * i), (s0 + s1) / 2, (zt + z1) / 2 - .02, STYLE[key]
    if style == "gilt":                                                     # gold leaf, black drop shadow
        lettering(text, mid + .006, zn - .006, -.11, .29, SHADOW, offset=.014)
        lettering(text, mid, zn, -.098, .29, GILT, offset=.002)
    elif style == "foil":                                                   # hardware-store stickers, not quite level
        for k, ch in enumerate(text):
            x, dz = mid - .24 + k * .16, rnd(-.016, .016)
            box(x - .072, x + .072, zn - .125 + dz, zn + .125 + dz, -.116, -.108, SHADOW, .002)
            lettering(ch, x, zn + dz, -.103, .23, FOIL, SLAB)
    elif style == "studded":
        studded(text, beside(key, .37), z0 + 1.98)
    elif style == "arched":
        arched(text, beside(key, .35), z0 + 1.98)
    elif style == "tiles":
        tiles(text, beside(key, .30), z0 + 1.92)
    else:
        iron_stack(text, beside(key, .09), z0 + 1.75)
    for z in (z0 + .35, z0 + 1.25, zt - .3):                                        # hinges
        box(s0 + .068, s0 + .09, z - .06, z + .06, -.11, -.095, BRASS, .003)
    box(s0 - .02, s1 + .02, z0 - .075, z0 - .03, -.05, .115, LIMESTONE, .008)        # sill nosing
    if key in "BDF":                                                                 # ring knockers
        mid = (s0 + s1) / 2
        zk = z0 + (zt - z0) * (.53 if key == "B" else .5)
        ball(mid, zk + .045, -.088, .022, BRASS)
        ring(mid, zk, -.082, .042, .048, .008, BRASS)
    if key in "ACEF":                                                                # wall mailbox and bell
        x = s1 + .2 if key != "C" else s0 - .2
        box(x - .075, x + .075, z0 + 1.05, z0 + 1.36, 0, .085, CAST_IRON, .012)
        box(x - .085, x + .085, z0 + 1.34, z0 + 1.385, 0, .1, CAST_IRON, .016)
        box(x - .045, x + .045, z0 + 1.26, z0 + 1.28, .084, .092, BRASS, .002)
        box(x - .025, x + .025, z0 + 1.5, z0 + 1.6, 0, .022, BRASS, .006)
        ball(x, z0 + 1.55, .026, .011, IRON, 8)

# ---------------------------------------------------------------- tie-rod stars, vents, hose taps
def star(s, z, r=.105):
    for k in range(5):
        a = math.pi / 2 + k * 2 * math.pi / 5
        tip = (s + r * math.cos(a), z + r * math.sin(a), .016)
        l = (s + r * .4 * math.cos(a + .63), z + r * .4 * math.sin(a + .63), .016)
        rr = (s + r * .4 * math.cos(a - .63), z + r * .4 * math.sin(a - .63), .016)
        poly([(s, z, .042), rr, tip], CAST_IRON, "star")
        poly([(s, z, .042), tip, l], CAST_IRON, "star")
    ball(s, z, .044, .018, CAST_IRON, 8)

for key, (ur, *_rest) in HOUSES.items():
    S0, S1 = sz(ur[0], 600)[0], sz(ur[1], 600)[0]
    d = opening("d" + key)
    up = opening(key + "0")
    zf = (d[3] + up[2]) / 2 + .1
    if key in "ABDG":
        for x in (S0 + .3, (S0 + S1) / 2, S1 - .3):
            star(x, zf)
    random.seed(ord(key) * 7)
    gx = S1 - rnd(.22, .4)                                                           # louvred wall vent
    box(gx - .11, gx + .11, d[2] + .12, d[2] + .3, -.01, .022, TIN, .008)
    for i in range(5):
        box(gx - .09, gx + .09, d[2] + .145 + i * .03, d[2] + .158 + i * .03, .02, .03, CAST_IRON, .001)
    hx = S0 + rnd(.2, .5)                                                            # hose tap
    tube([P(hx, d[2] - .42, .02), P(hx, d[2] - .42, .12), P(hx, d[2] - .49, .14)], .014, BRASS, res=3)
    ring(hx, d[2] - .385, .12, .028, .028, .006, CAST_IRON, n=16)

# ---------------------------------------------------------------- cable runs, as every Philly front has
def drape_line(a, b, d, sag, radius=.008):
    pts = []
    for i in range(21):
        t = i / 20
        pts.append(P(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * math.sin(math.pi * t), d))
    tube(pts, radius, CABLE, res=2)

random.seed(9)
L, R = sz(5, 600)[0], sz(2400, 600)[0]
x, zc_ = L, 5.45
while x < R - 1:
    nx_ = min(R, x + rnd(1.1, 2.2))
    nz_ = 5.45 + rnd(-.09, .09)
    drape_line((x, zc_), (nx_, nz_), .03, rnd(.01, .07))
    if random.random() < .5:
        drape_line((x, zc_ - .03), (nx_, nz_ - .03), .034, rnd(.04, .12), .006)
    box(nx_ - .025, nx_ + .025, nz_ - .03, nz_ + .03, 0, .045, CAST_IRON, .006)
    x, zc_ = nx_, nz_
for u in (430, 1555, 2040):                                                          # drops into the houses
    s = sz(u, 600)[0]
    drape_line((s, 5.42), (s + .06, 2.9), .028, .0, .007)
    box(s - .02, s + .14, 2.68, 2.92, 0, .06, TIN, .012)

# ---------------------------------------------------------------- roofline: chimney pots, vents, antenna, dish
def post_(s, z0, z1, d, r, mat):
    tube([P(s, z0, d), P(s, z1, d)], r, mat, res=4)

def roof_z(key):
    return Z_EAVE

random.seed(23)
for key, u, n in (("B", 800, 2), ("D", 1700, 2), ("E", 1790, 1), ("F", 2130, 1), ("A", 250, 1)):
    s, top = sz(u, 600)[0], roof_z(key)
    for i in range(10):
        for j in range(3):
            bricks.chamfered(s - .34 + j * .23 + (i % 2) * .05, s - .34 + j * .23 + .215 + (i % 2) * .05, top + i * .07, top + i * .07 + .06,
                             -.75, -.40, .006, [c * rnd(.55, .95) for c in (.17, .06, .035)])
    box(s - .39, s + .39, top + .7, top + .77, -.80, -.35, BASE, .012)
    for k in range(n):
        x = s - .15 + k * .3 if n > 1 else s
        post_(x, top + .76, top + 1.02, -.57, .07, POT)
        post_(x, top + 1.0, top + 1.04, -.57, .085, POT)
for u, key, h in ((560, "B", .5), (1010, "C", .34), (1620, "D", .42), (2270, "G", .3)):
    s, top = sz(u, 600)[0], roof_z(key)
    post_(s, top - .1, top + h, -.3, .035, TIN)
    post_(s, top + h, top + h + .04, -.3, .055, TIN)
s, top = sz(640, 600)[0], roof_z("B")                                                 # old TV aerial
post_(s, top, top + 1.35, -.45, .016, TIN)
for i, half in enumerate((.42, .36, .3, .24, .18)):
    z = top + 1.32 - i * .13
    tube([P(s - half, z, -.45), P(s + half, z, -.45)], .008, TIN, res=2)
tube([P(s, top + .2, -.45), P(s + .5, top, -.1)], .006, CABLE, res=1)

def dish(s, z, d, r):
    rings, seg = 6, 28
    verts, faces = [], []
    for i in range(rings + 1):
        rr = r * i / rings
        for k in range(seg):
            a = k / seg * 2 * math.pi
            verts.append(P(s + rr * math.cos(a), z + rr * math.sin(a) * .92 + .0, d + .12 * (rr / r) ** 2 + rr * math.sin(a) * -.25))
    for i in range(rings):
        for k in range(seg):
            a, b = i * seg + k, i * seg + (k + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    mesh_obj("dish", verts, faces, DISH, smooth=True)
    tube(verts[-seg:] + verts[-seg:][:1], .01, DISH, res=2)
    tube([P(s, z - r * .9, d + .12), P(s + .05, z - .05, d + .42)], .012, DISH, res=2)
    blob(s + .05, z - .03, d + .43, .045, .045, .045, CAST_IRON)
    tube([P(s, z, d), P(s, z - .18, d - .12), P(s, z - .3, .0)], .022, CAST_IRON, res=3)

dish(sz(1760, 600)[0], 7.2, .16, .24)

# ---------------------------------------------------------------- on the steps: scrapers, pots, winter shrubs
def pot(s, z, d, r, h):
    seg = 18
    rows = ((0, .68), (.82, .92), (.82, 1.05), (1.0, 1.05), (1.0, .9))
    verts = [P(s + r * w * math.cos(k / seg * 2 * math.pi), z + h * t, d + r * w * math.sin(k / seg * 2 * math.pi)) for t, w in rows for k in range(seg)]
    faces = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(len(rows) - 1) for k in range(seg)]
    mesh_obj("pot", verts, faces, TERRA)

def foliage(s, z, d, rs, rz, n, mat, size):
    verts, faces = [], []
    for _ in range(n):
        while True:
            x, y, zz = rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)
            if x * x + y * y + zz * zz <= 1:
                break
        c = P(s + x * rs * (1 - .35 * max(0, zz)), z + zz * rz, d + y * rs)
        u = Vector((rnd(-1, 1), rnd(-1, 1), rnd(-1, 1))).normalized()
        v = u.orthogonal().normalized()
        k = len(verts)
        verts += [c + u * size, c + v * size * .45, c - u * size, c - v * size * .45]
        faces.append((k, k + 1, k + 2, k + 3))
    mesh_obj("foliage", verts, faces, mat)

def step_top(key, i):
    d = opening("d" + key)
    risers = max(3, round(d[2] / .2))
    return d[2] - i * d[2] / risers, .30 + i * .232

random.seed(57)
for key, side, i, kind in (("B", 1, 6, "shrub"), ("C", -1, 7, "dry"), ("D", 1, 5, "dry"), ("E", -1, 4, "shrub"), ("A", 1, 8, "dry")):
    d = opening("d" + key)
    z, out = step_top(key, i)
    x = d[0] + .06 if side < 0 else d[1] - .06
    pot(x, z, out - .1, .10, .18)
    if kind == "shrub":
        foliage(x, z + .40, out - .1, .13, .24, 900, LEAFG, .022)
    else:
        for _ in range(34):
            tip = P(x + rnd(-.16, .16), z + .18 + rnd(.14, .42), out - .1 + rnd(-.1, .1))
            tube([P(x + rnd(-.04, .04), z + .16, out - .1), tip], .0032, STEM, res=1)
        foliage(x, z + .46, out - .1, .15, .08, 130, STEM, .014)
for key in "ACDFG":                                                                  # boot scrapers
    d = opening("d" + key)
    x, out = d[1] + .2, .42
    for dx in (-.09, .09):
        tube([P(x + dx, 0, out), P(x + dx, .15, out)], .013, CAST_IRON, res=2)
        ball(x + dx, .165, out, .022, CAST_IRON, 8)
    box(x - .09, x + .09, .07, .095, out - .008, out + .008, CAST_IRON, .002)

# ---------------------------------------------------------------- the pavement: cracks, gum, covers, grit, gutter
def flat(s, d, z):
    return (s, z, d)

random.seed(77)
for _ in range(22):                                                                  # hairline cracks
    s = rnd(s_left, s_right)
    d = rnd(.12, .9) * curb_d(s)
    ang = rnd(0, 6.3)
    pts = [P(s, .0052, d)]
    for _ in range(int(rnd(5, 16))):
        ang += rnd(-.7, .7)
        s += math.cos(ang) * .09
        d += math.sin(ang) * .09
        pts.append(P(s, .0052, d))
    tube(pts, rnd(.0012, .0022), CRACK, res=1)
for _ in range(340):                                                                 # flattened gum
    s = rnd(s_left, s_right)
    d = rnd(.2, .95) * curb_d(s)
    r = rnd(.012, .028)
    poly([(s + r * math.cos(k / 8 * 6.283), .0078, d + r * .8 * math.sin(k / 8 * 6.283)) for k in range(8)], GUM, "gum")

def cover(s, d, r, square=False):
    if square:
        box(s - r, s + r, .004, .016, d - r, d + r, CAST_IRON, .004)
        for i in range(-3, 4):
            box(s + i * r * .26 - .008, s + i * r * .26 + .008, .016, .021, d - r * .82, d + r * .82, CAST_IRON, .002)
        return
    n = 36
    poly([(s + r * math.cos(k / n * 6.283), .012, d + r * math.sin(k / n * 6.283)) for k in range(n)], CAST_IRON, "cover")
    for rr in (r, r * .68, r * .3):
        tube([P(s + rr * math.cos(k / n * 6.283), .014, d + rr * math.sin(k / n * 6.283)) for k in range(n + 1)], .008, CAST_IRON, res=2)
    for k in range(12):
        a = k / 12 * 6.283
        tube([P(s + r * .32 * math.cos(a), .014, d + r * .32 * math.sin(a)), P(s + r * .66 * math.cos(a), .014, d + r * .66 * math.sin(a))], .006, CAST_IRON, res=1)

for u, f, r, sq in ((420, .55, .2, False), (1360, .72, .12, False), (1560, .35, .17, True), (2080, .6, .1, False), (760, .84, .13, True)):
    s = sz(u, 600)[0]
    cover(s, curb_d(s) * f, r, sq)

GRIT = [plain("grit%d" % i, c, .95) for i, c in enumerate(((.05, .04, .028), (.12, .10, .07), (.02, .017, .014)))]
for i in range(2600):                                                                # grit where a broom misses
    s = rnd(s_left, s_right)
    d = random.random() ** 4 * .7 if i % 2 else curb_d(s) - random.random() ** 3 * .35
    r = rnd(.004, .013)
    poly([(s - r, .008, d), (s, .008 + r * .5, d + r), (s + r, .008, d)], GRIT[i % 3], "grit")

x = s_left                                                                           # dark gutter line under the curb
while x < s_right:
    w = min(1.4, s_right - x)
    pts = [(x, curb_d(x) * 1.036), (x + w, curb_d(x + w) * 1.036), (x + w, curb_d(x + w) * 1.075), (x, curb_d(x) * 1.075)]
    poly([(s, .003, d) for s, d in pts], CRACK, "gutter")
    x += w

# ---------------------------------------------------------------- other people are home too
def room_glow(name, low, high, strength, hot=(0.0, 0.0)):
    """a lit room seen past whatever hangs in the window: bright near the source, falling off"""
    m, nt, b = new_mat(name)
    uv = node(nt, "ShaderNodeUVMap").outputs["UV"]
    dist = node(nt, "ShaderNodeVectorMath", operation="DISTANCE")
    nt.links.new(uv, dist.inputs[0])
    dist.inputs[1].default_value = (*hot, 0)
    col = ramp(nt, dist.outputs["Value"], [(0.05, high), (1.05, low)])
    col = mix(nt, col, ramp(nt, noise(nt, position(nt), 1.6, 1), [(.35, .8), (.66, 1.2)]), 1.0, "MULTIPLY")
    em = node(nt, "ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(col, em.inputs["Color"])
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m

TV = room_glow("tv_room", (.004, .009, .030), (.10, .22, .62), .75, (.8, .08))
LAMP = room_glow("lamp_room", (.085, .028, .008), (1.0, .56, .20), .95, (.18, .3))
AMBER = room_glow("amber_room", (.050, .018, .006), (.75, .36, .10), .7, (.75, .7))
for key, mat_, spill, color in (("gE", TV, 2.2, (.42, .6, 1.0)), ("B0", TV, 1.6, (.42, .6, 1.0)), ("D1", LAMP, 2.5, (1.0, .55, .2)),
                                ("gF", AMBER, 1.6, (1.0, .55, .2)), ("H0", AMBER, .8, (1.0, .55, .2))):
    s0, s1, z0, z1 = opening(key)
    mesh_obj("home_" + key, [P(s0, z0, -.192), P(s1, z0, -.192), P(s1, z1, -.192), P(s0, z1, -.192)], [(0, 1, 2, 3)], mat_,
             [(0, 0), (1, 0), (1, 1), (0, 1)])
    lamp = bpy.data.lights.new("spill_" + key, "AREA")
    lamp.energy, lamp.color, lamp.size = spill, color, .6
    o = link(bpy.data.objects.new("spill_" + key, lamp))
    o.location = P((s0 + s1) / 2, (z0 + z1) / 2, .09)
    o.rotation_euler = (P((s0 + s1) / 2, z0 - .2, .5) - o.location).to_track_quat("-Z", "Y").to_euler()
