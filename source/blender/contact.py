"""The front vestibule, rebuilt from concepts/img/rooms/contact_a.png"""
ROOM, ROOM_V0, ROOM_H = "contact", 500.0, .95
exec(open("/Users/zak/src/site-redesign/blender/room_common.py").read())
random.seed(4)
D, XL, XR = 4.28, -.95, 1.083                               # door wall, side walls
CAP = .93

# ---------------------------------------------------------------- surfaces
def plaster(name, tint):
    return textured(name, "clay_plaster", .8, lin(tint), bump=.55, stains=.12, value=1.5)
PLASTER = plaster("plaster", "#e8d8b8")
WOODD = textured("wains", "wood_planks_dirt", 1.1, lin("#6e3a22"), rough=.42, bump=.35, stains=.35, value=1.3)
WOODT = M("table_wood", "#4e2413", .28, grain=.35, gscale=9, coat=.3, wear=("#2a1208", .3), wscale=14)
JAMB = M("jamb", "#2a150d", .38, grain=.3, gscale=8, wear=("#8a7a66", .1), wscale=18, bump=.4, bscale=90)
PAINT = M("door_paint", "#8a7c68", .48, grain=.07, gscale=6, bump=.35, bscale=140, wear=("#6a5c4a", .12), wscale=11)
PAINTW = M("door_scuff", "#8a7c68", .55, grain=.1, bump=.6, bscale=90, wear=("#cfc0a4", .28), wscale=17)
BRASS = M("brass", "#b0853c", .3, 1, grain=.25, gscale=14, wear=("#5a4222", .35), wscale=9)
BRASSD = M("brass_old", "#8a6a34", .42, 1, grain=.45, gscale=11, wear=("#2e2414", .45), wscale=6, bump=.3, bscale=60)
DARK = M("shadow_gap", "#0c0705", .9)
CLOTH = M("coat", "#3d3a20", .92, grain=.22, gscale=22, bump=.9, bscale=420, spec=.15)
CLOTHD = M("coat_seam", "#2c2a17", .9, bump=.6, bscale=420, spec=.15)
PAPERW = M("envelope", "#ddd2c4", .75, grain=.04, bump=.3, bscale=600)
CERAMIC = M("speckle", "#c9bca4", .22, grain=.08, coat=.5, wear=("#4a3626", .75), wscale=95)
DRY = M("dry_stem", "#6a5236", .85)
BLOOM = M("dry_bloom", "#d6c6a4", .9, grain=.2)
UMB = M("umbrella", "#0d0c0c", .55, bump=.4, bscale=500)
CANE = M("cane", "#5a2c12", .25, grain=.4, gscale=30, coat=.4)

# ---------------------------------------------------------------- walls
def wall_quad(a, b, c, d, m, bulge=.004, seed=1, n=60):
    vs = []
    nrm = (b - a).cross(d - a).normalized()
    for j in range(n + 1):
        for i in range(n + 1):
            u, v = i / n, j / n
            p = (a * (1 - u) + b * u) * (1 - v) + (d * (1 - u) + c * u) * v
            vs.append(p + nrm * bulge * mnoise.fractal(p * 2.3 + Vector((seed,) * 3), 1, 2, 4))
    fs = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
    return finish(obj("wall", vs, fs, m), 60)
V = Vector
for x0, x1 in ((XL, xx(668, D)), (xx(1486, D), XR)):
    wall_quad(V((x0, D, 0)), V((x1, D, 0)), V((x1, D, 2.4)), V((x0, D, 2.4)), PLASTER, seed=2)
wall_quad(V((XL, 1.3, 0)), V((XL, D, 0)), V((XL, D, 2.4)), V((XL, 1.3, 2.4)), PLASTER, seed=5)
wall_quad(V((XR, D, 0)), V((XR, 1.3, 0)), V((XR, 1.3, 2.4)), V((XR, D, 2.4)), PLASTER, seed=8)
box(Matrix(), (0, 2.8, 2.45), (3, 3.4, .1), PLASTER, 0)                    # ceiling

# ---------------------------------------------------------------- beadboard wainscot with its cap and base
def wainscot(p0, p1, inward):
    p0, p1, n = Vector(p0), Vector(p1), Vector(inward)
    run = p1 - p0; L = run.length; t = run / L
    rz = math.atan2(t.y, t.x)
    def piece(s, ln, z0, z1, proud, m=WOODD, bev=.004):
        c = p0 + t * (s + ln / 2) + n * (proud / 2) + Vector((0, 0, (z0 + z1) / 2))
        box(frame(c, rz=rz), (0, 0, 0), (ln, proud, z1 - z0), m, bev)
    s = 0
    while s < L - .001:
        w = min(.072, L - s)
        piece(s, w - .004, .1, CAP - .07, .022, bev=.007)
        piece(s + w * .5 - .002, .004, .1, CAP - .07, .025, DARK, .001)      # the bead's quirk
        s += w
    piece(0, L, .1, CAP, .008, DARK, 0)
    for z0, z1, proud in ((CAP - .09, CAP - .045, .03), (CAP - .045, CAP - .03, .048), (CAP - .03, CAP - .008, .038), (CAP - .008, CAP + .016, .056)):
        piece(0, L, z0, z1, proud, bev=.007)
    piece(0, L, 0, .105, .036, bev=.006); piece(0, L, .105, .128, .028, bev=.01)
wainscot((XL, 1.35, 0), (XL, D, 0), (1, 0, 0))
wainscot((XR, D, 0), (XR, 1.35, 0), (-1, 0, 0))
wainscot((XL, D, 0), (xx(668, D), D, 0), (0, -1, 0))
wainscot((xx(1486, D), D, 0), (XR, D, 0), (0, -1, 0))

# ---------------------------------------------------------------- the inner door and its casing
CAS = M("casing_paint", "#857762", .45, grain=.07, gscale=6, bump=.35, bscale=130, wear=("#5a4c3c", .15), wscale=12)
for u0, u1 in ((668, 770), (1378, 1486)):
    pbox(u0, u1, -160, 1022, D - .045, .06, CAS, .006)
    for a, b, proud in ((.04, .2, .022), (.3, .42, .012), (.52, .64, .012), (.78, .96, .024)):
        pbox(u0 + (u1 - u0) * a, u0 + (u1 - u0) * b, -160, 892, D - .045 - proud, proud, CAS, .009)
    pbox(u0 - 3, u1 + 3, 892, 1022, D - .085, .05, CAS, .007)                # plinth block
pbox(668, 1486, -250, -140, D - .08, .1, CAS, .01)
for u0, u1, v0, v1 in ((772, 836, -140, 1002), (1312, 1376, -140, 1002), (836, 1312, 562, 697), (836, 1312, 893, 1002), (1054, 1108, 697, 893), (836, 1312, -140, -90)):
    pbox(u0, u1, v0, v1, D, .045, PAINT, .003)
pbox(772, 1376, 935, 1002, D - .003, .006, PAINTW, .001)
CHIP = M("chip", "#9a8668", .7, grain=.3, gscale=60)
for _ in range(70):
    u = rnd(778, 1368) if random.random() < .5 else random.choice((rnd(778, 900), rnd(1240, 1368)))
    v = 1000 - abs(random.gauss(0, 20))
    s = abs(random.gauss(0, 5)) + 1.5
    vs = [at(u + s * math.cos(a) * rnd(.5, 1.9), v + s * math.sin(a) * rnd(.3, .9), D - .0045) for a in [k / 7 * 6.283 for k in range(7)]]
    obj("chip", vs, [tuple(range(7))], CHIP)
pbox(770, 1378, 1002, 1014, D - .02, .08, DARK, .002)
def moulding(u0, u1, v0, v1, w, proud, d=D, m=PAINT):
    for a, b, c, e in ((u0, u1, v0, v0 + w), (u0, u1, v1 - w, v1), (u0, u0 + w, v0 + w, v1 - w), (u1 - w, u1, v0 + w, v1 - w)):
        pbox(a, b, c, e, d - proud, proud + .01, m, min(.008, proud * .6))
moulding(826, 1322, -96, 572, 16, .016)
for u0, u1 in ((836, 1054), (1108, 1312)):
    moulding(u0, u1, 697, 893, 14, .006)
    pbox(u0 + 14, u1 - 14, 711, 879, D + .022, .02, PAINT, .002)
    pbox(u0 + 32, u1 - 32, 729, 861, D + .008, .02, PAINT, .012)
# mail slot
pbox(975, 1166, 607, 658, D - .012, .012, BRASSD, .004)
FLAP = pbox(988, 1153, 618, 647, D - .018, .008, BRASS, .003)
pbox(994, 1147, 621, 624, D - .0185, .002, DARK, 0)
for u in (983, 1158):
    for v in (615, 650): cyl(Matrix(), at(u, v, D - .014), .006, .006, BRASS, 12, axis="y")
# knob and its plate
pbox(1340, 1375, 510, 637, D - .012, .012, BRASS, .006)
T = Matrix.Translation(at(1358, 554, D - .012)) @ Matrix.Rotation(math.pi / 2, 4, "X")
lathe(T, [(.022, 0), (.018, .008), (.011, .014), (.011, .034), (.026, .042), (.033, .056), (.028, .07), (.012, .077), (0, .078)], BRASS, 32)
cyl(Matrix(), at(1357, 600, D - .013), .007, .003, DARK, 16, axis="y"); pbox(1353, 1361, 600, 617, D - .0135, .002, DARK, 0)
for v in (60, 440, 860):
    cyl(Matrix(), at(772, v, D - .012), .008, .09, PAINT, 12)

# ---------------------------------------------------------------- patterned glass, and the lit room behind it
def daisy_height(w=600, h=840, cell=104):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    z = np.zeros((h, w), np.float32)
    for row, off in enumerate((0, .5)):
        cx = (np.floor(x / cell - off) + .5 + off) * cell
        for dy in (0, cell / 2 if row else 0,):
            cy = (np.floor((y - dy) / cell) + .5) * cell + dy
            r = np.hypot(x - cx, y - cy) / (cell * .5); th = np.arctan2(y - cy, x - cx)
            petal = np.clip(1 - r, 0, 1) ** .5 * np.abs(np.cos(th * 8)) ** .6 * (r > .16)
            z = np.maximum(z, petal + np.clip(1 - r / .17, 0, 1) * 1.2)
    n = np.random.default_rng(3).random((h // 6, w // 6)).astype(np.float32)
    return z + np.kron(n, np.ones((6, 6), np.float32)) * .5
def glass_mat():
    z = daisy_height(); h, w = z.shape
    im = bpy.data.images.new("daisy", w, h, alpha=True, float_buffer=True); im.colorspace_settings.name = "Non-Color"
    a = np.ones((h, w, 4), np.float32); a[..., :3] = z[::-1, :, None] / 1.8; im.pixels.foreach_set(a.ravel()); im.pack()
    m = bpy.data.materials.new("figured_glass"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = 1; b.inputs["IOR"].default_value = 1.45; b.inputs["Roughness"].default_value = .015
    b.inputs["Base Color"].default_value = (.86, .86, .84, 1)
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = im
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .11; bp.inputs["Distance"].default_value = .004
    nt.links.new(t.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m
quad([at(834, 564, D + .012), at(1314, 564, D + .012), at(1314, -92, D + .012), at(834, -92, D + .012)], glass_mat(), "glass")
# outside: our own block, mirrored, standing in for the houses across the street at dusk
def across():
    src = bpy.data.images.load(ROOT + "street/plate3d_film_web.jpg"); W_, H_ = src.size
    a = np.empty(W_ * H_ * 4, np.float32); src.pixels.foreach_get(a); a = a.reshape(H_, W_, 4)[::-1, :, :3]
    k = W_ / 3840
    c = a[0:int(1700 * k), int(800 * k):int(2700 * k)][:, ::-1].copy()
    y = (c @ np.array((.2126, .7152, .0722), np.float32))[..., None]
    lit = np.clip((y - .55) / .25, 0, 1)                                   # windows and lantern stay warm
    c = c * (lit + (1 - lit) * np.array((.66, .80, 1.08), np.float32))      # everything else goes to blue hour
    sky = np.linspace(0, 1, c.shape[0])[:, None, None]
    return np.clip(c, 0, 1).astype(np.float32), np.clip(lit, 0, 1)
img, _ = across()
B = D + 1.5
def emissive(m, strength):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t_ = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    nt.links.new(t_.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = strength
    b.inputs["Base Color"].links and nt.links.remove(b.inputs["Base Color"].links[0]); b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Specular IOR Level"].default_value = 0
    return m
quad([at(770, 660, B), at(1390, 660, B), at(1390, -170, B), at(770, -170, B)], emissive(image_mat("street_across", img, 1.0), 1.6), "across")
cyl(Matrix(), at(1262, 70, B - .1), .022, .01, M("sodium", (1.0, .55, .15), 1, emit=18), 16, axis="y")    # the streetlamp
tube([at(1262, 56, B - .09), at(1300, 30, B - .09), at(1318, 640, B - .09)], .012, DARK, 0)
area(at(1060, 200, D + .3), at(1060, 700, D - 1.2), 2.5, (.45, .62, 1.0), .5).visible_transmission = False      # blue hour through the door

# ---------------------------------------------------------------- hex mosaic floor, painted tile by tile
def mosaic():
    x0, x1, y0, y1, ppm = XL, XR, 1.4, D, 640
    w, h = int((x1 - x0) * ppm), int((y1 - y0) * ppm)
    gx, gy = np.meshgrid(x0 + (np.arange(w) + .5) / ppm, y1 - (np.arange(h) + .5) / ppm)
    p = .026; rowh = p * math.sqrt(3) / 2
    best = np.full(gx.shape, 9.0); second = best.copy(); cx = np.zeros(gx.shape); cy = cx.copy()
    r0 = np.floor(gy / rowh)
    for dr in (-1, 0, 1, 2):
        r = r0 + dr; off = (r % 2) * .5
        c0 = np.round(gx / p - off)
        for dc in (-1, 0, 1):
            px, py = (c0 + dc + off) * p, r * rowh
            dd = np.hypot(gx - px, gy - py)
            nearer = dd < best
            second = np.where(nearer, best, np.minimum(second, dd))
            cx, cy, best = np.where(nearer, px, cx), np.where(nearer, py, cy), np.where(nearer, dd, best)
    dark = np.zeros(gx.shape, bool)
    for u, v in ((750, 1082), (1055, 1082), (1350, 1081), (900, 1132), (1215, 1131), (590, 1134), (1500, 1132), (750, 1215), (1055, 1215), (1350, 1215)):
        d = H * F / (v - V0); fx, fy = xx(u, d), d
        r = round(fy / rowh); fx, fy = (round(fx / p - (r % 2) * .5) + (r % 2) * .5) * p, r * rowh
        dd = np.hypot(cx - fx, cy - fy)
        dark |= (dd > p * .5) & (dd < p * 1.9)
    for inset, wid in ((.13, .028), (.2, .03)):
        edge = np.minimum(np.minimum(cx - (XL + .1), (XR - .12) - cx), (D - .02) - cy)
        dark |= (edge > inset) & (edge < inset + wid)
    seed = np.abs(np.sin(cx * 911.3 + cy * 477.7) * 43758.5453) % 1
    col = np.array((.80, .73, .60)) * (1 + (seed[..., None] - .5) * .22)
    col = np.where(dark[..., None], np.array((.09, .075, .065)) * (1 + (seed[..., None] - .5) * .5), col)
    grime = np.zeros(gx.shape)
    rng = np.random.default_rng(9)
    for n, amp in ((14, .16), (50, .09)):
        small = rng.random((n, n))
        grime += amp * (small[(np.arange(h) * n // h)[:, None], (np.arange(w) * n // w)[None, :]] - .5)
    col = col * (1 + grime[..., None])
    col = np.where(((second - best) < .0022)[..., None], np.array((.30, .24, .18)), col)
    return np.clip(col, 0, 1).astype(np.float32), (x0, x1, y0, y1)
img, (x0, x1, y0, y1) = mosaic()
quad([V((x0, y0, 0)), V((x1, y0, 0)), V((x1, y1, 0)), V((x0, y1, 0))], image_mat("mosaic", img, .3), "floor")

# ---------------------------------------------------------------- envelopes
def envelope(cx, cy, rz, z):
    T = frame((cx, cy, z), rz=rz)
    box(T, (0, 0, 0), (.235, .125, .006), PAPERW, .001)
    for s in (-1, 1):
        tube([T @ Vector((s * .115, .06, .0036)), T @ Vector((0, -.012, .0036))], .0007, M("fold", "#a89c8c", .8), 0, 2)
for u, v, rz, z in ((936, 1048, .2, .011), (1014, 1022, .05, .005)):
    d = H * F / (v - V0); envelope(xx(u, d), d, rz, z)

# ---------------------------------------------------------------- umbrella stand
ud = 3.88; c = Vector((xx(1536, ud), ud, 0)); r = 58 * ud / F; top = zz(760, ud)
lathe(Matrix.Translation(c), [(r * 1.05, 0), (r * 1.06, .025), (r * .97, .04), (r * .96, top - .045), (r * 1.04, top - .035), (r * 1.04, top), (r * .9, top), (r * .9, .05)], BRASSD, 48, False)
for z in (.07, top - .075):
    lathe(Matrix.Translation(c), [(r * .965, z - .006), (r * .99, z), (r * .965, z + .006)], BRASS, 48, False)
tip = c + Vector((-.01, 0, .06)); neck = at(1556, 650, ud)
taper(c + Vector((0, 0, .25)), at(1550, 690, ud), .085, .026, UMB)
for k in range(7):
    a = k / 7 * 6.28
    taper(c + Vector((.045 * math.cos(a), .045 * math.sin(a), .3)), at(1551, 672, ud), .022, .004, UMB, 8)
tube([tip, neck], .008, CANE, 0)
tube([neck, at(1560, 590, ud), at(1553, 562, ud), at(1532, 551, ud), at(1508, 560, ud), at(1502, 585, ud), at(1504, 600, ud)], .016, CANE, 10)
cyl(Matrix(), at(1555, 652, ud), .013, .02, BRASS, 16)

# ---------------------------------------------------------------- side table, vase, dried flowers, brass dish
tz = zz(736, 2.92)
def top_slab(pts, z0, z1, m, bev):
    n = len(pts)
    vs = [Vector((x, y, z)) for z in (z0, z1) for x, y in pts]
    fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)]
    return finish(bevelled(obj("top", vs, fs, m), bev))
xf = xx(558, 3.1)
top_slab([(XL + .025, 2.62), (xf - .09, 2.72), (xf, 2.96), (xf, 3.22), (XL + .025, 3.3)], tz - .028, tz, WOODT, .007)
top_slab([(XL + .03, 2.67), (xf - .11, 2.76), (xf - .02, 2.98), (xf - .02, 3.19), (XL + .03, 3.25)], tz - .165, tz - .028, WOODT, .012)
a_, b_ = Vector((xf - .11, 2.76, 0)), Vector((xf - .02, 2.98, 0))
mid = (a_ + b_) / 2; dirn = (b_ - a_).normalized(); nrm = Vector((dirn.y, -dirn.x, 0))
T = frame(mid + nrm * .006 + Vector((0, 0, tz - .095)), rz=math.atan2(dirn.y, dirn.x))
box(T, (0, 0, 0), (.19, .006, .1), WOODT, .003)
box(T, (0, -.008, 0), (.055, .01, .011), BRASS, .004)
for x, y, sx, sy in ((XL + .08, 2.7, -.02, -.07), (xf - .11, 2.8, .05, -.07), (XL + .08, 3.21, -.02, .05), (xf - .06, 3.17, .05, .05)):
    taper((x, y, tz - .16), (x + sx, y + sy, 0), .022, .010, WOODT)
vc = at(330, 737, 2.86); vc.z = tz
lathe(Matrix.Translation(vc), [(.038, 0), (.052, .008), (.056, .04), (.056, .13), (.046, .158), (.026, .17), (.027, .186), (.022, .186), (.02, .165)], CERAMIC, 48, False)
for k in range(46):
    end = at(random.gauss(352, 52), random.gauss(505, 40), 2.86 + rnd(-.05, .09))
    start = vc + Vector((rnd(-.012, .012), rnd(-.012, .012), .17))
    mid = start.lerp(end, .5) + Vector((rnd(-.035, .035), rnd(-.035, .035), rnd(-.01, .04)))
    tube([start, mid, end], .0012, DRY, 5, 2)
    for i in range(3):
        side = end + Vector((rnd(-.04, .04), rnd(-.04, .04), rnd(-.015, .035)))
        tube([mid.lerp(end, rnd(.3, .9)), side], .0007, DRY, 0, 1)
        for j in range(4):
            p = side + Vector((rnd(-.01, .01), rnd(-.01, .01), rnd(-.008, .008)))
            lathe(Matrix.Translation(p), [(0, -.005), (.0055, -.002), (.0055, .002), (0, .005)], BLOOM, 7, False)
dc = at(455, 712, 2.9); dc.z = tz
lathe(Matrix.Translation(dc), [(.055, 0), (.075, .006), (.082, .032), (.078, .034), (.068, .014), (0, .012)], BRASSD, 48, False)

# ---------------------------------------------------------------- framed print on the left wall
def skyline():
    w, h = 320, 420
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    rng = np.random.default_rng(12)
    sky = np.array((.62, .56, .44)) + (y / h)[..., None] * np.array((.10, .02, -.06))
    n = rng.random((28, 20)); sky = sky + (n[(y * 28 // h).astype(int), (x * 20 // w).astype(int)] - .5)[..., None] * .07
    img = sky.copy()
    def fill(mask, c): img[mask] = np.array(c) * (1 + (rng.random(int(mask.sum())) - .5)[:, None] * .18)
    u = 0
    while u < w:
        bw, top = int(rng.integers(20, 46)), int(rng.integers(255, 305))
        col = [(.34, .20, .14), (.28, .22, .18), (.42, .27, .17)][int(rng.integers(3))]
        fill((x >= u) & (x < u + bw) & (y >= top), col)
        fill((np.abs(x - u - bw / 2) < (y - top + 16) * 1.4) & (y < top) & (y > top - 16), (.20, .15, .13))
        for wx in range(u + 5, u + bw - 5, 10):
            fill((x >= wx) & (x < wx + 4) & (y > top + 12) & (y < top + 22), (.62, .46, .24))
        u += bw
    fill((np.abs(x - 215) < 17) & (y > 170), (.22, .18, .18))                 # City Hall tower, far off
    fill((np.abs(x - 215) < 11) & (y > 128), (.22, .18, .18))
    fill((np.abs(x - 215) < (y - 62) * .12) & (y < 130) & (y > 62), (.20, .16, .17))
    fill((y > 372), (.20, .17, .11))
    return np.clip(img, 0, 1).astype(np.float32)
fy0, fy1, z0, z1, x = 2.66, 3.3, zz(340, 3.0), zz(62, 3.0), XL + .014
z0, z1 = 1.165, 1.53
quad([V((x, fy0 + .09, z0 + .07)), V((x, fy1 - .09, z0 + .07)), V((x, fy1 - .09, z1 - .06)), V((x, fy0 + .09, z1 - .06))], image_mat("print", skyline(), 1.0))
bpy.data.materials["print"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0
box(Matrix(), (XL + .007, (fy0 + fy1) / 2, (z0 + z1) / 2), (.012, fy1 - fy0, z1 - z0), M("mat_board", "#cdbfa4", .8), .001)
for yy, zc, sy, sz in (((fy0 + fy1) / 2, z0, fy1 - fy0 + .03, .028), ((fy0 + fy1) / 2, z1, fy1 - fy0 + .03, .028), (fy0, (z0 + z1) / 2, .028, z1 - z0), (fy1, (z0 + z1) / 2, .028, z1 - z0)):
    box(Matrix(), (XL + .02, yy, zc), (.032, sy, sz), WOODT, .006)

# ---------------------------------------------------------------- brass sconce
sd = 3.65
plate = at(432, 142, sd); plate.x = XL
cyl(Matrix(), plate + Vector((.012, 0, 0)), .07, .024, BRASS, 40, .006, axis="x")
cx_ = xx(532, sd)
tube([plate + Vector((.02, 0, 0)), Vector((cx_, sd, plate.z))], .009, BRASS, 0)
lathe(Matrix.Translation((cx_, sd, 0)), [(.076, zz(230, sd)), (.072, zz(222, sd)), (.026, zz(128, sd)), (.021, zz(120, sd)), (.021, zz(84, sd)), (.0, zz(82, sd))], BRASS, 48, False)
cyl(Matrix(), (cx_, sd, zz(222, sd)), .062, .006, M("sconce_lens", (1.0, .72, .36), .5, emit=14), 32)
point((cx_, sd, zz(244, sd)), 27, (1.0, .66, .33), .025)
point((cx_, sd, zz(70, sd)), 3.0, (1.0, .66, .32), .02)

# ---------------------------------------------------------------- coat hook and the hanging jacket
hd = 3.1
base = at(1800, 98, hd); base.x = XR
cyl(Matrix(), base + Vector((-.008, 0, 0)), .042, .016, BRASS, 32, .004, axis="x")
def knobbed(pts):
    tube(pts, .0085, BRASS, 10)
    lathe(Matrix.Translation(pts[-1]), [(0, -.017), (.014, -.009), (.017, 0), (.014, .009), (0, .017)], BRASS, 24, False)
knobbed([base, at(1768, 108, 3.04), at(1738, 75, 2.98), at(1712, 34, 2.96)])
knobbed([base, at(1762, 122, 3.04), at(1722, 118, 2.98), at(1692, 86, 2.96)])

def cloth(outline, d, thick, seed, m=CLOTH, fold=.022, voxel=.006):
    n = len(outline)
    vs = [at(u, v, d + s * thick / 2) for s in (-1, 1) for u, v in outline]
    fs = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(k, k + n, (k + 1) % n + n, (k + 1) % n) for k in range(n)]
    o = obj("cloth", vs, fs, m)
    rm = o.modifiers.new("r", "REMESH"); rm.mode, rm.voxel_size = "VOXEL", voxel
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
    sm = o.modifiers.new("s", "SMOOTH"); sm.iterations, sm.factor = 12, .6
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    nr = np.empty_like(co).ravel(); me.vertices.foreach_get("normal", nr); nr = nr.reshape(-1, 3)
    for i, (p, nn) in enumerate(zip(co, nr)):
        P_ = Vector(p)
        wave = math.sin(P_.x * 75 + P_.z * 9 + 2.6 * mnoise.noise(P_ * 4 + Vector((seed,) * 3)))
        crease = mnoise.fractal(Vector((P_.x * 13, P_.y * 13, P_.z * 5)) + Vector((seed,) * 3), 1, 2, 4)
        co[i] = p + nn * (fold * .65 * wave + fold * .8 * crease)
    me.vertices.foreach_set("co", co.ravel()); me.update()
    return finish(o, 70)
cloth([(1756, 100), (1790, 118), (1800, 165), (1822, 220), (1824, 320), (1838, 470), (1830, 520), (1800, 545), (1775, 700), (1712, 724), (1690, 690), (1650, 676), (1634, 600), (1640, 520), (1650, 400), (1672, 300), (1686, 215), (1730, 130)], 3.04, .11, 2)
cloth([(1690, 205), (1716, 195), (1712, 330), (1700, 470), (1668, 600), (1624, 604), (1640, 470), (1660, 320)], 2.955, .06, 5, fold=.01)      # near sleeve
cloth([(1686, 560), (1810, 535), (1816, 632), (1690, 642)], 2.95, .05, 7, fold=.006, voxel=.005)                                             # cuff of the far sleeve
cloth([(1735, 125), (1765, 110), (1808, 215), (1784, 250), (1762, 215), (1744, 262), (1718, 215)], 2.945, .03, 9, fold=.003, voxel=.004)      # collar
cloth([(1752, 430), (1812, 418), (1818, 462), (1786, 478), (1756, 466)], 2.94, .022, 11, fold=.002, voxel=.004)
tube([at(u, v, 2.92) for u, v in ((1742, 270), (1752, 420), (1750, 560), (1738, 700))], .004, CLOTHD, 8)
for u, v in ((1700, 606), (1750, 300), (1754, 420), (1750, 540)):
    cyl(Matrix(), at(u, v, 2.915), .009, .006, CLOTHD, 16, axis="y")

# ---------------------------------------------------------------- the outer doorway we are standing in
jd = 2.0
pbox(40, 206, -200, 1400, jd, .09, JAMB, .006)
pbox(168, 186, -200, 1400, jd - .012, .012, JAMB, .004)
pbox(-120, 40, -200, 1400, jd - .02, .08, M("jamb_paint", "#6a5e50", .6, wear=("#2a1a10", .5), wscale=14, bump=.6, bscale=80), .006)
pbox(70, 122, 456, 668, jd - .006, .006, BRASSD, .003)
pbox(84, 106, 522, 590, jd - .008, .003, DARK, .001)
for v in (478, 646): cyl(Matrix(), at(96, v, jd - .008), .006, .004, BRASS, 12, axis="y")
pbox(1916, 2180, -200, 1400, jd, .09, JAMB, .006)
pbox(1940, 1962, -200, 1400, jd - .012, .012, JAMB, .004)

# ---------------------------------------------------------------- light
area((.55, 1.5, 1.85), (-.1, 3.8, .5), 20, (1.0, .72, .46), .8)            # the hall fixture overhead, behind us
area((-.2, 3.0, 2.35), (0, 3.6, 0), 9, (1.0, .7, .42), .7)
area((-.6, .9, 1.0), (.2, 4.0, .8), 4, (.72, .8, 1.0), 1.2)                # dusk from the street door

# ---------------------------------------------------------------- a letter comes through the slot (ANIM=1)
REGION = (1236, 828, 1736, 1548)                              # x0 y0 x1 y1 in the 2880x1620 frame
def smooth_(x): x = max(0, min(1, x)); return x * x * (3 - 2 * x)

def letter_anim():
    before = set(sc.collection.objects)
    envelope(0, 0, 0, 0)
    root = link(bpy.data.objects.new("letter", None))
    parts = [o for o in sc.collection.objects if o not in before and o is not root]
    for o in parts: o.parent = root
    slot = at(1071, 628, D - .02)
    # the flap is hinged along its top edge
    bpy.context.view_layer.update()
    hinge = at(1071, 618, D - .018); flap0 = FLAP.matrix_world.copy()
    def pose(c, rx, rz): return Matrix.Translation(c) @ Euler((rx, 0, rz)).to_matrix().to_4x4()
    droop = math.radians(58)
    def emerging(p):                                          # p = how far out: 0 hidden, 1 about to drop
        rx = droop * smooth_((p - .25) / .75)
        along = Vector((0, -math.cos(rx), -math.sin(rx)))     # out of the door and, later, down
        return slot + along * (.125 * p - .068), rx
    d_end = 3.86
    rest = Vector((xx(1122, d_end), d_end, .009))
    frames = [None]                                           # 0: nothing there
    for i in range(1, 17):                                    # pushed through, with a little hitch
        p = i / 16; p = smooth_(p / .55) * .45 if p < .55 else .45 + .55 * ((p - .55) / .45) ** 1.6
        c, rx = emerging(p); frames.append((c, rx, 0.0, smooth_(i / 4)))
    c0, rx0 = emerging(1.0)
    for i in range(1, 13):                                    # it drops, swings and lands
        t = i / 12; e = 1 - (1 - t) ** 2
        c = c0.lerp(rest, e); c.z = c0.z + (rest.z - c0.z) * t ** 1.8
        rx = rx0 * (1 - t ** 1.4) - .35 * math.sin(math.pi * t)
        frames.append((c, rx, -.3 * e, 1 - smooth_(i / 4)))
    for i, (dx, lift) in enumerate(((.012, .006), (.02, .002), (.025, 0), (.027, 0))):     # settles
        frames.append((rest + Vector((dx, -dx * .4, lift)), lift * 6, -.3 - dx * 2, 0.0))
    sc.render.use_border, sc.render.use_crop_to_border = True, True
    W_, H_ = sc.render.resolution_x, sc.render.resolution_y
    assert W_ == 2880
    sc.render.border_min_x, sc.render.border_max_x = REGION[0] / W_, REGION[2] / W_
    sc.render.border_min_y, sc.render.border_max_y = 1 - REGION[3] / H_, 1 - REGION[1] / H_
    os.makedirs(ROOT + "shots/letter", exist_ok=True)
    for n, f in enumerate(frames):
        for o in parts: o.hide_render = f is None
        opening = 0.0
        if f:
            root.matrix_world = pose(f[0], f[1], f[2]); opening = f[3]
        FLAP.matrix_world = Matrix.Translation(hinge) @ Matrix.Rotation(-.75 * opening, 4, "X") @ Matrix.Translation(-hinge) @ flap0
        sc.render.filepath = ROOT + "shots/letter/%02d.png" % n
        bpy.ops.render.render(write_still=True)
    print("DONE letter frames", len(frames))

if os.environ.get("SAVE"): exec(open(ROOT + "flight/hall.py").read())    # the camera move needs the hall behind us
render(3.9, 4.0, anim=letter_anim)
