"""The back room office, rebuilt from concepts/img/rooms/work_a.png"""
ROOM, ROOM_V0, ROOM_H = "work", 110.0, 1.758
exec(open("/Users/zak/src/site-redesign/blender/room_common.py").read())
_g = open(ROOT + "blender/gear.py").read()
GEAR = ROOT + "models/gear/"
exec(_g[_g.index("def load("):_g.index("# ---------------------------------------------------------------- drums")])
random.seed(8)
D, XL = 4.62, -1.95
V = Vector

def scanned_(name, folder, scale, color, rough, bump, var=1.0):
    """a Poly Haven surface recoloured to the colour we want"""
    b2 = open(ROOT + "blender/basement2.py").read()
    exec(b2[b2.index("def scanned("):b2.index("def creased(")], globals())
    return scanned(name, folder, scale, color, rough, bump, var)

PLASTER = textured("plaster", "clay_plaster", .7, lin("#d6c9b0"), bump=.55, stains=.03, value=1.7)
FLOOR = textured("floor", "wood_floor", .75, lin("#5a2e18"), rough=.55, bump=.6, stains=.25, value=1.0)
TRIM = scanned_("trim", "wood_peeling_paint_weathered", 1.3, "#b9a888", .55, .8, .4)
WALNUT = scanned_("walnut", "black_walnut_veneer_02", .9, "#46220f", .32, .35, .9)
WALNUTD = scanned_("walnut_dark", "black_walnut_veneer_02", 1.3, "#3a1a0b", .38, .35, .9)
RUG = textured("jute", "dirty_carpet", 1.6, lin("#e8c08a"), rough=1.0, bump=2.5, value=2.6)
IRON = M("radiator_paint", "#b3a283", .42, grain=.1, gscale=20, bump=.4, bscale=90, wear=("#4a2e18", .55), wscale=21)
BRASS = M("brass", "#b0853c", .28, 1, grain=.2, wear=("#5a4222", .3), wscale=9)
BLK = M("chair_black", "#0e0e0f", .62, grain=.1, spec=.25)
BLKS = M("satin_black", "#0e0e10", .3)
ALUM = M("alum", "#b4b6ba", .32, 1)
MATTE = M("matte_black", "#101012", .55)
KEYC = M("key_cream", "#c4b492", .45, grain=.05)
KEYG = M("key_grey", "#6a6256", .45)
MUG = M("mug", "#d9cdb6", .24, coat=.5, wear=("#6a5238", .45), wscale=90)
COFFEE = M("coffee", "#241006", .06)
LEATHER = M("notebook", "#1b1917", .5, bump=.6, bscale=500)
PAGES = M("pages", "#cfc2a6", .8)
CORK = M("cork", "#5c3418", .85, grain=.45, gscale=130, bump=1.0, bscale=170, wear=("#4a2a12", .35), wscale=70)
CARD = M("card", "#d9ceb6", .8, grain=.04)
RULE = M("rule", "#8a95a0", .8)
LEAF = M("pothos", "#2c4a14", .32, grain=.5, gscale=24, wear=("#8a9a3a", .2), wscale=28)
STEM = M("stem", "#3c4a1c", .6)
STONE = M("stoneware", "#a8987a", .3, coat=.3, wear=("#4a3a28", .5), wscale=80)

# ---------------------------------------------------------------- shell
WX0, WX1, SILL = 562, 1166, 548                               # window opening in photo px
def wallpiece(u0, u1, z0, z1):
    x0, x1 = xx(u0, D), xx(u1, D)
    box(Matrix(), ((x0 + x1) / 2, D + .06, (z0 + z1) / 2), (x1 - x0, .12, z1 - z0), PLASTER, 0)
box(Matrix(), ((XL + xx(WX0, D)) / 2, D + .06, 1.3), (xx(WX0, D) - XL, .12, 2.6), PLASTER, 0)
wallpiece(WX1, 2200, 0, 2.6); wallpiece(WX0, WX1, 0, zz(SILL, D))
box(Matrix(), (XL - .06, 2.9, 1.3), (.12, 3.6, 2.6), PLASTER, 0)
box(Matrix(), (0, 2.9, -.05), (5.4, 3.6, .1), FLOOR, 0)
box(Matrix(), (0, 2.9, 2.75), (5.4, 3.6, .1), PLASTER, 0)
for a, b in (((XL, D - .012), (2.4, D - .012)),):
    box(Matrix(), ((a[0] + b[0]) / 2, a[1], .075), (b[0] - a[0], .025, .15), TRIM, .004)
    box(Matrix(), ((a[0] + b[0]) / 2, a[1] - .004, .158), (b[0] - a[0], .03, .022), TRIM, .008)
box(Matrix(), (XL + .012, 2.9, .075), (.025, 3.5, .15), TRIM, .004)

# ---------------------------------------------------------------- double-hung window, peeling casing, the street at dusk
for u0, u1 in ((447, 565), (1163, 1288)):
    pbox(u0, u1, -200, 548, D - .045, .05, TRIM, .006)
    for a, b, proud in ((.06, .2, .022), (.36, .5, .012), (.74, .94, .022)):
        pbox(u0 + (u1 - u0) * a, u0 + (u1 - u0) * b, -200, 548, D - .045 - proud, proud, TRIM, .008)
pbox(428, 1268, 546, 568, D - .13, .15, TRIM, .008)                           # stool
pbox(445, 1252, 568, 614, D - .045, .045, TRIM, .008)                        # apron
pbox(455, 1242, 604, 618, D - .06, .02, TRIM, .006)
for u0, u1, v0, v1, dd in ((566, 600, -200, 546, 0), (1128, 1162, -200, 546, 0), (600, 1128, 140, 164, -.012), (600, 1128, 498, 546, 0), (862, 877, -200, 140, .002), (862, 877, 164, 498, .012)):
    pbox(u0, u1, v0, v1, D + .02 + dd, .035, TRIM, .004)
pbox(822, 842, 128, 142, D - .0, .02, BRASS, .004)
g = bpy.data.materials.new("pane"); g.use_nodes = True
b_ = g.node_tree.nodes["Principled BSDF"]; b_.inputs["Transmission Weight"].default_value = 1; b_.inputs["IOR"].default_value = 1.0; b_.inputs["Roughness"].default_value = .02
quad([at(566, 546, D + .05), at(1162, 546, D + .05), at(1162, -200, D + .05), at(566, -200, D + .05)], g, "pane")
def emissive_image(name, rgb, strength):
    m = image_mat(name, rgb, 1.0); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; t = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = strength
    nt.links.remove(b.inputs["Base Color"].links[0]); b.inputs["Base Color"].default_value = (0, 0, 0, 1); b.inputs["Specular IOR Level"].default_value = 0
    return m
def outside():
    src = bpy.data.images.load(ROOT + "street/plate3d_film_web.jpg"); W_, H_ = src.size
    a = np.empty(W_ * H_ * 4, np.float32); src.pixels.foreach_get(a); a = a.reshape(H_, W_, 4)[::-1, :, :3]
    k = W_ / 3840
    c = a[0:int(1800 * k), int(1100 * k):int(3300 * k)].copy()
    y = (c @ np.array((.2126, .7152, .0722), np.float32))[..., None]
    lit = np.clip((y - .58) / .22, 0, 1)
    c = c * (lit + (1 - lit) * np.array((.34, .46, .90), np.float32))
    top = np.clip(1 - np.linspace(0, 1, c.shape[0]) * 2.6, 0, 1)[:, None, None]
    c = c * (1 - top) + np.array((.10, .17, .34), np.float32) * top
    return np.clip(c, 0, 1).astype(np.float32)
B = D + 1.2
quad([at(470, 620, B), at(1260, 620, B), at(1260, -240, B), at(470, -240, B)], emissive_image("dusk", outside(), 1.0), "outside")
TWIG = M("twig", "#0d0a0a", .9)
def branch(p, d, r, n):
    q = p + d
    mid = p + d * .5 + V((rnd(-.04, .04), 0, rnd(-.03, .05)))
    tube([p, mid, q], r, TWIG, 4, 2)
    if n:
        for _ in range(3):
            nd = V((d.x * rnd(.3, .9) + rnd(-.12, .12), rnd(-.02, .02), d.z * rnd(.3, .9) + rnd(-.09, .14)))
            branch(p.lerp(q, rnd(.35, 1.0)), nd, r * .55, n - 1)
for u, v, du, dv, r in ((560, 190, 190, -110, .014), (560, 300, 150, -40, .009), (640, -40, 210, 140, .01), (800, -60, 160, 120, .007)):
    branch(at(u, v, D + .7), at(u + du, v + dv, D + .7) - at(u, v, D + .7), r, 3)

# ---------------------------------------------------------------- cast iron radiator under paint
rad = load("radiator"); ro = list(rad.values()); mn, mx = bounds(ro)
rd = 4.44; w_, h_ = xx(276, rd) - xx(66, rd), zz(526, rd)
place(ro, Matrix.Translation(((xx(66, rd) + xx(276, rd)) / 2, rd, 0)) @ scale3(w_ / (mx.x - mn.x), .17 / (mx.y - mn.y), h_ / (mx.z - mn.z)) @ Matrix.Translation((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z)))
for o in ro: paint(o, IRON)
tube([at(270, 965, rd), at(312, 968, rd), at(314, 1030, rd)], .018, BRASSD if "BRASSD" in MATS else BRASS, 0)
tube([at(312, 968, rd), at(310, 912, rd)], .011, BRASS, 0)
lathe(Matrix.Translation(at(309, 908, rd)), [(.0, -.014), (.028, -.008), (.028, .006), (0, .012)], BRASS, 24, False)

# ---------------------------------------------------------------- the desk
FD, TOP = 3.93, .74
def top_slab(pts, z0, z1, m, bev):
    n = len(pts)
    vs = [Vector((x, y, z)) for z in (z0, z1) for x, y in pts]
    fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(k, (k + 1) % n, (k + 1) % n + n, k + n) for k in range(n)]
    return finish(bevelled(obj("top", vs, fs, m), bev))
x0, x1 = xx(338, FD), xx(1602, FD)
top_slab([(x0, FD), (x1, FD), (x1 - .03, 4.57), (x0 + .03, 4.57)], TOP - .038, TOP, WALNUT, .016)
dx0, dx1 = xx(383, FD + .03), xx(718, FD + .03)
box(Matrix(), ((dx0 + dx1) / 2, 4.25, (TOP - .038 + .27) / 2), (dx1 - dx0, .56, TOP - .038 - .27), WALNUTD, .006)
for k, (v0, v1) in enumerate(((716, 796), (801, 868), (873, 958))):
    pbox(396, 704, v0, v1, FD + .005, .025, WALNUT, .004)
    vm = (v0 + v1) / 2 - 6
    tube([at(498, vm, FD - .006), at(525, vm + 7, FD - .014), at(550, vm + 8, FD - .016), at(578, vm + 6, FD - .013), at(604, vm, FD - .006)], .009, WALNUTD, 8)
box(Matrix(), ((dx1 + x1) / 2 - .05, 4.5, TOP - .085), (x1 - dx1 - .1, .03, .09), WALNUTD, .004)
for u, d, su in ((444, 3.98, -14), (500, 4.45, -5), (1470, 3.98, 16), (1345, 4.45, 8)):
    top_z = .28 if u < 700 else TOP - .04
    foot = V((xx(u + su, d), d + (-.02 if d < 4.2 else .02), 0))
    taper((xx(u, d), d, top_z), foot, .032, .015, WALNUTD)

# ---------------------------------------------------------------- rug
box(Matrix(), ((xx(190, 3.3) + xx(1950, 3.3)) / 2, 3.25, .006), (xx(1950, 3.3) - xx(190, 3.3), 1.45, .012), RUG, .004)

# ---------------------------------------------------------------- screens: real code, coloured like an editor
MONO = bpy.data.fonts.load("/System/Library/Fonts/Menlo.ttc")
def glow(name, hx, s=1.0):
    m = M(name, "#000000", .4, spec=0)
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*lin(hx), 1); b.inputs["Emission Strength"].default_value = s
    return m
INK = {"k": glow("c_key", "#d88a7a"), "f": glow("c_fn", "#7fb4e8"), "s": glow("c_str", "#9ec27a"), "n": glow("c_num", "#d9b26a"), "c": glow("c_com", "#5f6b73"), "t": glow("c_txt", "#b9c2cc"), "g": glow("c_gut", "#4a545e")}
CODE = """// the camera follows the mouse, a hair
const look = { x: 0, y: 0 };
let tx = 0, ty = 0, last = 0;

addEventListener('pointermove', (e) => {
  tx = (e.clientX / innerWidth) * 2 - 1;
  ty = (e.clientY / innerHeight) * 2 - 1;
});

function step(ms) {
  const dt = Math.min(0.05, (ms - last) / 1000);
  const f = 1 - Math.exp(-dt * 3.2);
  look.x += (tx - look.x) * f;
  look.y += (ty - look.y) * f;
  last = ms;
  requestAnimationFrame(step);
}

// an old bulb, a little uneasy
export function flicker(ms) {
  let f = 0.006 * Math.sin(ms / 47);
  for (const [at, len, depth] of dips) {
    if (ms >= at && ms < at + len) f += depth;
  }
  return f;
}
requestAnimationFrame(step);""".split("\n")
import re
def code_on(origin, right, down, width, height, lines, side=True):
    """lines of code laid into a screen given its top-left corner and two unit vectors"""
    nrm = right.cross(down).normalized()
    if nrm.y > 0: nrm = -nrm
    def T_at(x, y):
        p = origin + right * x + down * y + nrm * .0016
        rot = Matrix((right, -down, right.cross(-down))).transposed().to_4x4()
        return Matrix.Translation(p) @ rot
    def rect(x, y, w, h, m):
        obj("ui", [origin + right * a + down * b + nrm * .001 for a, b in ((x, y), (x + w, y), (x + w, y + h), (x, y + h))], [(0, 1, 2, 3)], m)
    rect(0, 0, width, height, glow("ed_bg", "#101317"))
    rect(0, 0, width, height * .035, glow("ed_bar", "#232930"))
    left = .02
    if side:
        rect(0, height * .035, width * .19, height * .965, glow("ed_side", "#1a1f26"))
        for i in range(17):
            rect(width * (.025 + .02 * (i % 4 > 0) + .015 * (i % 4 > 2)), height * (.09 + i * .04), width * rnd(.05, .11), height * .011, INK["g"])
        left = width * .205
    rows = len(lines); lh = height * .93 / rows; size = lh * .82; cw = size * .602
    for i, ln in enumerate(lines):
        y = height * .06 + i * lh + lh * .5
        def put(x, s, ink):
            cu = bpy.data.curves.new("c", "FONT"); cu.body, cu.size, cu.font = s, size, MONO
            cu.align_y = "CENTER"; cu.materials.append(INK[ink])
            o = link(bpy.data.objects.new("c", cu)); o.matrix_world = T_at(x, y)
        put(left, "%2d" % (i + 1), "g")
        col = 0
        for tok in re.findall(r"//.*|'[^']*'|\s+|\b\d[\d.]*\b|\w+|.", ln):
            if tok.startswith("//"): ink = "c"
            elif tok.startswith("'"): ink = "s"
            elif tok in ("const", "let", "function", "return", "for", "of", "if", "export"): ink = "k"
            elif tok[0].isdigit(): ink = "n"
            elif re.match(r"\w+$", tok) and ln[ln.find(tok) + len(tok):].startswith("("): ink = "f"
            else: ink = "t"
            x = left + cw * 3.5 + col * cw
            if not tok.isspace() and x + len(tok) * cw < width - .005: put(x, tok, ink)
            col += len(tok)

# external monitor on its arm
md = 4.34
pbox(1037, 1401, 303, 537, md, .028, MATTE, .006)
O = at(1043, 309, md - .0005); code_on(O, V((1, 0, 0)), V((0, 0, -1)), xx(1395, md) - xx(1043, md), zz(309, md) - zz(528, md), CODE)
tube([at(1366, 622, 4.5), at(1366, 572, 4.5)], .022, MATTE, 0)
tube([at(1366, 578, 4.5), at(1446, 512, 4.46)], .02, MATTE, 0)
tube([at(1446, 512, 4.46), at(1446, 488, 4.46)], .022, MATTE, 0)
tube([at(1446, 488, 4.46), at(1392, 446, 4.39)], .02, MATTE, 0)
box(Matrix(), at(1366, 620, 4.5), (.09, .07, .018), MATTE, .005)

# the MacBook: open the lid, swap its screen for our code
mac = load("macbook")
LID = {"Object_4", "Object_5", "Object_6", "Object_7", "Object_8", "Object_9", "Object_12"}
hinge = V((0, .099, .011))
for k, o in mac.items():
    if k in LID: o.data.transform(Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(-102), 4, "X") @ Matrix.Translation(-hinge))
mo = list(mac.values()); mn, mx = bounds(mo)
ld = 4.12
s = (xx(1040, ld) - xx(806, ld)) / (mx.x - mn.x)
M_ = Matrix.Translation(((xx(806, ld) + xx(1040, ld)) / 2, ld - .02, TOP + .002)) @ Matrix.Scale(s, 4) @ Matrix.Translation((-(mn.x + mx.x) / 2, -mn.y, -mn.z))
place(mo, M_)
scr = mac["Object_7"]; pts = [v.co.copy() for v in scr.data.vertices]
ztop = max(p.z for p in pts); zbot = min(p.z for p in pts)
tops = sorted([p for p in pts if p.z > (ztop + zbot) / 2], key=lambda p: p.x); bots = sorted([p for p in pts if p.z <= (ztop + zbot) / 2], key=lambda p: p.x)
right = (tops[1] - tops[0]).normalized(); down = (bots[0] - tops[0]).normalized()
bpy.data.objects.remove(scr); del mac["Object_7"]
code_on(tops[0] + V((0, -.004, 0)), right, down, (tops[1] - tops[0]).length, (bots[0] - tops[0]).length, CODE[:24])
tube([at(1022, 614, 4.4), at(1075, 612, 4.42), at(1112, 628, 4.45), at(1070, 636, 4.56)], .005, MATTE, 8)

# ---------------------------------------------------------------- keyboard, mouse, mug, notebook
kd0 = 3.985
kx0, kx1 = xx(835, kd0), xx(1070, kd0)
T = frame(((kx0 + kx1) / 2, kd0 + .085, TOP + .002), rx=.07)
box(T, (0, 0, .011), (kx1 - kx0, .165, .022), MATTE, .006)
kw = (kx1 - kx0 - .018) / 15
for r in range(5):
    x = -(kx1 - kx0) / 2 + .009
    widths = ([1] * 13 + [2], [1.5] + [1] * 12 + [1.5], [1.75] + [1] * 11 + [2.25], [2.25] + [1] * 10 + [2.75], [1.25, 1.25, 1.25, 6.25, 1.25, 1.25, 1.25, 1.25])[r]
    for j, w in enumerate(widths):
        box(T, (x + w * kw / 2, .06 - r * .03, .029), (w * kw - .004, .025, .016), KEYG if (j in (0, len(widths) - 1) or r == 4 and w < 2) else KEYC, .004)
        x += w * kw
def blob(c, rx, ry, rz, m):
    o = lathe(Matrix(), [(math.sin(a) , -math.cos(a)) for a in [i / 14 * math.pi for i in range(15)]], m, 40, False)
    o.data.transform(Matrix.Translation(c) @ scale3(rx, ry, rz))
    return o
md_ = 4.02
blob(V((xx(1171, md_), md_ + .06, TOP + .012)), (xx(1205, md_) - xx(1137, md_)) / 2, .072, .036, BLKS)
mc = V((xx(706, 4.14), 4.14, TOP)); r = (xx(734, 4.14) - xx(677, 4.14)) / 2; hh = zz(580, 4.14) - TOP - .012
cyl(Matrix(), mc + V((0, 0, .006)), r * 1.15, .012, WALNUTD, 40)
lathe(Matrix.Translation(mc + V((0, 0, .012))), [(r * .86, 0), (r, .012), (r, hh - .004), (r * .97, hh), (r * .9, hh - .002), (r * .88, .016), (0, .016)], MUG, 48, False)
cyl(Matrix(), mc + V((0, 0, .012 + hh - .014)), r * .885, .002, COFFEE, 40)
tube([mc + V((r * .95, 0, .012 + hh * .82)), mc + V((r * 1.55, 0, .012 + hh * .76)), mc + V((r * 1.62, 0, .012 + hh * .45)), mc + V((r * .95, 0, .012 + hh * .24))], .011, MUG, 10)
T = frame((xx(602, 4.02), 4.08, TOP), rz=-.22)
box(T, (0, 0, .006), (.27, .19, .012), LEATHER, .003); box(T, (0, 0, .019), (.262, .182, .014), PAGES, .001); box(T, (0, 0, .032), (.27, .19, .012), LEATHER, .003)
box(T, (.09, 0, .039), (.006, .192, .002), MATTE, .0008)
taper(T @ V((-.07, -.02, .046)), T @ V((.07, .025, .046)), .008, .007, BLKS)
cyl(T, (.07, .025, .046), .0075, .012, ALUM, 16, axis="x")

# ---------------------------------------------------------------- brass and black lamp
ldp = 4.22
base = V((xx(512, ldp), ldp, TOP))
lathe(Matrix.Translation(base), [(.108, 0), (.108, .03), (.095, .042), (.02, .044), (0, .044)], WALNUT, 56, False)
j1, j2, j3 = at(492, 598, ldp), at(492, 537, ldp), at(602, 385, ldp - .02)
tube([base + V((xx(492, ldp) - base.x, 0, .04)), j2], .012, MATTE, 0)
tube([j1, at(492, 570, ldp)], .014, BRASS, 0)
tube([j2, at(550, 448, ldp - .01), j3], .009, BRASS, 0)
for p in (j2, j3): cyl(Matrix(), p, .018, .03, BRASS, 24, axis="y")
before_shade = set(sc.collection.objects)
sc_ = V((xx(607, ldp - .03), ldp - .03, zz(440, ldp - .03)))
rr = (xx(729, ldp) - xx(487, ldp)) / 2
lathe(Matrix.Translation(sc_), [(rr, 0), (rr * 1.005, .006), (rr * .93, .026), (rr * .65, .058), (rr * .32, .084), (rr * .12, .095), (0, .097)], M("shade_black", "#171410", .3, .6), 72, False)
lathe(Matrix.Translation(sc_ + V((0, 0, .001))), [(rr * .985, 0), (rr * .9, .018), (rr * .6, .045), (0, .052)], M("shade_in", "#e8d8b4", .5, emit=1.6), 72, False)
lathe(Matrix.Translation(sc_ + V((0, 0, .09))), [(.03, 0), (.028, .028), (.012, .045), (0, .047)], BRASS, 32, False)
cyl(Matrix(), sc_ + V((0, 0, .012)), rr * .34, .008, M("bulb_hot", (1.0, .76, .42), .5, emit=9), 32)
L_ = bpy.data.lights.new("lamp", "AREA"); L_.shape, L_.size, L_.energy, L_.color = "DISK", rr * 1.5, 24, (1.0, .66, .33)
o = link(bpy.data.objects.new("lamp", L_)); o.location = sc_ + V((0, 0, -.004)); o.visible_camera = False
point(sc_ + V((0, 0, -.03)), 11, (1.0, .66, .36), .05)

# tip the whole shade toward the room
head = [o for o in sc.collection.objects if o not in before_shade]
tip = Matrix.Translation(sc_ + V((0, 0, .05))) @ Matrix.Rotation(math.radians(-17), 4, "X") @ Matrix.Translation(-(sc_ + V((0, 0, .05))))
bpy.context.view_layer.update()
for o_ in head: o_.matrix_world = tip @ o_.matrix_world

# ---------------------------------------------------------------- the chair
chair = load("aeron"); co_ = list(chair.values())
for k, o in chair.items():
    name = o.data.materials[0].name
    paint(o, BLK if "Graphite" not in name else M("frame_black", "#121214", .5, bump=.4, bscale=300))
def mesh_mat():
    m = bpy.data.materials.new("pellicle"); m.use_nodes = True; nt = m.node_tree; L = nt.links.new
    b = nt.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*lin("#0d0c0b"), 1); b.inputs["Roughness"].default_value = .6; b.inputs["Specular IOR Level"].default_value = .05
    geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Position"], sep.inputs[0])
    def math_(op, x, y=None):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((x, y)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    a = math_("GREATER_THAN", math_("FRACT", math_("MULTIPLY", sep.outputs["Z"], 85)), .45)
    c = math_("GREATER_THAN", math_("FRACT", math_("MULTIPLY", math_("ADD", sep.outputs["X"], sep.outputs["Y"]), 48)), .3)
    L(math_("SUBTRACT", 1, math_("MULTIPLY", math_("MULTIPLY", a, c), .65)), b.inputs["Alpha"])
    return m
MESH_ = mesh_mat()
for k in ("Object_14", "Object_16"): paint(chair[k], MESH_)
mn, mx = bounds(co_); seat = chair["Object_14"]; a_, b2_ = bounds([seat]); pivot = (a_ + b2_) / 2
s = 1.1 / (mx.z - mn.z)
place(co_, Matrix.Translation((xx(1292, 3.45), 3.45, .012)) @ Matrix.Rotation(math.radians(196), 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation((-pivot.x, -pivot.y, -mn.z)))

# ---------------------------------------------------------------- cork board
cd = D - .02
pbox(1482, 1933, 98, 411, cd, .02, CORK, .002)
for u0, u1, v0, v1 in ((1482, 1933, 98, 112), (1482, 1933, 397, 411), (1482, 1496, 112, 397), (1919, 1933, 112, 397)):
    pbox(u0, u1, v0, v1, cd - .022, .03, WALNUT, .004)
def pin(u, v): blob(at(u, v, cd - .014), .009, .009, .009, BRASS)
for r_, v0 in enumerate((137, 214)):
    for u0 in (1531, 1627, 1723):
        a = rnd(-.012, .012)
        T = Matrix.Translation(at(u0 + 42, v0 + 30, cd - .003)) @ Matrix.Rotation(a, 4, "Y")
        w, h = 84 * cd / F, 60 * cd / F
        box(T, (0, 0, 0), (w, .002, h), CARD, 0)
        for k in range(5): box(T, (0, -.0014, h * .22 - k * h * .14), (w * .94, .0004, .0012), RULE, 0)
        pin(u0 + 42, v0 + 3)
def scrap(poly, m, v_pin):
    obj("scrap", [at(u, v, cd - .004) for u, v in poly], [tuple(range(len(poly)))], m)
    pin(sum(p[0] for p in poly) / len(poly), v_pin)
scrap([(1857, 146), (1903, 141), (1916, 233), (1902, 228), (1889, 238), (1871, 236)], M("kraft", "#b8a482", .85, grain=.1), 148)
scrap([(1517, 302), (1583, 297), (1593, 378), (1571, 374), (1556, 384), (1525, 385), (1531, 360)], M("torn", "#c4b294", .85, grain=.12, bump=.5, bscale=120), 300)
scrap([(1608, 312), (1638, 312), (1638, 359), (1606, 357)], M("tag", "#5c5952", .7), 315)
scrap([(1818, 290), (1875, 292), (1873, 356), (1817, 354)], CARD, 292)
for k in range(1, 6):
    pbox(1819, 1873, 290 + k * 11, 290 + k * 11 + 1, cd - .0052, .0004, RULE, 0)
    pbox(1817 + k * 9.5, 1818 + k * 9.5, 292, 354, cd - .0053, .0004, RULE, 0)

# ---------------------------------------------------------------- low walnut bookcase and what's on it
bd = 4.3
bx0, bx1 = xx(1650, bd), xx(2085, bd)
def shelfboard(v, th=13): pbox(1650, 2085, v - th / 2, v + th / 2, bd, .3, WALNUT, .004)
for v in (590, 766, 930): shelfboard(v, 15)
for u0 in (1650, 1700 if False else 2068): pbox(u0, u0 + 17, 590, 936, bd, .3, WALNUT, .004)
pbox(1660, 2080, 590, 930, bd + .29, .012, WALNUTD, .001)
for u in (1697, 2040):
    taper((xx(u, bd), bd + .05, zz(933, bd)), (xx(u - 6 if u < 1800 else u + 6, bd), bd + .02, 0), .024, .012, WALNUTD)
    taper((xx(u, bd), bd + .26, zz(933, bd)), (xx(u, bd), bd + .28, 0), .022, .012, WALNUTD)
COVERS = ["#b9a888", "#c8bca0", "#2f3a48", "#6a2c1e", "#8a7a5c", "#3c4434", "#a8763c", "#d0c6b0", "#20242c"]
def bm_(i): return M("cover%d" % i, COVERS[i], .6, grain=.12, gscale=60, bump=.3, bscale=400)
def standing(u, u_end, v_floor, tall):
    while u < u_end - 6:
        w = rnd(12, 24); h = tall - rnd(0, 28); m = bm_(random.randrange(9))
        pbox(u, u + w - 2, v_floor - h, v_floor - 7, bd + .035, .19, m, .003)
        if random.random() < .6:
            for vv in (v_floor - h + 16, v_floor - 34): pbox(u + 2, u + w - 4, vv, vv + 3, bd + .0345, .001, PAGES, 0)
        u += w
standing(1716, 1900, 766, 142); standing(1714, 1796, 930, 142)
for k, (v, u0, u1) in enumerate(((930, 1793, 1968), (906, 1798, 1960), (883, 1795, 1950), (858, 1796, 1948))):
    m = bm_((0, 2, 7, 1)[k])
    pbox(u0, u1, v - 24, v - 8 if k == 0 else v - 2, bd + .03, .2, m, .003)
    pbox(u0 + 4, u1 - 2, v - 20, v - 12 if k == 0 else v - 6, bd + .028, .01, PAGES, .001)
bc = V((xx(1742, bd + .1), bd + .12, zz(583, bd)))
lathe(Matrix.Translation(bc), [(.032, 0), (.036, .012), (.066, .055), (.069, .08), (.063, .08), (.058, .06), (.0, .025)], STONE, 48, False)
pbox(1806, 1955, 541, 583, bd + .05, .16, WALNUT, .006); pbox(1806, 1955, 556, 558, bd + .049, .002, MATTE, 0)
pc = V((xx(2012, bd + .12), bd + .14, zz(583, bd)))
lathe(Matrix.Translation(pc), [(.062, 0), (.08, .02), (.082, .135), (.074, .14), (.07, .12), (0, .115)], M("pot", "#c2b49a", .5, wear=("#6a5a44", .5), wscale=70), 48, False)
def heart(p, size, yaw, tilt):
    T = Matrix.Translation(p) @ Euler((tilt, rnd(-.35, .35), yaw)).to_matrix().to_4x4()
    half = [(0, 0), (.16, .34), (.42, .46), (.7, .36), (.92, .14), (1.08, 0)]
    vs = [T @ V((x * size, -y * size, .06 * size * (y * 2))) for x, y in half] + [T @ V((x * size, y * size, .06 * size * (y * 2))) for x, y in half[1:-1]] + [T @ V((.45 * size, 0, -.05 * size))]
    n = len(half); c = len(vs) - 1
    ring = list(range(n)) + list(range(len(vs) - 2, n - 1, -1))
    finish(obj("leaf", vs, [(c, ring[i], ring[(i + 1) % len(ring)]) for i in range(len(ring))], LEAF), 60)
def leaf_at(u, v, d, size): heart(at(u, v, d), size * rnd(.85, 1.15), rnd(-2.9, 2.9), rnd(.5, 1.5))
for u, v in ((1900, 470), (1935, 430), (1975, 412), (2020, 405), (2045, 440), (1960, 455), (2000, 480), (1915, 500), (1990, 505), (2040, 500), (1945, 480), (2025, 462)):
    d = bd + rnd(0, .14)
    tube([pc + V((0, 0, .12)), at((u + 2012) / 2, v - 8, d), at(u, v, d)], .0035, STEM, 6)
    leaf_at(u, v, d, .09)
vine = [at(2010, 505, bd), at(2038, 600, bd - .05), at(2010, 640, bd - .06), at(1975, 665, bd - .06), at(2030, 700, bd - .05), at(2005, 760, bd - .04), at(2034, 800, bd - .04)]
tube(vine, .004, STEM, 10)
for u, v, sz in ((2035, 580, .07), (2000, 632, .075), (1968, 668, .085), (2030, 690, .06), (2046, 722, .05), (2004, 758, .075), (2030, 800, .06)):
    leaf_at(u, v, bd - .07, sz)

# ---------------------------------------------------------------- cables
tube([at(790, 700, 4.35), at(782, 850, 4.4), at(735, 965, 4.45), at(760, 1000, 4.45), at(900, 1018, 4.5), at(1100, 1020, 4.52)], .006, MATTE, 10)
tube([at(300, 1012, 4.55), at(560, 1020, 4.55), at(800, 1012, 4.56), at(1400, 1016, 4.55)], .005, MATTE, 8)

# ---------------------------------------------------------------- light
area((-.6, 1.3, 2.3), (.1, 4.2, .7), 30, (1.0, .74, .52), 1.3)              # warm room light from behind us
area((1.8, 2.8, 2.4), (.8, 4.6, .8), 8, (1.0, .72, .48), .8)
area(at(860, 100, D - .12), at(860, 700, 3.0), 3.0, (.36, .52, 1.0), .7)     # blue hour through the window
point(at(1220, 560, 4.15), .7, (.5, .68, 1.0), .2)                            # screen glow on the desk
area((0, 2.2, 1.2), (0, 3.6, 0), 6, (1.0, .72, .48), .9)                      # lift off the floor and rug
for o_ in sc.collection.objects:                                              # no lamp should show up in the window glass
    if o_.type == "LIGHT" and o_.data.type == "AREA": o_.visible_transmission = o_.visible_glossy = False
render(4.1, 4.0)
