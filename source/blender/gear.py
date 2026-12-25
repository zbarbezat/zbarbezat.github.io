"""Downloaded models, fitted to the basement. exec'd by basement2.py; redefines the pieces it replaces.
Credits for every model are on the page (all CC BY 4.0 except the Tube Screamer, CC BY-NC-SA 4.0)."""
GEAR = ROOT + "models/gear/"

def load(name):
    """import a model and bake its transforms; returns {object name: object}"""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=GEAR + name + "/scene.gltf")
    bpy.context.view_layer.update()
    new = [o for o in bpy.data.objects if o not in before]
    out = {}
    for o in new:
        if o.type != "MESH": continue
        me = o.data.copy(); me.transform(o.matrix_world)
        out[o.name] = link(bpy.data.objects.new(name + "_" + o.name, me))
    for o in new: bpy.data.objects.remove(o)
    for o in out.values():
        for m in o.data.materials:
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if not b:                                                   # an unlit scan: give it a real surface
                nt = m.node_tree
                im = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
                b = nt.nodes.new("ShaderNodeBsdfPrincipled"); b.name = "Principled BSDF"
                b.inputs["Roughness"].default_value = .75
                nt.links.new(im.outputs["Color"], b.inputs["Base Color"])
                out_ = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
                nt.links.new(b.outputs["BSDF"], out_.inputs["Surface"])
            if b:
                for l in list(b.inputs["Alpha"].links): m.node_tree.links.remove(l)
                b.inputs["Alpha"].default_value = 1
    return out

def bounds(objs):
    pts = [v.co for o in objs for v in o.data.vertices]
    return Vector(map(min, zip(*pts))), Vector(map(max, zip(*pts)))

def place(objs, mat):
    for o in objs:
        o.data.transform(mat)
        if mat.determinant() < 0: o.data.flip_normals()

def cut(o, drop):
    """delete the vertices for which drop(co) is true"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if drop(v.co)], context="VERTS")
    bm.to_mesh(o.data); bm.free()

def scale3(x, y, z): return Matrix.Diagonal((x, y, z, 1))

def dim(objs, sat, val):
    """take a scanned colour down to this room's"""
    for m in {m for o in objs for m in o.data.materials}:
        nt = m.node_tree; b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); s = b.inputs["Base Color"]
        if not s.links: continue
        h = nt.nodes.new("ShaderNodeHueSaturation"); h.inputs["Saturation"].default_value = sat; h.inputs["Value"].default_value = val
        nt.links.new(s.links[0].from_socket, h.inputs["Color"]); nt.links.new(h.outputs["Color"], s)

def paint(o, m):
    o.data.materials.clear(); o.data.materials.append(m)

# ---------------------------------------------------------------- drums
def pearl_wrap(m):
    """grey pearl over the black shells; heads and metal keep their own scan"""
    nt = m.node_tree; L = nt.links.new
    b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    base = b.inputs["Base Color"].links[0].from_socket
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    def mr(src_, a, c, d, e):
        r = nt.nodes.new("ShaderNodeMapRange"); L(src_, r.inputs[0])
        for i, v in zip((1, 2, 3, 4), (a, c, d, e)): r.inputs[i].default_value = v
        return r.outputs[0]
    def mix(fac, a, c):
        x = nt.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; L(fac, x.inputs[0])
        for i, v in ((6, a), (7, c)):
            if isinstance(v, tuple): x.inputs[i].default_value = (*v, 1)
            else: L(v, x.inputs[i])
        return x.outputs[2]
    def nz(scale, warp):
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 3; n.inputs["Distortion"].default_value = warp
        L(geo.outputs["Position"], n.inputs["Vector"]); return n.outputs["Fac"]
    cloud = mix(mr(nz(22, 2.2), .4, .62, 0, 1), lin("#26272b"), lin("#77777a"))
    cloud = mix(mr(nz(61, 1.5), .52, .66, 0, .7), cloud, lin("#a5a29b"))
    bw = nt.nodes.new("ShaderNodeRGBToBW"); L(base, bw.inputs[0])
    shell = mr(bw.outputs[0], .06, .2, 1, 0)                             # only where the scan is near black
    L(mix(shell, base, cloud), b.inputs["Base Color"])
    for name, val in (("Roughness", .16), ("Metallic", .4)):
        s = b.inputs[name]
        old = s.links[0].from_socket if s.links else None
        x = nt.nodes.new("ShaderNodeMix"); x.data_type = "FLOAT"; L(shell, x.inputs[0])
        if old: L(old, x.inputs[2])
        else: x.inputs[2].default_value = s.default_value
        x.inputs[3].default_value = val
        L(x.outputs[0], s)
    b.inputs["Coat Weight"].default_value = .8
def drum_kit2():
    k = load("drums")
    for o in k.values():
        if "lambert1" in o.name: cut(o, lambda c: c.y > 850)          # the throne
    big = Vector((-717.9, -57.8, 974.6))
    for o in k.values():
        for v in o.data.vertices:
            d_ = v.co - big
            if math.hypot(d_.x, d_.y) < 640 and d_.z > -250:          # the heavy ride, brought down to size
                v.co = big + d_ * .7
        cut(o, lambda c: math.hypot(c.x + 1836, c.y - 705) < 300 and 60 < c.z < 390)   # its snare hides behind the kick
    lo, hi = bounds(k.values())
    front = Vector((-1439.4, -678.4, -64.2)); s = .61 / 874
    at_ = at(1085, 800, 3.95)
    RISE = .12
    box(Matrix(), (-.09, 4.43, RISE / 2), (1.5, 1.1, RISE), M("riser_carpet", "#191614", .97, grain=.5, gscale=70, bump=1.2, bscale=260, wear=("#3a332b", .3), wscale=9), .018)             # a low carpeted riser
    M_ = (Matrix.Translation((at_.x, 3.95, (front.z - lo.z) * s + RISE)) @ Matrix.Rotation(-.3, 4, "Z")
          @ scale3(-s, s, s) @ Matrix.Translation(-front))
    place(k.values(), M_)
    # a plain, played-in front head over the maker's name
    head = M("bass_front", "#77756c", .52, grain=.2, gscale=6, wear=("#65625a", .2), wscale=16, bump=.45, bscale=500)
    for m in {m for o in k.values() if 'phong5' in o.name for m in o.data.materials}:
        pearl_wrap(m)
    # a chrome snare where the photo has it, up and to the right of the kick
    chrome_shell = M("snare_shell", "#aeb3b9", .14, 1, grain=.3, wear=("#55565a", .2))
    coated = M("coated", "#83827c", .55, grain=.2, gscale=7, bump=.35, bscale=700, wear=("#55524a", .4), wscale=9)
    c_ = at(1352, 660, 4.3)
    drum(Matrix.Translation(c_) @ Euler((.12, -.03, 0)).to_matrix().to_4x4(), .178, .15, chrome_shell, coated, 8)
    legs((c_.x, c_.y), c_.z - .11, .2, .3)
    for i in range(3):
        a_ = i * 2.094 + 1.2
        tube([(c_.x, c_.y, c_.z - .15), (c_.x + .15 * math.cos(a_), c_.y + .15 * math.sin(a_), c_.z - .09), (c_.x + .186 * math.cos(a_), c_.y + .186 * math.sin(a_), c_.z - .072)], .007, CHROME, 0)
    # the rack toms' own mount, off the top of the kick
    P = lambda x, y, z: M_ @ Vector((x, y, z))
    plate, fork = P(-1420, -90, 372), P(-1420, -80, 500)
    tube([plate, fork], .016, CHROME, 0)
    cyl(Matrix(), plate, .034, .022, CHROME, 24, .006)
    cyl(Matrix(), fork, .024, .045, CHROME, 24, .006)
    for x, y, z in ((-1682, -67, 640), (-1155, -37, 560)):               # an L-arm into each shell
        side = 1 if x > -1420 else -1
        shell = P(x - side * 226, y, z)
        tube([fork, P(x - side * 275, -75, 505), P(x - side * 275, -60, z - 20), shell], .0095, CHROME, 4)
        cyl(Matrix(), shell, .022, .03, CHROME, 20, .005, axis="x")
        knob(Matrix(), P(x - side * 275, -95, 505), .012, .016, body=CHROME)
    c = M_ @ (front + Vector((0, -7, 0)))
    n = (M_.to_3x3() @ Vector((0, -1, 0))).normalized()
    T = Matrix.Translation(c) @ n.to_track_quat("Z", "Y").to_matrix().to_4x4()
    lathe(T, [(0, .0015), (395 * s, .0012), (398 * s, -.004)], head, 72, False)

# ---------------------------------------------------------------- the boom stand
def stand():
    o = load("mic")
    (o,) = o.values()
    parts = [o]
    def isle(co):
        return co.x > .1                                              # the folded spare
    cut(o, isle)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bm.verts.ensure_lookup_table()
    seen, boom = set(), []
    for v in bm.verts:
        if v.index in seen: continue
        st, isl = [v], []; seen.add(v.index)
        while st:
            a = st.pop(); isl.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b.index not in seen: seen.add(b.index); st.append(b)
        xs = [a.co.x for a in isl]
        if max(xs) - min(xs) > .8: boom = [a.index for a in isl]
    bm.to_mesh(o.data); bm.free()
    bo = link(bpy.data.objects.new("boom", o.data.copy()))
    keep = set(boom)
    for obj_, want in ((bo, True), (o, False)):
        bm = bmesh.new(); bm.from_mesh(obj_.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.index in keep) != want], context="VERTS"); bm.to_mesh(obj_.data); bm.free()
    D = 3.8
    pivot = at(1568, 455, D)
    s = pivot.z / 1.33
    place([o], Matrix.Translation((pivot.x, D, 0)) @ Matrix.Scale(s, 4) @ Matrix.Translation((.48, 0, 0)))
    vs = [v.co.copy() for v in bo.data.vertices]
    a, b = max(vs, key=lambda c: c.x), min(vs, key=lambda c: c.x)
    ta, tb = at(1472, 214, D - .03), at(1622, 535, D - .03)
    tube([at(1446, 194, D - .05), ta], .012, BLACK, 0)
    q = (a - b).rotation_difference(ta - tb)
    place([bo], Matrix.Translation(tb) @ q.to_matrix().to_4x4() @ Matrix.Scale((ta - tb).length / (a - b).length, 4) @ Matrix.Translation(-b))

# ---------------------------------------------------------------- your guitar, on the downloaded body and neck
def guitar():
    k = load("jazz")
    S = 1.2 / 4.97
    foot = at(748, 1038, 3.45)
    T = (Matrix.Translation((foot.x, 3.45, foot.z)) @ Euler((-.11, .05, .16)).to_matrix().to_4x4())
    R = Matrix.Rotation(-math.pi / 2, 4, "Y")
    M_ = T @ R @ Matrix.Scale(S, 4) @ Matrix.Translation((1.978, -.217, -1.435))
    amber = M("amber", "#6e4b1e", .26, grain=.32, gscale=28, coat=.6, wear=("#59310f", .28), wscale=13)
    nt = amber.node_tree; L = nt.links.new; bs = nt.nodes["Principled BSDF"]
    src_ = bs.inputs["Base Color"].links[0].from_socket
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    dist = nt.nodes.new("ShaderNodeVectorMath"); dist.operation = "DISTANCE"; L(geo.outputs["Position"], dist.inputs[0]); dist.inputs[1].default_value = M_ @ Vector((-1.5, .08, 2.05))
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 45; nz.inputs["Detail"].default_value = 8; L(geo.outputs["Position"], nz.inputs["Vector"])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY_ADD"; L(nz.outputs["Fac"], add.inputs[0]); add.inputs[1].default_value = .14; L(dist.outputs["Value"], add.inputs[2])
    mr = nt.nodes.new("ShaderNodeMapRange"); L(add.outputs[0], mr.inputs[0]); mr.inputs[1].default_value, mr.inputs[2].default_value = .115, .165; mr.inputs[3].default_value, mr.inputs[4].default_value = 1, 0
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; L(mr.outputs[0], mx.inputs[0]); L(src_, mx.inputs[6]); mx.inputs[7].default_value = (*lin("#2b1a0e"), 1)
    L(mx.outputs[2], bs.inputs["Base Color"])
    maple = M("maple", "#8a6c34", .28, grain=.22, gscale=35, coat=.5, wear=("#6d4a20", .22), wscale=24)
    guard = M("guard", "#87836f", .34, grain=.07, wear=("#9a8c6a", .1), wscale=30)
    white = M("pickup_white", "#999d99", .38, grain=.05)
    ink = M("ink", "#0d0c0c", .45)
    for o in k.values():
        lo, hi = bounds([o]); c = (lo + hi) / 2
        mat = o.data.materials[0].name.split(".0")[0] if o.data.materials[0].name != "Material.009" else "fretboard"
        if mat == "Guitar_Body": paint(o, maple if c.x > 2 else amber)
        elif mat in ("Neck", "fretboard"): paint(o, maple)
        elif mat == "GuitarCover": paint(o, guard)
        elif mat == "PickUp": paint(o, CHROME if c.x < -1.4 else white)
        elif mat == "Dots": paint(o, ink if c.x > -.2 else CHROME)
        elif mat.startswith("material"): paint(o, PLASTIC_W)
        else: paint(o, M("tuner", "#6f6c66", .55, 1, grain=.3) if c.x > 1.9 else CHROME)      # dull pegs: no glints up top
    place(k.values(), M_)
    P = lambda x, y, z: M_ @ Vector((x, y, z))
    for i in range(6):                                             # strings, nut to bridge to post
        z = 1.33 + i * .032
        tube([P(2.26, .03, 1.352 + i * .022), P(-1.28, .04, z), P(-1.6, .09, z)], .0005, STEEL, 0, 2)
    tube([P(-1.5, .1, 1.3), P(-1.52, -.06, 1.27), P(-1.25, -.1, 1.04), P(-.82, -.1, .86)], .0028, CHROME)     # trem arm: long, bare
    lathe(Matrix.Translation(P(-.8, -.1, .853)), [(0, -.006), (.005, 0), (0, .006)], CHROME, 12, False)
    cable_from = jack_plug(P(-1.72, .08, .82), Vector((.5, -.6, -.45)))
    base = Vector((foot.x, 3.45, 0))
    tube([cable_from, cable_from + Vector((.05, -.05, -.06)), Vector((base.x + .26, base.y - .08, .008)), Vector((base.x + .12, base.y + .2, .008)), Vector((base.x - .3, base.y + .1, .008))], .0046, RUBBER, 12)
    foam = M("foam", "#0a0a0a", .95, bump=.6, bscale=500)
    B = frame((base.x, base.y, 0), .16)
    top = foot.z + .03
    for sx in (-1, 1):
        tube([B @ Vector((sx * .2, -.17, .013)), B @ Vector((0, .09, .34))], .011, BLACK, 0)
        yoke = B @ Vector((sx * .085, 0, top))
        tube([B @ Vector((0, .09, min(.3, top))), yoke + Vector((0, .05, -.01)), yoke + Vector((0, -.05, -.012)), yoke + Vector((0, -.055, .035))], .01, foam, 0)
        lathe(Matrix.Translation(B @ Vector((sx * .2, -.17, .013))), [(.012, -.013), (.017, 0), (.012, .016)], RUBBER, 12)
        tube([B @ Vector((sx * .02, .13, .75)), B @ Vector((sx * .075, .1, .77)), B @ Vector((sx * .08, .05, .77))], .011, foam, 0)
    tube([B @ Vector((0, .09, .34)), B @ Vector((0, .13, .76))], .011, BLACK, 0)
    tube([B @ Vector((0, .09, .34)), B @ Vector((0, .34, .013))], .011, BLACK, 0)
    cyl(B, (0, .09, .34), .024, .05, BLACK)

# ---------------------------------------------------------------- amp cabinets
def combo_shell(T, w, dp, h):
    """the scanned cabinet, emptied of its own front, around our Deluxe face"""
    k = load("combo")
    keep = [o for n, o in k.items() if n in ("Object_4", "Object_6", "Object_8", "Object_12", "Object_14", "Object_34")]
    for o in k.values():
        if o not in keep: bpy.data.objects.remove(o)
    lo, hi = bounds(keep)
    place(keep, T @ scale3(w / (hi.x - lo.x), dp / (hi.y - lo.y), h / (hi.z - lo.z)) @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))

def bass_head(T, hw, hd, hh):
    k = load("head")
    lo, hi = bounds(k.values())
    place(k.values(), T @ scale3(hw / (hi.x - lo.x), hd / (hi.y - lo.y), hh / (hi.z - lo.z)) @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    text(T, (-.12, -hd / 2 - .006, hh * .62), "Ampeg", .075, M("logo_w", "#d8dade", .3, .6), SCRIPT, offset=.0016)
    cyl(T, (hw * .42, -hd / 2 - .002, hh * .3), .006, .008, RED_LED, 12, axis="y")

# ---------------------------------------------------------------- bags
def rucksack():
    k = load("gymbag"); (o,) = k.values()
    lo, hi = bounds([o])
    cut(o, lambda c: c.z < lo.z + .24)                             # the pavement it was scanned on
    lo, hi = bounds([o])
    s = .64 / max(hi.x - lo.x, hi.y - lo.y)
    p = at(470, 1020, 3.45)
    place([o], Matrix.Translation((p.x, 3.45, .02)) @ Matrix.Rotation(.9, 4, "Z") @ scale3(s, s, s * 1.25) @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    dim([o], .12, .16)

def backpack2():
    k = load("backpack"); (o,) = k.values()
    lo, hi = bounds([o])
    s = .55 / (hi.z - lo.z)
    p = at(125, 800, 4.0)
    place([o], Matrix.Translation((p.x, 4.0, .16)) @ Euler((-.1, .16, .5)).to_matrix().to_4x4() @ Matrix.Scale(s, 4) @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    dim([o], .3, .45)

# ---------------------------------------------------------------- the Tube Screamer
def scanned_ts(T, w, dp):
    k = load("ts"); (o,) = k.values()
    lo, hi = bounds([o])
    s = dp / (hi.y - lo.y)
    place([o], T @ Matrix.Rotation(math.pi, 4, "Z") @ scale3(s, s, s * .8) @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    dim([o], .85, .8)

# ---------------------------------------------------------------- the PA top
def pa_model(T, h):
    k = load("pa")
    lo, hi = bounds(k.values())
    s = h / (hi.z - lo.z)
    place(k.values(), T @ Matrix.Scale(s, 4) @ Matrix.Translation((-(lo + hi) / 2)))
    for n, o in k.items():
        if n == "Object_13": paint(o, M("horn_cap", "#17171a", .5))          # its bright cap read as a stray bulb

# ---------------------------------------------------------------- the High Life: our label on a properly pressed can
def can_body(T):
    k = load("can")
    lo, hi = bounds(k.values())
    s = .122 / (hi.z - lo.z); sr = .0657 / (hi.x - lo.x)
    place(k.values(), T @ scale3(sr, sr, s) @ Matrix.Translation((-(lo.x + hi.x) / 2, -(lo.y + hi.y) / 2, -lo.z)))
    for o in k.values(): paint(o, M("can_alu", "#b9bcc0", .24, 1))

_s = open(ROOT + "blender/basement.py").read()
_c = _s[_s.index("def can(T, label=True):"):_s.index("def road_case():")]
_c = _c[:_c.index("    lathe(T, [(0, .008)")] + "    can_body(T)\n" + _c[_c.index("    if not label: return"):]
for _a, _b in (('("Miller", .075, .024,', '("Miller", .074, .031,'), ('("HIGH LIFE", .052, .0135,', '("HIGH LIFE", .052, .0165,'),
               ("    red = M(\"hl_red\", \"#8e1220\", .4)\n", "    red = M(\"hl_red\", \"#8e1220\", .4)\n    wrap(.0905, .0925, -1.25, 1.25, red, r + .0007)\n    wrap(.0335, .0355, -1.25, 1.25, red, r + .0007)\n")):
    assert _c.count(_a) == 1, _a
    _c = _c.replace(_a, _b)
exec(_c)
