"""The whole block: every brick, cornice, door and stoop, seen through the street photo's camera.
Run:  blender -b --disable-autoexec -P block.py -- OUT.png [SCALE] [SAMPLES]
Transparent wherever the photo should show (sky, road, far corner). Camera, materials and helpers come from house.py."""
src = open("/Users/zak/src/site-redesign/blender/house.py").read()
exec(src[:src.index("# ---------------------------------------------------------------- openings")])
G = json.load(open(ROOT + "street/grid.json"))
from mathutils import noise as mnoise

def rnd(a, b):
    return random.uniform(a, b)

# ================================================================ materials shared by the block
def attr_mat(name, rough, grain, scale):
    """colour comes from a per-face attribute painted in Python; fine speckle and bump on top"""
    m, nt, b = new_mat(name)
    a = node(nt, "ShaderNodeAttribute", attribute_name="tone")
    pos = position(nt)
    col = mix(nt, a.outputs["Color"], ramp(nt, noise(nt, pos, scale, 4), [(.3, .72), (.7, 1.25)]), 1.0, "MULTIPLY")
    col = mix(nt, col, ramp(nt, noise(nt, pos, scale * .12, 3), [(.35, .86), (.68, 1.1)]), 1.0, "MULTIPLY")
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bump(nt, b, noise(nt, pos, scale * .9, 5), grain, .006)
    return m

BRICKS = attr_mat("bricks", .84, .55, 60)
occlude(BRICKS, .05, .6)
MORTARL = stone("mortar_light", (.235, .20, .155), (.12, .10, .08), 14, .93, .5)
occlude(MORTARL, .03, .55)
MARBLE_DIRTY = stone("marble_low", (.36, .33, .26), (.19, .17, .13), 6, .5, .2, veins=(.14, .14, .14))
GRANITE = stone("granite_step", (.24, .22, .175), (.11, .10, .08), 8, .75, .5)
for m_ in (MARBLE_DIRTY, GRANITE):
    occlude(m_, .09, .42)
RUST = paint("rusty_iron", (.028, .016, .010), .6, .5, .4)
TIN = paint("galv", (.20, .20, .185), .45, .5, .5)

# ================================================================ geometry collector for thousands of small solids
class Batch:
    def __init__(self):
        self.v, self.f, self.c = [], [], []
    def chamfered(self, s0, s1, z0, z1, d0, d1, ch, col, jitter=0.0):
        """a brick or block: back at d0, face at d1 with a chamfer"""
        n = len(self.v)
        tilt = [rnd(-jitter, jitter) for _ in range(4)]
        ring = lambda i, d, t: [(s0 + i, z0 + i, d + t[0]), (s1 - i, z0 + i, d + t[1]), (s1 - i, z1 - i, d + t[2]), (s0 + i, z1 - i, d + t[3])]
        for r in (ring(0, d0, (0, 0, 0, 0)), ring(0, d1 - ch, tilt), ring(ch, d1, tilt)):
            self.v += [P(s, z, d) for s, z, d in r]
        for a in (0, 4):
            for k in range(4):
                j = (k + 1) % 4
                self.f.append((n + a + k, n + a + j, n + a + 4 + j, n + a + 4 + k))
                self.c.append(col)
        self.f.append((n + 8, n + 9, n + 10, n + 11))
        self.c.append(col)
    def make(self, name, mat):
        o = mesh_obj(name, self.v, self.f, mat)
        layer = o.data.color_attributes.new("tone", "FLOAT_COLOR", "CORNER")
        i = 0
        for poly, col in zip(o.data.polygons, self.c):
            for _ in poly.vertices:
                layer.data[i].color = (*col, 1)
                i += 1
        return o

bricks = Batch()
BL, BH, J = .203, .060, .009

def smooth(x, z, k, seed):
    return mnoise.noise(Vector((x * k, z * k * 1.4, seed)))

def lay_bricks(s0, s1, z0, z1, holes, base, stains, look):
    """clipped around openings. Variation at four scales: broad drifts of colour, clusters from one firing,
    patches of newer work, and each brick on its own; a header course every few rows, as old party-wall fronts have."""
    bl, bh, j_, headers, seed = look
    patches = [(rnd(s0, s1 - .5), rnd(z0, z1 - .4), rnd(.35, 1.3), rnd(.14, .7), random.choice((1.35, .72, 1.18))) for _ in range(random.randint(2, 4))]
    row, z = 0, z0
    while z < z1 - .012:
        top = min(z + bh, z1)
        head = headers and row % headers == headers - 1
        x = s0 - rnd(0, bl) if head else s0 - (row % 2) * (bl + j_) / 2 - rnd(0, .02)
        wob = smooth(row * .37, 0, 1.0, seed) * .004
        while x < s1:
            length = (bl / 2 - j_ / 2 if head else bl) * rnd(.95, 1.05)
            a, b = max(x, s0), min(x + length, s1)
            x += length + j_ * rnd(.7, 1.35)
            if b - a < .025:
                continue
            spans = [(a, b)]
            for h0, h1, hz0, hz1 in holes:
                if top <= hz0 + .004 or z >= hz1 - .004:
                    continue
                nxt = []
                for p, q in spans:
                    if q <= h0 or p >= h1:
                        nxt.append((p, q))
                        continue
                    if h0 - p > .025:
                        nxt.append((p, h0 - .003))
                    if q - h1 > .025:
                        nxt.append((h1 + .003, q))
                spans = nxt
            for p, q in spans:
                m = (p + q) / 2
                grey = sum(base) / 3
                col = [(c * .93 + grey * .07) * .95 for c in base]
                # broad drift: some areas fired orange, some plum-brown
                drift = smooth(m, z, .55, seed) + .5 * smooth(m, z, 1.5, seed + 3)
                col = [col[0] * (1 + .24 * drift), col[1] * (1 + .46 * drift), col[2] * (1 + .12 * drift)]
                # clusters
                v = 1 + .34 * smooth(m, z, 3.4, seed + 7)
                # the single brick
                v *= math.exp(random.gauss(0, .135))
                roll = random.random()
                if roll < (.34 if head else .085):
                    col = [col[0] * .44, col[1] * .52, col[2] * .80]          # clinker: dark, faintly blue
                elif roll > .955:
                    col = [col[0] * 1.28, col[1] * 1.55, col[2] * 1.60]        # soft salmon
                elif roll > .87:
                    col = [col[0] * 1.30, col[1] * 1.12, col[2] * .80]         # orange
                for ps, pz, pw, ph, tone in patches:
                    if ps < m < ps + pw + .05 * math.sin(row) and pz < z < pz + ph:
                        col = [col[0] * tone, col[1] * tone * (1.1 if tone > 1 else 1), col[2] * tone]
                col = [c * v for c in col]
                soot = 1 + .24 * smooth(m, z, .9, seed + 11) + .12 * smooth(m, z, 3, 9)
                soot *= .74 + .26 * min(1, max(0, (z - .4) / 2.0))
                for c0, c1, ztop, reach in stains:                             # run-off under sills and the cornice
                    if c0 - .03 < m < c1 + .03 and ztop - reach < z < ztop:
                        streak = max(0, mnoise.noise(Vector((m * 14, z * .7, 3))) + .45)
                        soot *= 1 - .42 * streak * (1 - (ztop - z) / reach)
                col = [c * soot for c in col]
                salt = max(0, smooth(m, z, 1.9, seed + 19) - .34) * (1.6 if z < 3.2 else .7)   # white bloom
                if salt:
                    k = min(.55, salt * random.random() * 2)
                    col = [c * (1 - k) + .30 * k for c in col]
                wear = smooth(m, z, 2.6, base[0] * 71)
                if random.random() < .018:
                    depth, ch = .001, .003                                     # spalled face
                    col = [c * 1.25 for c in col]
                else:
                    depth, ch = .009 + rnd(-.003, .0032) + .002 * wear, rnd(.0028, .0065)
                nick = lambda: rnd(0, .0032) if random.random() < .18 else rnd(0, .0011)
                bricks.chamfered(p + nick(), q - nick(), z + wob + nick() * .6, top + wob - nick() * .6, -.004, depth, ch, col, .0028)
        z += bh + j_
        row += 1

MORTAR_PATCH = [stone("repoint_pale", (.36, .32, .25), (.24, .21, .16), 18, .93, .5), stone("repoint_dark", (.10, .085, .065), (.05, .04, .03), 18, .93, .5)]

def repoint(s0, s1, z0, z1, holes):
    """newer or dirtier mortar in places; only shows in the joints"""
    for _ in range(9):
        a, c = rnd(s0, s1 - .3), rnd(z0, z1 - .3)
        w, h = rnd(.25, 1.1), rnd(.12, .6)
        b, e = min(a + w, s1), min(c + h, z1)
        if not any(a < h1 and b > h0 and c < hz1 and e > hz0 for h0, h1, hz0, hz1 in holes):
            wall(a, b, c, e, [], random.choice(MORTAR_PATCH), d=.0015, name="repoint")

# ================================================================ pieces
Z_ROOF, Z_EAVE = 8.12, 8.90                          # underside and top of every cornice
LEVELS = {"door": (1.46, 4.49), "ground": (2.50, 4.49), "upper": (5.74, 7.72), "cellar": (.40, 1.28)}

def opening(key):
    """left and right come from the facade grid; heights are the same for every house"""
    pts = [sz(u, v) for u, v in G[key]]
    z0, z1 = LEVELS["door" if key[0] == "d" else "ground" if key[0] == "g" else "upper"]
    return [(pts[0][0] + pts[3][0]) / 2, (pts[1][0] + pts[2][0]) / 2, z0, z1]

def img_rect(u0, u1, v0, v1):
    return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]

def worn_stone(s0, s1, z0, z1, d0, d1, mat):
    """a stone block with slightly irregular, softened edges"""
    o = box(s0, s1, z0, z1, d0, d1, mat, .01)
    sub = o.modifiers.new("sub", "SUBSURF")
    sub.subdivision_type = "SIMPLE"
    sub.levels = sub.render_levels = 4
    tex = bpy.data.textures.get("chip") or bpy.data.textures.new("chip", "CLOUDS")
    tex.noise_scale = .09
    d = o.modifiers.new("chip", "DISPLACE")
    d.texture, d.strength, d.mid_level = tex, .009, .5
    d.texture_coords = "GLOBAL"
    return o

def rockface(s0, s1, z0, z1, mat, margin=.035, d=.045):
    """a quarried block: drafted flat margin, rough split face standing proud"""
    nx, nz = max(4, int((s1 - s0) / .035)), max(4, int((z1 - z0) / .035))
    verts, faces = [], []
    seed_ = rnd(0, 90)
    for j in range(nz + 1):
        z = z0 + (z1 - z0) * j / nz
        for i in range(nx + 1):
            s = s0 + (s1 - s0) * i / nx
            edge = min(s - s0, s1 - s, z - z0, z1 - z)
            f = min(1.0, max(0.0, (edge - margin * .5) / margin))
            n = mnoise.fractal(Vector((s * 6.5 + seed_, z * 8.0, seed_)), 1.0, 2.1, 4)
            out = d + f * (.022 + .026 * n) - (.008 if edge < .006 else 0)
            verts.append(P(s, z, out))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            faces.append((a, a + 1, a + nx + 2, a + nx + 1))
    mesh_obj("rock", verts, faces, mat)

def dressing(h, lintel, sill=True):
    s0, s1, z0, z1 = h
    worn_stone(s0 - .11, s1 + .11, z1 + .004, z1 + .215, -.04, .04, lintel)
    if sill:
        worn_stone(s0 - .10, s1 + .10, z0 - .12, z0, -.14, .095, lintel)
        box(s0 - .08, s1 + .08, z0 - .145, z0 - .12, -.02, .045, lintel, .006)

def interior(name, key, strength, tint=(1, 1, 1)):
    t = photo_mat(name, strength, tint)
    t.node_tree.nodes["Image Texture"].image = window_src
    return t

window_src = bpy.data.images.load(ROOT + "street/plate_grid.png")
LIT = {"C1": 1.2, "gC": 1.18, "A1": .6}
SOURCE = {"F1": "E0", "gF": "gE", "F0": "E1", "G1": "G0"}      # these have the utility pole in front of them in the photo

def window(key, h, frame, kind):
    s0, s1, z0, z1 = h
    f = .06
    box(s0 - .005, s1 + .005, z1 - .012, z1 + .004, -.17, -.02, frame, .004)          # head trim
    for a, b, c, e in ((s0, s0 + f, z0, z1), (s1 - f, s1, z0, z1), (s0 + f, s1 - f, z1 - f, z1), (s0 + f, s1 - f, z0, z0 + f * .8)):
        box(a, b, c, e, -.17, -.055, frame, .007)
        box(a + .012, b - .012, c + .012, e - .012, -.06, -.044, frame, .004)
    zm = z0 + (z1 - z0) * .49
    for a, b, c, e, d in ((s0 + f, s1 - f, zm - .02, z1 - f, -.085), (s0 + f, s1 - f, z0 + f * .8, zm + .025, -.11)):
        r = .04
        for p, q, u, v in ((a, a + r, c, e), (b - r, b, c, e), (a + r, b - r, e - r, e), (a + r, b - r, c, c + r * 1.25)):
            box(p, q, u, v, d - .035, d, frame, .004)
        if kind == "six" and b - a > .5:
            box((a + b) / 2 - .012, (a + b) / 2 + .012, c + r, e - r, d - .03, d - .008, frame, .003)
        mesh_obj("pane", [P(a + r, c + r, d - .018), P(b - r, c + r, d - .018), P(b - r, e - r, d - .018), P(a + r, e - r, d - .018)],
                 [(0, 1, 2, 3)], GLASS)
    box((s0 + s1) / 2 - .035, (s0 + s1) / 2 + .035, zm - .005, zm + .03, -.085, -.068, BRASS, .006)      # sash lock
    source = SOURCE.get(key, key)
    strength = LIT.get(key, rnd(.36, .55))
    photo_plane(G[source], s0, s1, z0, z1, -.2, interior("in_" + key, source, strength, (1, .97, .92) if key in LIT else (1, 1, 1)), 6)

def aircon(h):
    s0, s1, z0, _ = h
    mid, w = (s0 + s1) / 2, min(.66, (s1 - s0) * .74)
    a, b = mid - w / 2, mid + w / 2
    top = z0 + .40
    box(a, b, z0 + .005, top, -.12, .20, TIN, .018)
    box(a + .04, b - .04, z0 + .05, top - .05, .198, .202, IRON, 0)
    for i in range(9):
        z = z0 + .065 + i * .033
        box(a + .045, b - .045, z, z + .017, .196, .214, TIN, .002)
    box(mid - .008, mid + .008, z0 + .05, top - .05, .2, .22, TIN, .002)
    for x in (s0, b):                                        # accordion side fillers
        x1 = a if x == s0 else s1
        for i in range(int((x1 - x) / .03)):
            box(x + i * .03, x + i * .03 + .02, z0, top - .03, -.09, -.05 + (i % 2) * .012, FRAME, .002)
    for x in (a + .08, b - .1):
        tube([P(x, z0 - .01, .15), P(x, z0 - .2, 0.02)], .011, RUST, res=2)

def ball(s, z, d, r, mat, seg=16):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2 + 2, radius=r)
    me = bpy.data.meshes.new("ball")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    o = link(bpy.data.objects.new("ball", me))
    o.location = P(s, z, d)
    return o

def ring(s, z, d, rx, rz, radius, mat, a0=0.0, a1=2 * math.pi, n=40):
    tube([P(s + rx * math.cos(a0 + (a1 - a0) * i / n), z + rz * math.sin(a0 + (a1 - a0) * i / n), d) for i in range(n + 1)], radius, mat, res=3)

def pane(s0, s1, z0, z1, d, mat, name="pane"):
    return mesh_obj(name, [P(s0, z0, d), P(s1, z0, d), P(s1, z1, d), P(s0, z1, d)], [(0, 1, 2, 3)], mat)

def moulding(r, d, mat, w=.026):
    p, q, u, v = r
    for x0, x1, y0, y1 in ((p - w, p, u - w, v + w), (q, q + w, u - w, v + w), (p, q, v, v + w), (p, q, u - w, u)):
        box(x0, x1, y0, y1, d - .012, d + .022, mat, .011)

def raised(r, d, mat):
    moulding(r, d, mat)
    box(r[0] + .03, r[1] - .03, r[2] + .03, r[3] - .03, d - .02, d + .014, mat, .016)

# ================================================================ doors
def paint_wood(name, color, rough=.34):
    m, nt, b = new_mat(name)
    pos = position(nt)
    mp = node(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (22, 22, 1.4)
    nt.links.new(pos, mp.inputs["Vector"])
    col = mix(nt, color, tuple(c * .55 for c in color), ramp(nt, noise(nt, mp.outputs[0], 1.0, 5), [(.42, 0), (.66, 1)]))
    nt.links.new(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    bump(nt, b, noise(nt, mp.outputs[0], 2.0, 3), .12, .004)
    occlude(m, .06, .4)
    return m

def seen(verts):
    return [(u / W, 1 - v / H) for u, v in (project(p) for p in verts)]

def door(h, style, color, frame, glow=False):
    s0, s1, z0, z1 = h
    mat = paint_wood("door_" + style, color)
    j = .075
    zt = z1 - (z1 - z0) * .215
    for a, b, c, e in ((s0, s0 + j, z0, z1), (s1 - j, s1, z0, z1), (s0 + j, s1 - j, z1 - j, z1), (s0 + j, s1 - j, zt - .05, zt + .05)):
        box(a, b, c, e, -.16, -.03, frame, .009)
        box(a + .018, b - .018, c + .018, e - .018, -.035, -.016, frame, .006)
    box(s0 + j, s1 - j, zt - .068, zt - .045, -.16, -.012, frame, .006)
    for a, b, c, e in ((s0 + j, s0 + j + .035, zt + .05, z1 - j), (s1 - j - .035, s1 - j, zt + .05, z1 - j),
                       (s0 + j, s1 - j, z1 - j - .035, z1 - j), (s0 + j, s1 - j, zt + .05, zt + .085)):
        box(a, b, c, e, -.15, -.09, mat, .004)
    night = None
    if glow:
        pane(s0 + j, s1 - j, zt, z1, -.14, frosted("transom_glass", (.92, .33, .045), .8))
    else:
        night = interior("tr_" + style, "B1", .22)
        photo_plane(G["E0"], s0 + j, s1 - j, zt + .05, z1 - j, -.14, night, 14)
        pane(s0 + j, s1 - j, zt, z1, -.12, GLASS)
    a, b, top = s0 + j + .006, s1 - j - .006, zt - .068
    mid, ht = (a + b) / 2, top - z0
    box(a, b, z0 + .02, top, -.16, -.11, mat, .004)
    st = .13
    knob_s = b - .072

    def lower_pair(z_hi):
        for r in ([a + st, mid - .04, z0 + .19, z_hi], [mid + .04, b - st, z0 + .19, z_hi]):
            raised(r, -.105, mat)

    if style == "lit":                                       # ours: tall frosted light over two panels
        light_ = [a + st, b - st, z0 + ht * .47, top - .15]
        pane(*light_, -.104, frosted("door_glass", (.88, .33, .048), .68))
        moulding(light_, -.11, mat)
        lower_pair(z0 + ht * .34)
    elif style == "sunburst":
        cx, cz = b - st * .7, z0 + ht * .55
        photo_plane(G["E1"], a + st, b - st, cz, top - .14, -.1, interior("sun", "E1", .3), 10)
        for k in range(7):
            ang = math.radians(92 + k * 14.5)
            end = (cx + math.cos(ang) * 1.3, cz + math.sin(ang) * 1.3)
            t = min(1.0, (top - .14 - cz) / max(1e-4, end[1] - cz), (cx - a - st) / max(1e-4, cx - end[0]))
            tube([P(cx, cz, -.092), P(cx + (end[0] - cx) * t, cz + (end[1] - cz) * t, -.092)], .017, mat, res=3)
        ring(cx, cz, -.092, .13, .13, .024, mat, math.pi / 2, math.pi, 16)
        moulding([a + st, b - st, cz, top - .14], -.11, mat)
        lower_pair(z0 + ht * .45)
    elif style == "roundel":                                 # oval light under a carved hood
        cz, rx, rz = z0 + ht * .73, (b - a) * .26, ht * .13
        verts = [P(mid + rx * math.cos(k / 36 * 2 * math.pi), cz + rz * math.sin(k / 36 * 2 * math.pi), -.104) for k in range(36)]
        mesh_obj("oval", verts, [tuple(range(36))], interior("oval", "B0", .5), seen(verts))
        ring(mid, cz, -.092, rx + .02, rz + .02, .026, mat)
        ring(mid, cz, -.096, rx + .065, rz + .065, .016, mat)
        ring(mid, cz + .02, -.092, rx + .12, rz + .11, .024, mat, math.radians(25), math.radians(155), 24)
        for sx in (-1, 1):
            box(mid + sx * (rx + .1) - .03, mid + sx * (rx + .1) + .03, cz - .02, cz + .12, -.11, -.075, mat, .012)
        lower_pair(z0 + ht * .50)
    elif style == "keyhole":                                 # arched keyhole light, oiled wood
        cz, r = z0 + ht * .76, (b - a) * .22
        pts = [(mid + r * math.cos(t), cz + r * math.sin(t)) for t in [math.radians(-55 + i * 10) for i in range(30)]]
        pts = [(mid + r * .62, z0 + ht * .45)] + pts + [(mid - r * .62, z0 + ht * .45)]
        verts = [P(x, z, -.104) for x, z in pts]
        mesh_obj("keyglass", verts, [tuple(range(len(verts)))], interior("key", "E1", .45), seen(verts))
        tube(verts + verts[:1], .022, mat, res=3)
        outer = [Vector(v) for v in verts]
        c = sum(outer, Vector()) / len(outer)
        tube([v + (v - c).normalized() * .055 + OUTN * .006 for v in outer + outer[:1]], .014, mat, res=3)
        lower_pair(z0 + ht * .33)
    elif style == "six":
        for row0, row1 in ((.09, .36), (.45, .76), (.82, .93)):
            for r in ([a + st, mid - .04, z0 + ht * row0, z0 + ht * row1], [mid + .04, b - st, z0 + ht * row0, z0 + ht * row1]):
                raised(r, -.105, mat)
    elif style == "tofani":                                  # South Philly: round window in a stepped frame
        cz, r = z0 + ht * .74, (b - a) * .25
        verts = [P(mid + r * math.cos(k / 32 * 2 * math.pi), cz + r * math.sin(k / 32 * 2 * math.pi), -.104) for k in range(32)]
        mesh_obj("round", verts, [tuple(range(32))], interior("round", "D0", .5), seen(verts))
        for rr, rad in ((r + .012, .02), (r + .06, .012)):
            ring(mid, cz, -.094, rr, rr, rad, mat)
        for ang in (0, 90):
            dx, dz = math.cos(math.radians(ang)) * r, math.sin(math.radians(ang)) * r
            tube([P(mid - dx, cz - dz, -.092), P(mid + dx, cz + dz, -.092)], .01, mat, res=2)
        for i, inset in enumerate((0, .05, .1)):
            moulding([a + st - .02 + inset, b - st + .02 - inset, z0 + .2 + inset, z0 + ht * .5 - inset], -.108 + i * .004, mat, .02)

    zs = z0 + ht * .405
    if style in ("lit", "six", "keyhole"):
        box(mid - .19, mid + .19, zs - .045, zs + .045, -.11, -.088, BRASS, .008)
        box(mid - .15, mid + .15, zs - .012, zs + .012, -.092, -.085, IRON, .003)
    box(knob_s - .028, knob_s + .028, z0 + .9, z0 + 1.14, -.11, -.094, BRASS, .006)
    ball(knob_s, z0 + .98, -.055, .036, BRASS)
    ball(knob_s, z0 + 1.28, -.092, .028, BRASS)
    for x, y in ((knob_s, z0 + .9), (knob_s, z0 + 1.14)):
        ball(x, y, -.09, .007, BRASS, 8)
    box(a + .01, b - .01, z0 + .03, z0 + .15, -.11, -.1, TIN if style in ("sunburst", "six") else BRASS, .004)   # kick plate
    worn_stone(s0, s1, z0 - .03, z0 + .03, -.16, .07, LIMESTONE)

# ================================================================ stoops and rails
def stoop(h, mat, side=.12, lean=.012):
    top_z = h[2]
    risers = max(3, round(top_z / .2))
    rise = top_z / risers
    a, b = h[0] - side, h[1] + side
    tread, land = .232, .30
    for i in range(risers):
        top = top_z - i * rise
        out = land + i * tread
        g = lean * i
        low = mat if i < risers - 2 else (MARBLE_DIRTY if mat == MARBLE else mat)
        box(a - g, b + g, max(0, top - rise), top - .045, -.02, out, low, .009)
        x = a - g - .018                                      # treads in two or three stones, with a hairline joint
        cuts = sorted([x, b + g + .018, x + (b - a) * rnd(.32, .68)])
        for p, q in zip(cuts, cuts[1:]):
            worn_stone(p + .002, q - .002, top - .048, top, -.02, out + .03, low)
    return (a, b, risers, rise, land + (risers - 1) * tread, top_z, land, tread)

def spiral(c, up, out, r0, turns, mat, radius, n=34, start=0.0):
    pts = []
    for i in range(n + 1):
        t = i / n
        a = start + t * turns * 2 * math.pi
        r = r0 * (1 - .82 * t)
        pts.append(c + Vector((0, 0, up * r * math.cos(a))) + OUTN * (out * r * math.sin(a)))
    tube(pts, radius, mat, res=2)

def rail(info, s, lean, style):
    a, b, risers, rise, foot, top_z, land, tread = info
    h = .88
    top_d, bot_d = .05, foot - .08
    z_top, z_bot = top_z + h, rise + h - .04
    def at(t, drop=0.0):
        return P(s + lean * t, z_top + (z_bot - z_top) * t - drop, top_d + .2 + (bot_d - top_d - .2) * t)
    def floor(t):
        d = top_d + .2 + (bot_d - top_d - .2) * t
        step = min(risers - 1, max(0, int((d - land) / tread + 1)))
        return top_z - step * rise
    def post(t, r=.02):
        p = at(t)
        tube([Vector((p.x, p.y, floor(t))), p], r, IRON, res=3)
        box(s + lean * t - .04, s + lean * t + .04, floor(t), floor(t) + .014, top_d + .2 + (bot_d - top_d - .2) * t - .04,
            top_d + .2 + (bot_d - top_d - .2) * t + .04, IRON, .003)
    curl = []
    end = at(1)
    for k in range(1, 15):
        t = k / 14 * math.pi * 1.6
        r = .085 * (1 - k / 22)
        curl.append(end + OUTN * (math.sin(t) * r) + Vector((0, 0, -(1 - math.cos(t)) * r)))
    hand = [P(s, z_top, top_d)] + [at(i / 12) for i in range(13)] + curl
    ball(s, z_top, top_d, .035, IRON)
    if style == "pipe":
        tube(hand, .027, TIN)
        post(.03, .022)
        post(.5, .022)
        post(1, .024)
        return
    tube(hand, .022, IRON)
    tube(hand[:-14], .008, IRON)
    tube([at(i / 12, h - .14) for i in range(13)], .012, IRON)
    if style == "scrollwork":                                  # big cast-iron S curves
        post(0)
        post(1)
        for k, t in enumerate((.25, .6, .92)):
            p = at(t)
            z_floor = floor(t)
            c = Vector((p.x, p.y, (p.z + z_floor) / 2))
            half = (p.z - z_floor) / 2
            up = Vector((0, 0, 1))
            tube([c + up * (half * u) + OUTN * (math.sin(u * math.pi) * .09) for u in [i / 10 - .5 for i in range(21)] if True], .016, IRON, res=3) if False else None
            tube([c + up * (half * .9 * (i / 12 - 1)) * 1.0 + up * half * .45 + OUTN * (math.sin(i / 12 * math.pi - math.pi / 2) * .07) for i in range(13)], .016, IRON, res=3)
            spiral(c + up * half * .45, 1, 1, .16, 1.6, IRON, .016)
            spiral(c - up * half * .45, -1, -1, .16, 1.6, IRON, .016)
        return
    n = 13
    for k in range(n + 1):
        t = k / n
        if k in (0, n):
            post(t)
            continue
        p = at(t)
        q = Vector((p.x, p.y, floor(t)))
        tube([q, p], .0105, IRON, res=2)
        ball_at = p.lerp(q, .08)
        if style == "plain" and k % 3 == 0:
            ball(s + lean * t, ball_at.z, top_d + .2 + (bot_d - top_d - .2) * t, .02, IRON, 8)
        if k in (4, 9) and style in ("scroll", "heart"):
            c = p.lerp(q, .5)
            for sign in (1, -1):
                if style == "scroll":
                    spiral(c + Vector((0, 0, sign * .09)), -sign, sign, .085, 1.3, IRON, .008)
                else:                                          # hearts
                    pts = []
                    for i in range(21):
                        w = i / 20 * math.pi
                        x = .085 * (math.sin(w) ** 1) * (1 + .35 * math.sin(2 * w))
                        y = .12 * (-math.cos(w)) + .02 * math.sin(3 * w)
                        pts.append(c + OUTN * (sign * x) + Vector((0, 0, y)))
                    tube(pts, .008, IRON, res=2)

# ================================================================ cornices
def profile(s0, s1, pts, mat, bevel=.006):
    n = len(pts)
    verts = [P(s, z, d) for s in (s0, s1) for d, z in pts]
    faces = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    faces += [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))]
    o = mesh_obj("profile", verts, faces, mat)
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    md = o.modifiers.new("b", "BEVEL")
    md.width, md.segments, md.limit_method = bevel, 2, "ANGLE"
    return o

def ease(a, b, n=6, bulge=0.0):
    """an S-curve from (d,z) a to b"""
    out = []
    for i in range(1, n + 1):
        t = i / n
        s = t * t * (3 - 2 * t)
        out.append((a[0] + (b[0] - a[0]) * s + bulge * math.sin(math.pi * t), a[1] + (b[1] - a[1]) * t))
    return out

def cornice(s0, s1, zc, zt, mat, count, style):
    ht = zt - zc
    Z = lambda f: zc + ht * f
    profile(s0, s1, [(0, Z(-.03)), (.085, Z(-.03)), (.095, Z(0))] + ease((.095, Z(0)), (.05, Z(.12)), 6, .02) + [(0, Z(.12))], mat)
    profile(s0, s1, [(0, Z(.12)), (.055, Z(.12)), (.055, Z(.61)), (0, Z(.61))], mat)
    crown = [(0, Z(.61)), (.12, Z(.61)), (.13, Z(.65))] + ease((.13, Z(.65)), (.31, Z(.70)), 5, .012) + [(.31, Z(.80)), (.345, Z(.81))]
    crown += ease((.345, Z(.81)), (.42, Z(.95)), 8, -.016) + [(.43, Z(.955)), (.43, Z(.99)), (0, Z(.99))]
    profile(s0, s1, crown, mat, .004)
    box(s0, s1, Z(.99), Z(1.035), -.05, .45, TIN, .006)                       # flashing
    box(s0, s1, Z(.585), Z(.61), 0, .14, mat, .006)
    xs = [s0 + .13 + i * (s1 - s0 - .26) / (count - 1) for i in range(count)]
    for x in xs:
        outline = [(0, Z(.02))] + [(.07, Z(.02))] + ease((.07, Z(.02)), (.125, Z(.13)), 6, .02) + ease((.125, Z(.13)), (.065, Z(.27)), 7)
        outline += ease((.065, Z(.27)), (.17, Z(.46)), 8, -.02) + ease((.17, Z(.46)), (.30, Z(.56)), 6, .02) + [(.31, Z(.61)), (.31, Z(.68)), (0, Z(.68))]
        profile(x - .062, x + .062, outline, mat)
        profile(x - .026, x + .026, [(d + .02 if d else 0, z) for d, z in outline], mat, .005)
        for side in (-.066, .066):                                               # carved volutes on the cheeks
            for cz, cd, r in ((Z(.55), .235, ht * .075), (Z(.14), .062, ht * .06)):
                pts = [P(x + side, cz + r * (1 - .8 * i / 30) * math.sin(i / 30 * 3.6 * math.pi),
                         cd + r * (1 - .8 * i / 30) * math.cos(i / 30 * 3.6 * math.pi)) for i in range(31)]
                tube(pts, .0075, mat, res=2)
        box(x - .08, x + .08, Z(.655), Z(.695), 0, .33, mat, .008)               # cap block
        ball(x, Z(-.035), .095, .033, mat, 12)                                   # drop
        box(x - .05, x + .05, Z(-.015), Z(.02), .03, .12, mat, .008)
    for a, b in zip(xs, xs[1:]):
        p, q = a + .14, b - .14
        if q - p < .12:
            continue
        for x0, x1, y0, y1 in ((p, q, Z(.475), Z(.505)), (p, q, Z(.19), Z(.22)), (p, p + .028, Z(.22), Z(.475)), (q - .028, q, Z(.22), Z(.475))):
            box(x0, x1, y0, y1, .02, .092, mat, .01)
        mid, zz = (p + q) / 2, Z(.347)
        if style == "rosette" and q - p > .3:
            ball(mid, zz, .056, .034, mat, 14)
            for k in range(8):
                an = k / 8 * 2 * math.pi
                ball(mid + .066 * math.cos(an), zz + .066 * math.sin(an), .05, .024, mat, 8)
        elif q - p > .2:
            box(p + .07, q - .07, Z(.265), Z(.43), .03, .075, mat, .018)
    x = s0 + .03
    while x < s1 - .05:
        if all(abs(x + .022 - c) > .11 for c in xs):
            box(x, x + .046, Z(.535), Z(.588), .03, .108, mat, .005)
        x += .092
    x = s0 + .03
    while x < s1 - .02:
        ball(x, Z(.63), .128, .014, mat, 8)
        x += .042
    for x0, x1 in ((s0, s0 + .075), (s1 - .075, s1)):
        box(x0, x1, Z(-.08), Z(1.035), 0, .44, mat, .014)

# ================================================================ the houses
def cpaint(name, color):
    m = paint("cornice_" + name, color, .55, .55)
    occlude(m, .2, .2)
    return m

CREAM, GREEN, SLATE = (.40, .37, .25), (.070, .098, .074), (.060, .070, .072)
WHITE, OXBLOOD = (.40, .385, .30), (.075, .032, .022)
#      u range     cornice v: underside/top   brick (linear)        cornice  n  style      door      colour                rails        stoop      sill/lintel
HOUSES = {
 "A": ((-60, 337),   (40, -62),   (.150, .044, .025), OXBLOOD, 4, "panel",   "sunburst", (.33, .052, .008),  "scrollwork", GRANITE,   "v"),
 "B": ((337, 893),   (128, 22),   (.082, .048, .034), SLATE,   5, "panel",   "roundel",  (.035, .062, .066), "heart",      GRANITE,   "v"),
 "C": ((893, 1388),  (196, 106),  (.158, .045, .024), CREAM,   6, "rosette", "lit",      (.009, .013, .010), "scroll",     MARBLE,    "v"),
 "D": ((1388, 1748), (296, 200),  (.165, .056, .030), GREEN,   6, "panel",   "keyhole",  (.085, .034, .010), "pipe",       GRANITE,   "v"),
 "E": ((1748, 1998), (368, 280),  (.140, .074, .046), WHITE,   5, "rosette", "six",      (.016, .010, .007), "pipe",       GRANITE,   "v"),
 "F": ((1998, 2192), (430, 355),  (.170, .052, .030), SLATE,   5, "panel",   "six",      (.085, .016, .010), "plain",      GRANITE,   "v"),
 "G": ((2192, 2332), (492, 420),  (.108, .086, .068), WHITE,   4, "panel",   "tofani",   (.010, .020, .045), None,         GRANITE,   "v"),
 "H": ((2332, 2426), (532, 466),  (.135, .050, .032), OXBLOOD, 3, "panel",   "six",      (.33, .29, .21),    None,         GRANITE,   "v"),
}
BASEMENT = {"A": [(-20, 40, 1062, 1145)], "C": [(1199, 1343, 1023, 1116)], "D": [(1617, 1709, 1040, 1111)],
            "G": [(2210, 2240, 1036, 1094), (2269, 2294, 1036, 1090)], "H": [(2393, 2412, 1029, 1074)]}
AC = {"A1", "B1", "gB", "D1", "gD", "G1"}
SANDSTONE = stone("brownstone", (.175, .095, .062), (.075, .042, .030), 7, .8, .55)
CAST = stone("cast_concrete", (.30, .285, .245), (.13, .12, .10), 11, .82, .4)
BLUESTONE = stone("bluestone", (.135, .150, .155), (.060, .066, .072), 9, .62, .45)
for m_ in (SANDSTONE, CAST, BLUESTONE):
    occlude(m_, .09, .42)
STEPS = {"A": SANDSTONE, "B": GRANITE, "C": MARBLE, "D": BLUESTONE, "E": CAST, "F": SANDSTONE, "G": MARBLE, "H": CAST}
LINTEL_GREY = stone("lintel_grey", (.27, .26, .215), (.12, .115, .095))
occlude(LINTEL_GREY, .09, .45)

for key, (ur, (v_under, v_top), bcol, ccol, ncorb, cstyle, dstyle, dcol, rstyle, smat, _) in HOUSES.items():
    random.seed(sum(map(ord, key)) * 131)
    S0, S1 = sz(ur[0], 600)[0], sz(ur[1], 600)[0]
    um = max(10, min(2420, sum(ur) / 2))
    zc, zt = Z_ROOF, Z_EAVE + rnd(-.025, .025)
    wins = [(k, opening(k)) for k in G if (k[0] == key and k[1:].isdigit()) or (k.startswith("g" + key))]
    d = opening("d" + key)
    base = []
    for u0, u1, v0, v1 in BASEMENT.get(key, []):
        base.append([sz(u0, (v0 + v1) / 2)[0], sz(u1, (v0 + v1) / 2)[0], *LEVELS["cellar"]])
    holes = [h for _, h in wins] + [d] + base
    stone_top = d[2] - .02
    lintel = LIMESTONE if key in "ACEG" else LINTEL_GREY
    frame = paint("frame_" + key, (.27, .25, .19) if key not in "DF" else (.045, .060, .046), .5, .35)
    occlude(frame, .08, .42)
    # wall: mortar bed behind, then brick by brick
    mhole = [[h[0], h[1], h[2], h[3]] for h in holes]
    wall(S0, S1, stone_top, zc, mhole, MORTARL, d=.0005, name="bed_" + key)
    stains = [(h[0] - .1, h[1] + .1, h[2] - .13, rnd(.5, 1.1)) for _, h in wins] + [(S0, S1, zc, .55)]
    around = [[h[0] - .004, h[1] + .004, h[2] - .004, h[3] + .004] for h in holes]
    look = {"A": (.203, .062, .010, 7), "B": (.196, .058, .013, 6), "C": (.203, .060, .009, 8), "D": (.210, .064, .008, 0),
            "E": (.190, .056, .012, 6), "F": (.203, .060, .010, 7), "G": (.215, .066, .012, 5), "H": (.198, .058, .009, 0)}[key]
    lay_bricks(S0 + .004, S1 - .004, stone_top + .004, zc - .004, around, bcol, stains, (*look, ord(key) * 3.7))
    repoint(S0, S1, stone_top, zc, around)
    for h in [h for _, h in wins] + [d]:
        reveals(h, .16, BRICK, d=.006)
    # stone base
    course = stone_top / max(2, round(stone_top / .42))
    for i in range(max(2, round(stone_top / .42))):
        z0, z1 = i * course, (i + 1) * course
        x = S0 - random.random() * .6
        while x < S1:
            w = rnd(.7, 1.3)
            a, b = max(x, S0), min(x + w - .007, S1)
            x += w
            if b - a < .04:
                continue
            pieces = [(a, b, z0 + .003, z1 - .003)]
            for bh in base:
                nxt = []
                for p0, p1, q0, q1 in pieces:
                    if p0 < bh[1] and p1 > bh[0] and q0 < bh[3] and q1 > bh[2]:
                        nxt += [(p0, min(p1, bh[0]), q0, q1), (max(p0, bh[1]), p1, q0, q1),
                                (max(p0, bh[0]), min(p1, bh[1]), q0, min(q1, bh[2]) - .003), (max(p0, bh[0]), min(p1, bh[1]), max(q0, bh[3]) + .003, q1)]
                    else:
                        nxt.append((p0, p1, q0, q1))
                pieces = nxt
            for p0, p1, q0, q1 in pieces:
                if p1 - p0 > .03 and q1 - q0 > .03:
                    rockface(p0, p1, q0, q1, BASE)
    wall(S0, S1, 0, stone_top, base, MORTAR, d=-.008, name="joint_" + key)
    worn_stone(S0, S1, stone_top - .06, stone_top + .004, -.02, .085, BASE)
    for bh in base:
        reveals(bh, .18, BASE, d=.05)
        a, b, z0, z1 = bh
        for p, q, r, t in ((a, a + .045, z0, z1), (b - .045, b, z0, z1), (a, b, z1 - .045, z1), (a, b, z0, z0 + .045), ((a + b) / 2 - .02, (a + b) / 2 + .02, z0, z1)):
            box(p, q, r, t, -.16, -.07, frame, .006)
        lit = key == "C"
        photo_plane(img_rect(1199, 1343, 1023, 1116), a, b, z0, z1, -.19, interior("base_" + key, "C1", .85 if lit else .12), 2)
        pane(a, b, z0, z1, -.1, GLASS)
        n = max(3, int((b - a) / .2))
        for i in range(1, n):
            x = a + (b - a) * i / n
            tube([P(x, z0, -.012), P(x, z1, -.012)], .009, IRON, res=2)
        for z in (z0 + .11, z1 - .11):
            tube([P(a, z, -.012), P(b, z, -.012)], .009, IRON, res=2)
    # openings
    for k, h in wins:
        window(k, h, frame, "six" if key == "F" else "two")
        dressing(h, lintel)
        if k in AC:
            aircon(h)
    door(d, dstyle, dcol, frame, glow=(key == "C"))
    dressing(d, lintel, sill=False)
    info = stoop(d, STEPS[key], {"A": .09, "B": .07, "C": .1, "D": .08, "E": .02, "F": .06}.get(key, 0.0), .006 if key in "ABCD" else 0)
    if rstyle:
        lean = .07
        rail(info, info[0] + .05, -lean, rstyle)
        rail(info, info[1] - .05, lean, rstyle)
    cornice(S0, S1, zc, zt, cpaint(key, ccol), ncorb, cstyle)
    # a chimney here and there
    if key in "BD":
        c = S1 - .5
        for i in range(7):
            bricks.chamfered(c - .3, c + .3, zt + i * .07, zt + i * .07 + .062, -.9, -.45, .006, [x * rnd(.5, .8) for x in bcol])
        box(c - .34, c + .34, zt + .49, zt + .56, -.94, -.41, BASE, .01)

# ================================================================ our house: downpipe, lantern, house fittings
random.seed(3)
S0, S1 = sz(893, 600)[0], sz(1388, 600)[0]
zc, zt = Z_ROOF, Z_EAVE
px = S1 - .1
tube([P(px + .02, zc + (zt - zc) * .6, .24), P(px, zc, .09), P(px, .62, .09), P(px + .03, .5, .1), P(px + .03, .2, .1), P(px + .07, .07, .2)], .046, PIPE)
box(px - .09, px + .11, zc + (zt - zc) * .6, zc + (zt - zc) * .6 + .14, .1, .36, PIPE, .03)
z = zc - .4
while z > .5:
    box(px - .072, px + .072, z, z + .034, 0, .143, PIPE, .006)
    z -= 1.45

door_c, front_c = opening("dC"), opening("gC")
lx, lz = (door_c[1] + front_c[0]) / 2, door_c[2] + 1.78
i = src.index("lglass = frosted")
box(lx - .07, lx + .07, lz - .02, lz + .2, 0, .025, IRON, .006)
tube([P(lx, lz + .13, .02), P(lx, lz + .26, .09), P(lx, lz + .24, .17)], .012, IRON)
exec(src[i:src.index("# ---------------------------------------------------------------- what the street throws back")])

# meters, conduit, a doorbell
for s, z in ((sz(1422, 830)[0], sz(1422, 830)[1]), (sz(341, 855)[0], sz(341, 855)[1])):
    box(s - .11, s + .11, z - .17, z + .17, 0, .12, TIN, .02)
    ring(s, z + .03, .13, .065, .065, .012, IRON)
    ball(s, z + .03, .11, .055, GLASS)
    tube([P(s, z + .17, .05), P(s, z + 3.6, .05)], .016, TIN, res=3)
    tube([P(s, z - .17, .05), P(s, .1, .05)], .022, TIN, res=3)
box(door_c[1] + .08, door_c[1] + .125, door_c[2] + 1.2, door_c[2] + 1.3, 0, .02, BRASS, .008)

# overhead wires, traced on the photo
def wire(pts, d, sag=.0, radius=.011):
    w = []
    for (u0, v0), (u1, v1) in zip(pts, pts[1:]):
        for i in range(11):
            t = i / 10
            u, v = u0 + (u1 - u0) * t, v0 + (v1 - v0) * t + sag * math.sin(math.pi * t)
            k = (u - W / 2) / F
            y = (C - d * 1.4) / (1 - M * k)
            w.append(Vector((k * y, y, CAMH + (HOR - v) * y / F)))
    tube(w, radius, IRON, res=2)

wire([(338, 381), (862, -12)], 1.2, 7)
wire([(341, 390), (900, 30)], 1.0, 14, .006)
wire([(341, 381), (341, 560)], .1, 0, .012)
# the pole's own lines: true hanging cables, tied off at both ends
def seen_at(u, v, d):
    k = (u - W / 2) / F; y = (C - d * 1.4) / (1 - M * k)
    return Vector((k * y, y, CAMH + (HOR - v) * y / F))
def cable(a, b, sag, radius):
    tube([a.lerp(b, i / 28) - Vector((0, 0, sag * 4 * (i / 28) * (1 - i / 28))) for i in range(29)], radius, IRON, name="cable", res=2)
for (u0, v0), (u1, v1), sag, r in (((1930, -60), (2160, 34), .10, .010), ((2160, 34), (2640, 268), .30, .010),      # through the crossarm, over the lamp
                                   ((2215, -60), (2660, 190), .22, .008), ((2160, 330), (2640, 540), .42, .013)):
    cable(seen_at(u0, v0, 3.0), seen_at(u1, v1, 3.0), sag, r)
def drop(u, v, v_pole, sag, r):                              # a service drop, from the pole to a hook on the brick under a cornice
    s_, z_ = sz(u, v); hook = P(s_, z_, .10)
    cable(seen_at(2160, v_pole, 3.0), hook, sag, r)
    tube([P(s_, z_, -.01), hook], .014, IRON, res=2); ball(s_, z_, .10, .03, TIN)
    tube([hook, P(s_, z_ - .12, .03), P(s_, z_ - .9, .025)], r, IRON, res=2)
drop(1738, 418, 262, .42, .009)
drop(1905, 452, 270, .34, .008)

# ================================================================ sidewalk and curb, out to the street in the photo
CONCRETE, nt_, b_ = new_mat("sidewalk")
pos_ = position(nt_)
tex_ = node(nt_, "ShaderNodeTexImage")
tex_.image = bpy.data.images.load(TEX + "concrete_pavement/diff.jpg")
mp_ = node(nt_, "ShaderNodeMapping")
mp_.inputs["Scale"].default_value = (.45, .45, .45)
mp_.inputs["Rotation"].default_value = (0, 0, math.radians(YAW))
nt_.links.new(pos_, mp_.inputs["Vector"])
nt_.links.new(mp_.outputs[0], tex_.inputs["Vector"])
col_ = mix(nt_, tex_.outputs["Color"], (1.3, 1.24, 1.12), 1.0, "MULTIPLY")
col_ = mix(nt_, col_, ramp(nt_, noise(nt_, pos_, .7), [(.33, .6), (.68, 1.2)]), 1.0, "MULTIPLY")
col_ = mix(nt_, col_, ramp(nt_, noise(nt_, pos_, 7, 3), [(.37, .72), (.55, 1.05)]), 1.0, "MULTIPLY")
nt_.links.new(col_, b_.inputs["Base Color"])
b_.inputs["Roughness"].default_value = .8
bump(nt_, b_, noise(nt_, pos_, 40), .4, .01)
occlude(CONCRETE, .25, .5)

def ground_at(u, v):
    y = F * CAMH / (v - HOR)
    return Vector(((u - W / 2) * y / F, y, 0))

def to_facade(p):
    rel = p - ORIGIN
    return rel.dot(AXIS), rel.dot(OUTN)

(ka, da), (kb, db) = to_facade(ground_at(0, 1284)), to_facade(ground_at(2430, 1153))
curb_d = lambda s: da + (db - da) * (s - ka) / (kb - ka)
s_left, s_right = sz(-60, 600)[0] - 2, sz(2430, 600)[0]
tree_s, tree_d = to_facade(ground_at(1855, 1171))

def slab(s0, s1, f0, f1, z1, mat):
    """f0..f1 are fractions of the way from the wall to the curb"""
    pts = [(s0, f0 * curb_d(s0)), (s1, f0 * curb_d(s1)), (s1, f1 * curb_d(s1)), (s0, f1 * curb_d(s0))]
    verts = [P(s, z1 - .08, d) for s, d in pts] + [P(s, z1, d) for s, d in pts]
    o = mesh_obj("slab", verts, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)
    md = o.modifiers.new("b", "BEVEL")
    md.width, md.limit_method = .012, "ANGLE"

x = s_left
while x < s_right:
    w = min(rnd(1.2, 1.7), s_right - x)
    cut_ = rnd(.38, .56)
    for f0, f1 in ((0, cut_), (cut_, .965)):
        if not (x - .2 < tree_s < x + w + .2 and f0 * curb_d(x) < tree_d < f1 * curb_d(x)):
            slab(x + .011, x + w - .011, f0 + .003, f1 - .003, rnd(-.006, .006), CONCRETE)
        else:
            slab(x + .006, tree_s - .55, f0 + .002, f1 - .002, 0, CONCRETE)
            slab(tree_s + .55, x + w - .006, f0 + .002, f1 - .002, 0, CONCRETE)
            span = curb_d(tree_s)
            slab(tree_s - .55, tree_s + .55, f0 + .002, (tree_d - .45) / span, 0, CONCRETE)
            slab(tree_s - .55, tree_s + .55, (tree_d + .45) / span, f1 - .002, 0, CONCRETE)
            slab(tree_s - .55, tree_s + .55, (tree_d - .45) / span, (tree_d + .45) / span, -.05, stone("soil", (.045, .030, .018), (.015, .01, .006), 20, .95, 1.0))
    x += w
x = s_left
while x < s_right:
    w = min(rnd(1.6, 2.4), s_right - x)
    slab(x + .008, x + w - .008, .968, 1.035, .004, GRANITE)
    x += w
for _ in range(520):                                            # fallen leaves, mostly against the curb and steps
    s = rnd(s_left, s_right)
    d = curb_d(s) * (random.random() ** .35 if random.random() < .6 else random.random())
    r = rnd(.03, .055)
    an = rnd(0, 6.3)
    verts = [P(s + r * math.cos(an + k * 1.257) * (1 if k % 2 else .55), .006 + rnd(0, .02), d + r * math.sin(an + k * 1.257) * (1 if k % 2 else .55)) for k in range(5)]
    leaf = LEAVES[random.randrange(3)] if "LEAVES" in globals() else None
    if leaf is None:
        LEAVES = [paint("leaf%d" % i, c, .7, .2) for i, c in enumerate(((.30, .16, .02), (.16, .07, .015), (.36, .25, .04)))]
        leaf = LEAVES[0]
    mesh_obj("leaf", verts, [tuple(range(5))], leaf)

# ================================================================ light
def light(kind, loc, energy, color, size=0.0, target=None):
    d = bpy.data.lights.new(kind, kind)
    d.energy, d.color = energy, color
    if kind == "AREA":
        d.size = size
    elif kind == "SUN":
        d.angle = size
    else:
        d.shadow_soft_size = size
    o = link(bpy.data.objects.new(kind, d))
    o.location = loc
    if target:
        o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o

light("POINT", P(lx, lz + .04, .34), 75, (1.0, .46, .12), .04)
light("SUN", P(14, 9, 9), .55, (1.0, .52, .17), .05, P(0, 2, 0))            # sodium glow from up the block
k = (2340 - W / 2) / F
y_ = (C - 3.0 * 1.4) / (1 - M * k)
light("POINT", Vector((k * y_, y_, CAMH + (HOR - 232) * y_ / F)), 420, (1.0, .50, .14), .16)      # the streetlamp itself
for s in (-7.0, -1.0, 6.0, 13.0):
    light("AREA", P(s - 2.0, 9.0, 9.0), 62, (.70, .88, 1.0), 4.0, P(s, 4.0, 0))
    light("AREA", P(s, .15, 4.5), 26, (1.0, .74, .44), 3.5, P(s, 3.0, 0))
for h, e in ((opening("C1"), 7), (opening("gC"), 11), (opening("dC"), 5), (opening("A1"), 3)):
    light("AREA", P((h[0] + h[1]) / 2, (h[2] + h[3]) / 2, .1), e, (1.0, .58, .24), .7, P((h[0] + h[1]) / 2, (h[2] + h[3]) / 2 - .5, 1.0))

json.dump({k: [[round(c, 1) for c in project(P(s, z, 0))] for s, z in ((h[0], h[3]), (h[1], h[3]), (h[1], h[2]), (h[0], h[2]))]
           for k in G for h in [opening(k)]}, open(ROOT + "street/open3d.json", "w"))     # where the openings really are
exec(open(ROOT + "blender/detail.py").read())
bricks.make("bricks", BRICKS)
for o in sc.collection.objects:                 # lamps must not sparkle in the window glass
    if o.type == "LIGHT":
        o.visible_glossy = False
i = src.index("world = bpy.data.worlds.new")
j = src.index("BOX = (860")
exec(src[i:j])
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "None"
sc.view_settings.exposure = .42
sc.render.image_settings.file_format = "PNG"
sc.render.image_settings.color_mode = "RGBA"
sc.render.filepath = OUT
import os
if os.environ.get("SAVE"):
    h_ = {k: opening(k) for k in ("C1", "gC", "dC", "A1", "D1", "gF")}
    sc["openings"] = json.dumps({k: [list(P(s, z, 0)) for s, z in ((h[0], h[2]), (h[1], h[2]), (h[0], h[3]))] for k, h in h_.items()})
    d_ = json.loads(sc["openings"])
    c0, c1_ = sz(1199, 1069.5)[0], sz(1343, 1069.5)[0]
    d_["cellar"] = [list(P(s, z, 0)) for s, z in ((c0, LEVELS["cellar"][0]), (c1_, LEVELS["cellar"][0]), (c0, LEVELS["cellar"][1]))]
    sc["openings"] = json.dumps(d_)
    bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE"]); sys.exit(0)
if os.environ.get("DEPTH"):                                   # nearness (6 m / distance), for the mouse parallax
    om = bpy.data.materials.new("depth"); om.use_nodes = True; nt = om.node_tree
    cd = nt.nodes.new("ShaderNodeCameraData"); div = nt.nodes.new("ShaderNodeMath"); div.operation = "DIVIDE"
    div.inputs[0].default_value = 6.0; nt.links.new(cd.outputs["View Z Depth"], div.inputs[1])
    em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(div.outputs[0], em.inputs["Color"])
    nt.links.new(em.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
    bpy.context.view_layer.material_override = om
    sc.camera.data.dof.use_dof = False; sc.render.film_transparent = True
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = 16, False, 0
    sc.view_settings.view_transform = "Raw"; sc.view_settings.exposure = 0
bpy.ops.render.render(write_still=True)
print("DONE", OUT, "bricks", len(bricks.f) // 9)
