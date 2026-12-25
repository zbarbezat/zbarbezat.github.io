"""The gray cat. Her curled body is Chris Heinrich's LiDAR scan (CC BY 4.0), cut off its blanket; the head, paw and
tail are modelled here, because the scan's face was a blur. All of her wears a coat of real strands."""
def scan_cat():
    cat = load("cat"); o = list(cat.values())[0]; me = o.data
    img = next(n for n in me.materials[0].node_tree.nodes if n.type == "TEX_IMAGE").image
    W_, H_ = img.size
    px_ = np.empty(W_ * H_ * 4, np.float32); img.pixels.foreach_get(px_); px_ = px_.reshape(H_, W_, 4)[..., :3]
    uvs = me.uv_layers.active.data
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bm.faces.ensure_lookup_table()
    # her outline, traced on a 1800 px top view of the scan (ortho camera, 1.15x the scan's longest side)
    OUT_ = [(1000,362),(1075,375),(1140,415),(1172,470),(1185,560),(1198,650),(1195,745),(1180,800),(1140,835),(1085,862),(1045,862),(1020,920),(1000,975),
            (880,1000),(760,985),(690,960),(625,890),(610,800),(612,700),(625,620),(650,555),(700,490),(770,425),(850,385),(920,365)]
    lo, hi = Vector(map(min, zip(*[v.co for v in bm.verts]))), Vector(map(max, zip(*[v.co for v in bm.verts])))
    mid_, span = (lo + hi) / 2, max(hi - lo) * 1.15
    def inside(co):
        x, y, hit = 900 - (co.x - mid_.x) / span * 1800, 900 + (co.y - mid_.y) / span * 1800, False   # that view has -x to the right, -y up
        for (x0, y0), (x1, y1) in zip(OUT_, OUT_[1:] + OUT_[:1]):
            if (y0 > y) != (y1 > y) and x < x0 + (y - y0) / (y1 - y0) * (x1 - x0): hit = not hit
        return hit
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not inside(f.calc_center_median())], context="FACES")
    rim = [v for v in bm.verts if v.is_boundary]
    for _ in range(6): bmesh.ops.smooth_vert(bm, verts=rim, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True, smooth=.8)
    bm.to_mesh(me); bm.free()
    # gray her: keep the markings, lose the brown, lift the shadows the scan baked in
    lum = px_ @ np.array((.21, .72, .07), np.float32)
    g = np.clip(.10 + lum * 1.25, 0, 1)
    gray = np.stack([g * .99, g, g * 1.04], -1).astype(np.float32)
    gim = bpy.data.images.new("gray_cat", W_, H_, alpha=True)
    buf = np.ones((H_, W_, 4), np.float32); buf[..., :3] = np.clip(gray, 0, 1); gim.pixels.foreach_set(buf.ravel()); gim.pack()
    n = Nodes("cat_skin")
    t = n.nt.nodes.new("ShaderNodeTexImage"); t.image = gim
    n.L(t.outputs["Color"], n.b.inputs["Base Color"]); n.set("Roughness", .85); n.set("Specular IOR Level", .1)
    n.set("Sheen Weight", .5)
    paint(o, n.m)
    return o, gray

HAIR = (.022, .04, .065, .1, .155, .24, .38, .55)
def coat(o, shade, count, length=(.008, .017), comb=None, seed=6):
    """short strands grown over a mesh; shade(point, triangle, weights) gives each one's linear gray"""
    me = o.data; me.calc_loop_triangles()
    tris = me.loop_triangles
    area_ = np.array([t.area for t in tris]); pick = np.random.default_rng(seed).choice(len(tris), count, p=area_ / area_.sum())
    rng = np.random.default_rng(seed + 1)
    mn, mx = bounds([o]); centre = (mn + mx) / 2
    shades = [M("hair%d" % k, (v * .97, v, v * 1.07), .55, spec=.25) for k, v in enumerate(HAIR)]
    buckets = [[] for _ in shades]
    for i in pick:
        t = tris[i]
        a, b = rng.random(), rng.random()
        if a + b > 1: a, b = 1 - a, 1 - b
        vs = [me.vertices[k].co for k in t.vertices]
        p = vs[0] + (vs[1] - vs[0]) * a + (vs[2] - vs[0]) * b
        lin_ = shade(p, t, (a, b)) * float(rng.uniform(.75, 1.35)) * 2.0
        nrm = t.normal
        along = comb(p) if comb else Vector((0, 0, 1)).cross(p - centre)
        along = (along - nrm * along.dot(nrm)).normalized()
        d = (nrm * .45 + along * .9 + Vector(rng.uniform(-.3, .3, 3))).normalized()
        L_ = float(rng.uniform(*length))
        mid = p + d * L_ * .6
        tip = mid + (d + Vector((0, 0, -.45))).normalized() * L_ * .5
        buckets[int(np.argmin(np.abs(np.log(HAIR) - math.log(max(lin_, .012)))))].append((p, mid, tip))
    for m, hairs in zip(shades, buckets):
        cu = bpy.data.curves.new("coat", "CURVE"); cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", .00042, 0
        for h_ in hairs:
            sp = cu.splines.new("POLY"); sp.points.add(2)
            for k, (pt, q) in enumerate(zip(sp.points, h_)): pt.co = (*q, 1); pt.radius = (1.0, .7, .15)[k]
        cu.materials.append(m); link(bpy.data.objects.new("coat", cu))

def scan_shade(o, tex):
    H_, W_ = tex.shape[:2]; uv = o.data.uv_layers.active.data
    def shade(p, t, w):
        u = uv[t.loops[0]].uv + (uv[t.loops[1]].uv - uv[t.loops[0]].uv) * w[0] + (uv[t.loops[2]].uv - uv[t.loops[0]].uv) * w[1]
        c = tex[int(u.y * H_) % H_, int(u.x * W_) % W_]
        v = float(((c.mean() + .055) / 1.055) ** 2.4)
        return min(.2, .025 + v * .6) * (1 + .35 * mnoise.noise(p * 28))
    return shade

SKIN = M("cat_under", "#4a494e", .9, grain=.3, gscale=80, spec=.1)
def stuffed(parts, voxel=.0045):
    """ellipsoids (centre, radii) melted into one skin"""
    bm = bmesh.new()
    for c, r in parts:
        got = bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1)
        bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ scale3(*r), verts=got["verts"])
    me = bpy.data.meshes.new("blob"); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new("blob", me))
    mod = o.modifiers.new("r", "REMESH"); mod.mode, mod.voxel_size = "VOXEL", voxel
    sm = o.modifiers.new("s", "SMOOTH"); sm.factor, sm.iterations = .6, 6
    new = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    sc.collection.objects.unlink(o); bpy.data.objects.remove(o)
    new.materials.clear(); new.materials.append(SKIN)
    return finish(link(bpy.data.objects.new("blob", new)), 80)

def build_head(T):
    before = set(sc.collection.objects)
    o = stuffed([((0, 0, .002), (.058, .052, .048)), ((-.027, -.014, -.014), (.036, .034, .03)), ((.027, -.014, -.014), (.036, .034, .03)),
                 ((0, -.041, -.017), (.027, .022, .019)), ((0, -.032, -.031), (.018, .017, .012)), ((0, -.036, .002), (.013, .02, .02))])
    nose = V((0, -.0625, -.011))
    def shade(p, t, w):
        v = .075 * (1 + .45 * mnoise.noise(p * 60))
        muzzle = max(0, 1 - (p - V((0, -.055, -.022))).length / .038)
        stripe = .55 if (p.z > .02 and abs(math.sin(p.x * 190)) < .4) else 1
        return (v + .2 * muzzle) * stripe
    coat(o, shade, 11000, (.0035, .0085), lambda p: p - nose, seed=21)
    DARK = M("cat_lash", "#050404", .6); PINK = M("cat_nose", "#7a4a48", .45); EAR = M("ear_in", "#8e716c", .7, grain=.2, gscale=200)
    for s_ in (-1, 1):
        # ears: a curved, cupped triangle, furred behind, pink within
        base = V((s_ * .034, .004, .031)); tip = V((s_ * .053, .006, .077))
        rows = []
        for i in range(9):
            t = i / 8; wd = .026 * (1 - t) ** .8 + .0012
            c = base.lerp(tip, t)
            rows.append([c + V((math.cos(a) * wd, math.sin(a) * wd * .42 + .004 * math.sin(math.pi * t), -abs(math.cos(a)) * wd * .15 * s_ * 0)) for a in [j / 16 * 2 * math.pi for j in range(16)]])
        ear = loft(rows, SKIN, smooth=80, name="ear")
        coat(ear, lambda p, t_, w: .07, 900, (.003, .007), lambda p: V((0, 0, 1)), seed=30 + s_)
        inner = [base + V((-s_ * .011, -.0125, .004)), base + V((s_ * .011, -.0115, .0)), tip + V((-s_ * .004, -.0035, -.012))]
        obj("earin", inner, [(0, 1, 2)], EAR)
        for k in range(22):                                         # the tufts that grow across an inner ear
            a = inner[0].lerp(inner[1], rnd(.05, .95)) + V((0, -.001, rnd(0, .008)))
            tube([a, a.lerp(inner[2], rnd(.35, .75)) + V((rnd(-.004, .004), -.004, 0))], .00028, M("tuft", "#b9b2ae", .5), 0, 1)
        # closed eyes: a soft downward curve, with a pale lid above
        e = V((s_ * .023, -.049, .006))
        arc = [e + V((math.cos(a) * .0115, -.0018 * math.sin(a), -math.sin(a) * .0052 + s_ * math.cos(a) * .002)) for a in [math.pi * k / 8 for k in range(9)]]
        tube(arc, .0011, DARK, 4, 2)
        for k in range(7):                                          # whiskers
            a = V((s_ * .012, -.058, -.02 - (k % 3) * .004))
            b = a + V((s_ * rnd(.045, .075), rnd(-.008, .006), rnd(-.022, .01)))
            tube([a, a.lerp(b, .55) + V((0, -.008, .006)), b], .00022, M("whisker", "#cfc8bc", .4), 6, 1)
    obj("nose", [nose + V((-.0065, 0, .0035)), nose + V((.0065, 0, .0035)), nose + V((0, -.0012, -.0035))], [(0, 1, 2)], PINK)
    tube([nose + V((0, -.001, -.0035)), nose + V((0, .001, -.011)), nose + V((.008, .004, -.015))], .0006, DARK, 3, 1)
    tube([nose + V((0, .001, -.011)), nose + V((-.008, .004, -.015))], .0006, DARK, 0, 1)
    bpy.context.view_layer.update()
    for ob in set(sc.collection.objects) - before: ob.matrix_world = T @ ob.matrix_world

def tail(path, r0, r1):
    path = smooth_path([Vector(p) for p in path], 10)
    n = len(path); rows = []
    for i, p in enumerate(path):
        t = i / (n - 1); r = (r0 + (r1 - r0) * t) * (1 if t < .93 else max(.25, (1 - t) / .07))
        ax = (path[min(n - 1, i + 1)] - path[max(0, i - 1)]).normalized()
        a_ = ax.orthogonal().normalized(); b_ = ax.cross(a_)
        rows.append([p + (a_ * math.cos(k / 18 * 2 * math.pi) + b_ * math.sin(k / 18 * 2 * math.pi)) * r for k in range(18)])
    o = loft(rows, SKIN, smooth=80, name="tail")
    def shade(p, t, w):
        i = min(range(n), key=lambda k: (path[k] - p).length_squared)
        return .07 * (.55 if math.sin(i / n * 38) > .55 else 1.15)
    def comb(p):
        i = min(range(n - 1), key=lambda k: (path[k] - p).length_squared)
        return path[i + 1] - path[i]
    coat(o, shade, 9000, (.009, .019), comb, seed=41)

if os.path.exists(GEAR + "cat/scene.gltf"):
    o, gray = scan_cat()
    SEAT = .452
    mn, mx = bounds([o])
    o.data.transform(Matrix.Rotation(math.radians(float(os.environ.get("CATYAW", "-128"))), 4, "Z") @ Matrix.Translation(-(mn + mx) / 2))
    mn, mx = bounds([o]); s_ = px(208, 4.1) / (mx.x - mn.x)
    o.data.transform(Matrix.Scale(s_, 4) @ scale3(1, 1, 1.3))
    mn, mx = bounds([o])
    o.data.transform(Matrix.Translation((xx(655, 4.1) - (mn.x + mx.x) / 2, 4.12 - (mn.y + mx.y) / 2, SEAT - mn.z - .006)))
    bm = bmesh.new(); bm.from_mesh(o.data)                          # tuck her edges down into the cushion
    for v in bm.verts:
        if v.is_boundary: v.co.z = SEAT - .004
    for _ in range(3): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if any(e.other_vert(v).is_boundary for e in v.link_edges) and not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(o.data); bm.free(); o.data.update()
    coat(o, scan_shade(o, gray), 36000)
    build_head(Matrix.Translation(at(728, 757, 3.93)) @ Euler((math.radians(6), math.radians(13), math.radians(-8)), "XYZ").to_matrix().to_4x4() @ Matrix.Scale(1.12, 4))
    paw = stuffed([((xx(748, 3.9), 3.9, SEAT + .016), (.036, .032, .019)), ((xx(724, 3.93), 3.93, SEAT + .02), (.045, .04, .022))])
    coat(paw, lambda p, t, w: .13 * (1 + .3 * mnoise.noise(p * 70)), 2600, (.004, .008), lambda p: V((1, -1, 0)), seed=51)
    tail([(xx(600, 4.25), 4.22, SEAT + .06), (xx(562, 4.08), 4.04, SEAT + .032), (xx(590, 3.9), 3.88, SEAT + .025),
          (xx(650, 3.85), 3.83, SEAT + .022), (xx(712, 3.87), 3.855, SEAT + .018)], .031, .017)
