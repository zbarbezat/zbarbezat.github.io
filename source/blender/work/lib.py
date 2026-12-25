"""Shared pieces for the work room: mouldings, lofts, painted textures, surface materials."""
D, XL = 4.62, -1.95
V = Vector
TOP = .74                                                     # desk height

def px(n, d):
    """a length of n photo pixels at depth d, in metres"""
    return n * d / F

# ---------------------------------------------------------------- geometry
def loft(rings, m, caps=True, smooth=40, name="loft"):
    """skin equal-length closed rings of world points"""
    n = len(rings[0]); vs = [p for r in rings for p in r]; fs = []
    for k in range(len(rings) - 1):
        for i in range(n):
            a, b = k * n + i, k * n + (i + 1) % n
            fs.append((a, b, b + n, a + n))
    if caps: fs += [tuple(range(n))[::-1], tuple(range((len(rings) - 1) * n, len(rings) * n))]
    return finish(obj(name, vs, fs, m), smooth)

def rrect(w, h, r, seg=5):
    """rounded rectangle outline, centred, as (x, y) pairs"""
    r = min(r, w / 2 - 1e-5, h / 2 - 1e-5); out = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(seg + 1):
            a = math.radians(a0 + 90 * k / seg)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out

def slab(T, w, h, t, r, m, edge=.003):
    """a plate of rounded-corner plan (w x h) and thickness t, its top and bottom edges rolled over"""
    e = min(edge, t * .45)
    rings = []
    for z, inset in ((0, e), (e * .3, e * .3), (e, 0), (t - e, 0), (t - e * .3, e * .3), (t, e)):
        rings.append([T @ V((x, y, z)) for x, y in rrect(w - 2 * inset, h - 2 * inset, max(r - inset, .0005))])
    return loft(rings, m, smooth=50)

def moulding(u0, u1, v0, v1, d, prof, m, axis="v"):
    """a run of moulded timber covering a photo rectangle on the plane at depth d.
    prof: (t across the piece 0..1, how far it stands proud in metres). axis "v" runs up, "h" runs across."""
    a, b = at(u0, v1, d), at(u1, v0, d)
    pts = [(t, p) for t, p in prof]
    full = [(0, -.004)] + pts + [(1, -.004)]
    if axis == "v":
        rings = [[V((a.x + (b.x - a.x) * t, d - p, z)) for t, p in full] for z in (a.z, b.z)]
    else:
        rings = [[V((x, d - p, a.z + (b.z - a.z) * t)) for t, p in full] for x in (a.x, b.x)]
    return loft(rings, m, smooth=28, name="mould")

def beads(*spec, base=.012, n=7):
    """profile from (start, end, proud) rounded beads over a flat of height base"""
    out = [(0, base)]
    for t0, t1, p in spec:
        out.append((t0, base))
        for k in range(1, n):
            s = k / n
            out.append((t0 + (t1 - t0) * s, base + (p - base) * math.sin(math.pi * s) ** .6))
        out.append((t1, base))
    out.append((1, base))
    return out

def ellip(c, rx, ry, rz, m, seg=32, T=None):
    o = lathe(Matrix(), [(max(1e-6, math.sin(a)), -math.cos(a)) for a in [i / 16 * math.pi for i in range(17)]], m, seg, False)
    o.data.transform((T or Matrix.Translation(c)) @ scale3(rx, ry, rz))
    return o

# ---------------------------------------------------------------- painted textures (numpy, rows top-down, sRGB 0..1)
def rgbf(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32)

def vnoise(h, w, cell, seed=0):
    """smooth value noise 0..1, feature size `cell` pixels (or (cy, cx))"""
    cy, cx = cell if isinstance(cell, tuple) else (cell, cell)
    g = np.random.default_rng(seed).random((int(h / cy) + 3, int(w / cx) + 3)).astype(np.float32)
    y, x = np.arange(h, dtype=np.float32) / cy, np.arange(w, dtype=np.float32) / cx
    yi, xi = y.astype(int), x.astype(int); fy, fx = y - yi, x - xi
    fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
    a, b = g[yi][:, xi], g[yi][:, xi + 1]; c, d_ = g[yi + 1][:, xi], g[yi + 1][:, xi + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy)[:, None] + (c * (1 - fx) + d_ * fx) * fy[:, None]

def mixc(img, color, mask):
    return img + (color - img) * np.clip(mask, 0, 1)[..., None]

def sheet(name, pts, rgb, rough=.8, nu=1, nv=1):
    """a textured quad grid through four corners (tl, tr, br, bl), with an optional lift function in pts[4]"""
    tl, tr, br, bl = pts[:4]; lift = pts[4] if len(pts) > 4 else None
    vs, uv, fs = [], [], []
    for j in range(nv + 1):
        t = j / nv
        for i in range(nu + 1):
            s = i / nu
            p = tl.lerp(tr, s).lerp(bl.lerp(br, s), t)
            if lift: p = p + lift(s, t)
            vs.append(p); uv.append((s, 1 - t))
    for j in range(nv):
        for i in range(nu):
            a = j * (nu + 1) + i
            fs.append((a, a + nu + 1, a + nu + 2, a + 1))
    o = obj(name, vs, fs, image_mat(name, rgb, rough))
    layer = o.data.uv_layers.new()
    for li, loop in enumerate(o.data.loops): layer.data[li].uv = uv[loop.vertex_index]
    return finish(o, 60)

# ---------------------------------------------------------------- shader helpers
class Nodes:
    def __init__(self, name):
        self.m = bpy.data.materials.new(name); self.m.use_nodes = True
        self.nt = self.m.node_tree; self.L = self.nt.links.new; self.b = self.nt.nodes["Principled BSDF"]
        self.pos = self.nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    def noise(self, scale, detail=5, stretch=(1, 1, 1), warp=0.0):
        mp = self.nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = stretch; self.L(self.pos, mp.inputs["Vector"])
        n = self.nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
        n.inputs["Distortion"].default_value = warp; self.L(mp.outputs["Vector"], n.inputs["Vector"]); return n.outputs["Fac"]
    def ramp(self, src, a, b, c=0.0, d=1.0):
        r = self.nt.nodes.new("ShaderNodeMapRange"); self.L(src, r.inputs[0])
        for i, v in zip((1, 2, 3, 4), (a, b, c, d)): r.inputs[i].default_value = v
        return r.outputs[0]
    def math(self, op, x, y=None):
        n = self.nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((x, y)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: self.L(v, n.inputs[i])
        return n.outputs[0]
    def mix(self, fac, a, b):
        x = self.nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"
        if isinstance(fac, (int, float)): x.inputs[0].default_value = fac
        else: self.L(fac, x.inputs[0])
        for i, v in ((6, a), (7, b)):
            if isinstance(v, tuple): x.inputs[i].default_value = (*v, 1)
            else: self.L(v, x.inputs[i])
        return x.outputs[2]
    def bump(self, height, strength, distance, under=None):
        bp = self.nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = distance
        self.L(height, bp.inputs["Height"])
        if under: self.L(under, bp.inputs["Normal"])
        return bp.outputs["Normal"]
    def set(self, name, v):
        if isinstance(v, (int, float, tuple)): self.b.inputs[name].default_value = v if not isinstance(v, tuple) or len(v) == 4 else (*v, 1)
        else: self.L(v, self.b.inputs[name])

def old_paint(name, color, under="#5a3b22", chips=.5, cracks=.5, rough=.5, flecks=0.0):
    """many coats of gloss paint gone old: crazing that runs with the grain, chips down to wood, grime, brush lumps"""
    n = Nodes(name)
    base = lin(color)
    col = n.mix(n.ramp(n.noise(5, 6), .35, .7), tuple(c * .86 for c in base), tuple(min(1, c * 1.06) for c in base))
    col = n.mix(n.ramp(n.noise(70, 3, (1, 1, .18)), .5, .75), col, tuple(c * .82 for c in base))       # brush drag
    hair = n.noise(34, 4, (1.6, 1.6, .09), .6)                                                          # long vertical cracks
    crack = n.math("MULTIPLY", n.ramp(n.math("ABSOLUTE", n.math("SUBTRACT", hair, .5)), .004, .016, 1, 0),
                   n.ramp(n.noise(7, 3, (1, 1, .4)), .62 - .2 * cracks, .72 - .2 * cracks))
    chip = n.math("MULTIPLY", n.ramp(n.noise(38, 8, (1, 1, .35), .4), .60, .625),
                  n.ramp(n.noise(4.5, 4, (1, 1, .6)), .70 - .2 * chips, .74 - .2 * chips))
    col = n.mix(crack, col, tuple(c * .5 for c in lin(under)))
    col = n.mix(chip, col, n.mix(n.ramp(n.noise(120, 3, (1, 1, .15)), .35, .65), lin(under), tuple(c * 2.2 for c in lin(under))))
    if flecks:
        col = n.mix(n.math("MULTIPLY", n.ramp(n.noise(150, 3), .62, .66), flecks), col, lin(under))
        col = n.mix(n.math("MULTIPLY", n.ramp(n.noise(11, 8), .48, .72), flecks * .7), col, lin("#7a5a32"))
    n.set("Base Color", col)
    n.set("Roughness", n.ramp(n.noise(22, 5), .3, .7, rough * .7, min(1, rough * 1.3)))
    height = n.math("SUBTRACT", n.ramp(n.noise(45, 3, (1, 1, .25)), .2, .8, 0, .5), n.math("ADD", chip, crack))
    n.set("Normal", n.bump(height, .7, .0014))
    return n.m

def timber(name, color, rough=.3, along="x", scale=1.15, var=.9, coat=.35, bump=.3):
    """oiled walnut from the veneer scan: its figure mapped through dark, mid and light browns around `color`,
    grain running along x, y or z, and every part cut from a different place on the sheet"""
    n = Nodes(name); nt, L = n.nt, n.L
    info = nt.nodes.new("ShaderNodeObjectInfo")
    off = nt.nodes.new("ShaderNodeVectorMath"); off.operation = "SCALE"; off.inputs[0].default_value = (7.31, 3.17, 5.73); L(info.outputs["Random"], off.inputs["Scale"])
    pos = nt.nodes.new("ShaderNodeVectorMath"); pos.operation = "ADD"; L(n.pos, pos.inputs[0]); L(off.outputs[0], pos.inputs[1])
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3
    mp.inputs["Rotation"].default_value = {"x": (0, 0, 0), "z": (0, math.pi / 2, 0), "y": (0, 0, math.pi / 2)}[along]
    L(pos.outputs[0], mp.inputs["Vector"])
    def tex(kind, data):
        t = nt.nodes.new("ShaderNodeTexImage"); im = bpy.data.images.load(ASSETS + "black_walnut_veneer_02/" + kind + ".jpg", check_existing=True)
        if data: im.colorspace_settings.name = "Non-Color"
        t.image, t.projection, t.projection_blend = im, "BOX", .2
        L(mp.outputs["Vector"], t.inputs["Vector"]); return t
    d = tex("Diffuse", False)
    a = np.empty(len(d.image.pixels), np.float32); d.image.pixels.foreach_get(a)
    a = a.reshape(-1, 4)[::41, :3]; a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
    y = a @ np.array((.2126, .7152, .0722), np.float32); lo, hi = np.percentile(y, (2, 98))
    bw = nt.nodes.new("ShaderNodeRGBToBW"); L(d.outputs["Color"], bw.inputs[0])
    ramp = nt.nodes.new("ShaderNodeValToRGB"); L(n.ramp(bw.outputs[0], float(lo), float(hi)), ramp.inputs[0])
    base = lin(color)
    stops = ((0.0, .48), (.3, .76), (.55, 1.0), (.78, 1.22), (1.0, 1.65))
    els = ramp.color_ramp.elements
    while len(els) < len(stops): els.new(.5)
    for e, (at_, k) in zip(els, stops):
        e.position = at_; e.color = (min(1, base[0] * k), min(1, base[1] * k * (1 + .06 * (k - 1))), min(1, base[2] * k), 1)
    flame = n.ramp(n.noise(1.0, 4, (2.2, 5, 5) if along == "x" else (5, 5, 2.2), 1.2), .32, .68, .8, 1.2)   # broad figure across the board
    col = nt.nodes.new("ShaderNodeVectorMath"); col.operation = "SCALE"; L(ramp.outputs["Color"], col.inputs[0]); L(flame, col.inputs["Scale"])
    n.set("Base Color", col.outputs[0])
    r = tex("Rough", True)
    n.set("Roughness", n.ramp(r.outputs["Color"], .2, .8, rough * .7, rough * 1.5))
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
    L(tex("nor_gl", True).outputs["Color"], nm.inputs["Color"]); L(nm.outputs["Normal"], n.b.inputs["Normal"])
    n.set("Coat Weight", coat); n.set("Coat Roughness", .09)
    return n.m

def speckled(name, color, fleck, density=.5, size=260, rough=.22):
    """glazed stoneware: small dark flecks under a clear coat"""
    n = Nodes(name)
    vo = n.nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = size; n.L(n.pos, vo.inputs["Vector"])
    dot = n.math("MULTIPLY", n.ramp(vo.outputs["Distance"], .18, .32, 1, 0), n.ramp(n.noise(size * .35, 2), .56 - .1 * density, .62 - .1 * density))
    base = lin(color)
    col = n.mix(n.ramp(n.noise(30, 5), .3, .7), tuple(c * .9 for c in base), base)
    n.set("Base Color", n.mix(dot, col, lin(fleck))); n.set("Roughness", rough); n.set("Coat Weight", .4)
    return n.m

def scanned_(name, folder, scale, color, rough, bump, var=1.0):
    """a Poly Haven surface recoloured to the colour we want"""
    b2 = open(ROOT + "blender/basement2.py").read()
    ns = dict(globals())
    exec(b2[b2.index("def scanned("):b2.index("def creased(")], ns)
    return ns["scanned"](name, folder, scale, color, rough, bump, var)

BRASS = M("brass", "#b98e42", .26, 1, grain=.15, wear=("#6a4e24", .3), wscale=14)
BLKS = M("satin_black", "#0e0e10", .34)
MATTE = M("matte_black", "#111113", .55, grain=.06)
ALUM = M("alum", "#b9bcc2", .3, 1)
WALNUT = timber("walnut", "#43200e", .24, "x")
WALNUT_V = timber("walnut_v", "#361809", .3, "z")
WALNUT_Y = timber("walnut_y", "#391a0a", .3, "y")
WALNUT_D = timber("walnut_dark", "#261005", .34, "x", 1.4)
TRIM = old_paint("trim", "#c6b28c", chips=.5, cracks=.52)
TRIM_Q = old_paint("trim_quiet", "#c6b595", chips=.3, cracks=.35)
