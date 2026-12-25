"""The low walnut bookcase, its books one by one, the bowl, the box, and a variegated pothos."""
bd = 4.3
def walnut(u0, u1, v0, v1, d=bd, t=.3, m=WALNUT): return pbox(u0, u1, v0, v1, d, t, m, .004)
walnut(1648, 2095, 586, 609)                                            # top
walnut(1650, 1668, 609, 938, m=WALNUT_V); walnut(2078, 2095, 609, 938, m=WALNUT_V)
walnut(1668, 2078, 761, 775, bd + .008, .29); walnut(1668, 2078, 922, 938, bd + .004, .295)
pbox(1668, 2078, 609, 922, bd + .29, .012, timber("back_board", "#241006", .5, "z", 1.2), .001)
walnut(1690, 2060, 938, 952, bd + .03, .02, WALNUT_D)
for u, du in ((1692, -9), (2050, 9)):
    for d_, k in ((bd + .05, 1.0), (bd + .26, .82)):
        a_ = V((xx(u, d_), d_, zz(940, bd))); b_ = V((xx(u + du, d_), d_ + (-.02 if d_ < bd + .1 else .02), .012))
        ax = a_ - b_
        lathe(Matrix.Translation(b_) @ ax.to_track_quat("Z", "Y").to_matrix().to_4x4(), [(.011, 0), (.013, .004), (.026 * k, ax.length)], WALNUT_V, 24)

PAGE = Nodes("page_edge"); PAGE.set("Base Color", PAGE.mix(PAGE.ramp(PAGE.noise(1, 1, (600, 40, 40)), .35, .65), lin("#c4b38c"), lin("#d8caa6"))); PAGE.set("Roughness", .85)
INK_L = M("spine_light", "#d8cdb0", .6); INK_D = M("spine_dark", "#4a4238", .6); GILT = M("gilt", "#b8944a", .35, 1)
def cloth(c): return M("cloth_" + c[1:], c, .72, grain=.14, gscale=90, bump=.7, bscale=800, wear=("#a89878", .14), wscale=40)

SERIF = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Baskerville.ttc")
def title(cx, zc, h, w, ink, y, name):
    """a title stamped down the spine, and a publisher's device at the foot"""
    cu = bpy.data.curves.new("t", "FONT"); cu.body, cu.font = name, SERIF
    cu.size = min(w * .64, .015); cu.offset = cu.size * .012; cu.align_x, cu.align_y = "CENTER", "CENTER"; cu.materials.append(ink)
    while cu.size * .55 * len(cu.body) > h * .72 and cu.size > .004: cu.size *= .92
    o = link(bpy.data.objects.new("t", cu))
    o.matrix_world = Matrix.Translation((cx, y - .0002, zc + h * .08)) @ Matrix.Rotation(math.pi / 2, 4, "Y") @ Matrix.Rotation(math.pi / 2, 4, "X")
    box(Matrix(), (cx, y, zc - h * .38), (w * .3, .0006, .0022), ink, 0)

def upright(u0, u1, vtop, vbot, color, ink, name, lean=0.0, d=bd + .035):
    a, b = at(u0 + .5, vbot, d), at(u1 - .5, vtop, d)
    w, h = b.x - a.x, b.z - a.z
    depth = rnd(.17, .21); c = cloth(color)
    T = Matrix.Translation((a.x, d, a.z)) @ Matrix.Rotation(lean, 4, "Y")
    spine = [(x, y) for x, y in ((0, .006), (w * .12, .0015), (w * .5, 0), (w * .88, .0015), (w, .006), (w, .012), (0, .012))]
    loft([[T @ V((x, y, z)) for x, y in spine] for z in (0, h)], c, smooth=50)
    for x in (0, w - .0024): box(T, (x + .0012, depth / 2 + .006, h / 2), (.0024, depth - .012, h), c, .0006)
    box(T, (w / 2, depth / 2 + .008, h / 2 - .002), (w - .0046, depth - .02, h - .008), PAGE.m, .0005)
    title(a.x + w / 2, a.z + h / 2, h, w, ink, d - .0004, name)

def flat(u0, u1, vtop, vbot, color, name, d=bd + .03):
    a, b = at(u0, vbot, d), at(u1, vtop, d)
    w, h = b.x - a.x, b.z - a.z; c = cloth(color)
    for z in (a.z + .0015, b.z - .0015): box(Matrix(), ((a.x + b.x) / 2, d + .1, z), (w, .2, .003), c, .001)
    box(Matrix(), ((a.x + b.x) / 2, d + .105, (a.z + b.z) / 2), (w - .008, .186, h - .0055), PAGE.m, .001)
    box(Matrix(), (a.x + .004, d + .1, (a.z + b.z) / 2), (.008, .2, h), c, .003)
    box(Matrix(), ((a.x + b.x) / 2, d + .004, (a.z + b.z) / 2), (w, .008, h), c, .0025)
    cu = bpy.data.curves.new("t", "FONT"); cu.body, cu.font, cu.size = name, SERIF, h * .46
    cu.align_y = "CENTER"; cu.materials.append(INK_D if color != "#39434e" else INK_L)
    o = link(bpy.data.objects.new("t", cu)); o.matrix_world = Matrix.Translation((a.x + .025, d - .0012, (a.z + b.z) / 2)) @ Matrix.Rotation(math.pi / 2, 4, "X")

# upper shelf, spine by spine as they stand in the photo; the titles are from the owner's own reading notes
upper = [(1716, 1734, 642, "#8d8570", INK_D, "Free Play"), (1734, 1756, 625, "#d0c4a4", INK_D, "How Music Works"), (1756, 1767, 645, "#cbbd9c", INK_D, "Code"),
         (1767, 1784, 638, "#2f3946", INK_L, "The Rest Is Noise"), (1784, 1804, 645, "#8a3c24", INK_L, "Flash Boys"), (1804, 1826, 625, "#d8ccb2", INK_D, "Gödel, Escher, Bach"),
         (1826, 1842, 642, "#4a5030", GILT, "Thinking in Jazz"), (1842, 1859, 645, "#20242e", INK_L, "Seeing Like a State"), (1859, 1877, 642, "#c09a64", INK_D, "The Waste Land"),
         (1877, 1886, 655, "#3a1c14", GILT, "Hamlet"), (1886, 1901, 660, "#28303c", INK_L, "Moby-Dick")]
for u0, u1, vt, col, ink, name in upper: upright(u0, u1, vt, 761, col, ink, name)
lower = [(1715, 1728, 788, "#444a54", INK_L, "Snow Crash"), (1728, 1741, 790, "#c4a473", INK_D, "The Odyssey"), (1741, 1754, 801, "#33404e", INK_L, "Listen to This"),
         (1754, 1770, 809, "#b98e58", INK_D, "Chord Chemistry"), (1770, 1786, 798, "#8a6c30", INK_D, "Effortless Mastery"), (1786, 1796, 814, "#1c1e24", GILT, "Inferno")]
for u0, u1, vt, col, ink, name in lower: upright(u0, u1, vt, 922, col, ink, name, lean=(-.055 if u0 >= 1770 else 0))
flat(1794, 1971, 901, 922, "#b8aa8a", "Designing Data-Intensive Applications"); flat(1795, 1967, 880, 900, "#39434e", "The Mythical Man-Month")
flat(1796, 1960, 857, 879, "#cabb98", "Thinking in Systems"); flat(1798, 1953, 824, 856, "#b0a488", "Creative Guitar Fundamentals")

# stoneware bowl on its foot
BOWL = speckled("bowl", "#b09a74", "#3c2a1a", .7, 240)
bc = V((xx(1743, bd + .1), bd + .1, zz(586, bd)))
R_ = px(36, bd + .1); hb = px(42, bd + .1)
lathe(Matrix.Translation(bc), [(R_ * .46, 0), (R_ * .5, .006), (R_ * .46, .01), (R_ * .76, hb * .34), (R_ * .97, hb * .66), (R_, hb * .93), (R_ * .97, hb), (R_ * .9, hb * .95), (R_ * .86, hb * .66), (R_ * .5, hb * .3), (0, hb * .26)], BOWL, 64, False)
lathe(Matrix.Translation(bc + V((0, 0, hb * .93))), [(R_ * 1.002, 0), (R_ * .98, .0045), (R_ * .9, .001)], M("rim_glaze", "#5a3a1c", .2, coat=.6), 64, False)
# walnut box: lid, a shadow line, base, a small brass catch
walnut(1810, 1955, 558, 586, bd + .05, .16); walnut(1810, 1955, 539, 555, bd + .05, .16)
pbox(1812, 1953, 555, 558, bd + .053, .154, M("seam", "#0a0503", .9), 0)
cyl(Matrix(), at(1882, 559, bd + .048), .006, .004, BRASS, 16, .001, "y")

# pothos
POT = speckled("pot", "#c9ba9c", "#54402c", .8, 210, .5)
pc = V((xx(2010, bd + .12), bd + .13, zz(586, bd)))
rp = px(37, bd + .12); hp = px(72, bd + .12)
lathe(Matrix.Translation(pc), [(rp * .8, 0), (rp * .86, .004), (rp * .84, .012), (rp * .9, .02), (rp * 1.04, hp * .92), (rp * 1.06, hp), (rp * .98, hp), (rp * .94, hp * .86), (0, hp * .86)], POT, 64, False)
lathe(Matrix.Translation(pc + V((0, 0, hp * .86))), [(rp * .94, 0), (0, .006)], M("soil", "#1c120a", .95, bump=2, bscale=200), 40, False)

def leaf_tex(seed, yellow):
    n = 256
    y, x = np.mgrid[0:n, 0:n].astype(np.float32)
    s = x / n; t = (y / n - .5) * 2                              # s: stalk to tip; t: across
    img = np.zeros((n, n, 3), np.float32) + rgbf("#2e4a16")
    img *= (1 + (vnoise(n, n, 22, seed) - .5) * .5)[..., None]
    blot = vnoise(n, n, (14, 55), seed + 1) * .7 + vnoise(n, n, 7, seed + 2) * .3
    img = mixc(img, rgbf("#b8ac44"), (blot - (.74 - yellow * .16)) * 7)
    for k in range(1, 6):                                        # side veins sweeping to the tip
        line = np.abs(np.abs(t) - np.clip((s - k * .13) * (1.7 - k * .08), 0, 1))
        img = mixc(img, rgbf("#6c8a34"), (1 - line / .018) * (s > k * .13) * .7)
    img = mixc(img, rgbf("#8ea048"), 1 - np.abs(t) / (.03 * (1.2 - s)))
    return np.clip(img, 0, 1)
TEXS = [leaf_tex(60 + i, (.0, .55, .2, .7, -.3)[i]) for i in range(5)]
LEAFM = []
for i, tx in enumerate(TEXS):
    m = image_mat("pothos%d" % i, tx, .28)
    bs = m.node_tree.nodes["Principled BSDF"]; bs.inputs["Coat Weight"].default_value = .25
    LEAFM.append(m)
def heart_w(s):                                                  # half width of a pothos leaf along its length
    return max(0, math.sin(math.pi * min(1, s * .93 + .07)) ** .8 * (1 - s ** 3) * .42 + (.06 if s < .12 else 0))
def leaf(u, v, d, size_px, ang, roll, pitch):
    """a leaf whose middle sits at photo (u, v); ang turns it in the picture (0 points right, +ve down)"""
    L_ = px(size_px, d)
    rot = Matrix.Rotation(ang, 4, "Y") @ Matrix.Rotation(pitch, 4, "X") @ Matrix.Rotation(roll, 4, "Y" if False else "X")
    base = at(u, v, d) - rot.to_3x3() @ V((L_ * .45, 0, 0))
    ns, nt_ = 14, 8
    vs, uv, fs = [], [], []
    for i in range(ns + 1):
        s = i / ns; hw = heart_w(s) * L_
        for j in range(nt_ + 1):
            t = j / nt_ * 2 - 1
            back = -.1 * L_ if s < .1 and abs(t) > .5 else 0      # the two lobes by the stalk
            p = V((s * L_ + back, -abs(t) ** 1.6 * .16 * L_ + .1 * L_ * s ** 2, t * hw))
            vs.append(base + rot.to_3x3() @ p); uv.append((s, .5 + t * .5))
    for i in range(ns):
        for j in range(nt_):
            a = i * (nt_ + 1) + j
            fs.append((a, a + nt_ + 1, a + nt_ + 2, a + 1))
    o = obj("leaf", vs, fs, random.choice(LEAFM))
    lay = o.data.uv_layers.new()
    for li, loop in enumerate(o.data.loops): lay.data[li].uv = uv[loop.vertex_index]
    finish(o, 60)
    return base
STEM = M("stem", "#4a5a22", .5)
soil = pc + V((0, 0, hp * .9))
def stalk(to, d):
    tube([soil + V((rnd(-.03, .03), rnd(-.02, .02), 0)), soil.lerp(to, .55) + V((0, 0, .05)), to], .0028, STEM, 10)
# crown, traced leaf by leaf from the photo: (u, v, length px, angle)
for u, v, sz, ang in ((1929, 456, 76, 2.45), (1923, 497, 46, 2.7), (1955, 462, 52, -2.55), (1991, 417, 40, -1.9), (2035, 403, 36, -1.0), (2022, 440, 66, .5),
                      (1996, 475, 62, 1.9), (1969, 488, 40, 3.0), (2047, 455, 44, .2), (1984, 440, 46, -2.0), (2015, 488, 50, 1.1), (1948, 430, 44, -2.8), (2045, 500, 42, 1.4), (1975, 420, 34, -1.4)):
    d_ = bd + rnd(.0, .12)
    b_ = leaf(u, v, d_, sz, ang, rnd(-.6, .6), rnd(-.5, .2)); stalk(b_, d_)
vine = [soil + V((0, -.02, 0)), at(2006, 512, bd + .0), at(2004, 560, bd - .03), at(2014, 618, bd - .045), at(2004, 672, bd - .05), at(2012, 718, bd - .05), at(1998, 760, bd - .045), at(2016, 798, bd - .04), at(2030, 815, bd - .04)]
tube(vine, .0033, STEM, 10)
for u, v, sz, ang, at_v in ((2030, 610, 44, .4, 600), (1976, 650, 62, 2.6, 635), (2003, 702, 56, 2.2, 690), (2026, 752, 52, .9, 735), (2040, 662, 36, -.4, 655), (2038, 823, 34, 1.3, 800)):
    b_ = leaf(u, v, bd - .06, sz, ang, rnd(-.4, .4), rnd(-.3, .2))
    j = min(vine[2:], key=lambda p: abs(p.z - zz(at_v, bd)))
    tube([j, j.lerp(b_, .5) + V((0, -.004, .006)), b_], .0018, STEM, 8)
