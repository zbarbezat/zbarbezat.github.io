"""A compact mechanical keyboard: sculpted two-tone keycaps with legends in an aluminium case."""
kd0, kd1 = 3.952, 4.102
kx0, kx1 = xx(835, kd0), xx(1070, kd0)
kw_, kh_ = kx1 - kx0, kd1 - kd0
T = frame(((kx0 + kx1) / 2, (kd0 + kd1) / 2, TOP + .001), rx=math.radians(5))
CASE_ = M("kb_case", "#1c1b1a", .34, .55, grain=.06)
slab(T @ Matrix.Translation((0, 0, .001)), kw_, kh_, .013, .006, CASE_, .0022)
slab(T @ Matrix.Translation((0, 0, .013)), kw_ - .008, kh_ - .008, .0016, .004, M("kb_plate", "#0c0c0c", .6), .0004)
CREAM = M("key_cream", "#d8c8a4", .48, grain=.04, bump=.25, bscale=900)
GREY = M("key_grey", "#73685a", .48, grain=.04, bump=.25, bscale=900)
ACCENT = M("key_rust", "#8a4a2e", .48, bump=.25, bscale=900)
LEG_D = M("legend_dark", "#3a332a", .6); LEG_L = M("legend_light", "#d8ccb0", .6)
unit = (kw_ - .012) / 15.6
rowh = (kh_ - .012) / 5
def cap(cx, cy, w, m, label, row):
    """keycap: a tapered, dished block; row changes its height a touch (sculpted profile)"""
    z = .0145; h = .0108 + (.0016 if row in (0, 4) else .0006 if row == 1 else 0)
    bw, bh = w - .0016, rowh - .0016
    rings = []
    for k, (inset_x, inset_y, zz_, rad) in enumerate(((0, 0, 0, .0022), (.0003, .0003, h * .35, .0026), (.0022, .002, h * .9, .003), (.0028, .0026, h, .0032), (.0046, .0044, h - .0009, .003))):
        rings.append([T @ V((cx + x, cy + y + inset_y * .4, z + zz_)) for x, y in rrect(bw - 2 * inset_x, bh - 2 * inset_y, rad, 3)])
    loft(rings, m, smooth=50)
    if label:
        cu = bpy.data.curves.new("l", "FONT"); cu.body, cu.font = label, MONO
        cu.size = .0085 if len(label) == 1 else .005; cu.align_x, cu.align_y = "CENTER", "CENTER"
        cu.materials.append(LEG_L if m in (GREY, ACCENT) else LEG_D)
        o = link(bpy.data.objects.new("l", cu)); o.matrix_world = T @ Matrix.Translation((cx, cy + .001, z + h - .0006))
ROWS = [[("esc", 1, "a")] + [(c, 1, "c") for c in "1234567890-="] + [("bksp", 2, "g"), ("del", 1, "g")],
        [("tab", 1.5, "g")] + [(c, 1, "c") for c in "QWERTYUIOP[]"] + [("\\", 1.5, "g"), ("pgup", 1, "g")],
        [("caps", 1.75, "g")] + [(c, 1, "c") for c in "ASDFGHJKL;'"] + [("enter", 2.25, "a"), ("pgdn", 1, "g")],
        [("shift", 2.25, "g")] + [(c, 1, "c") for c in "ZXCVBNM,./"] + [("shift", 1.75, "g"), ("up", 1, "g"), ("end", 1, "g")],
        [("ctrl", 1.25, "g"), ("opt", 1.25, "g"), ("cmd", 1.25, "g"), ("", 6.25, "c"), ("cmd", 1, "g"), ("fn", 1, "g"), ("ctrl", 1, "g"), ("left", 1, "g"), ("down", 1, "g"), ("right", 1, "g")]]
ARROWS = {"up": "\u2191", "down": "\u2193", "left": "\u2190", "right": "\u2192"}
for r, row in enumerate(ROWS):
    total = sum(w for _, w, _ in row)
    x = -total * unit / 2
    cy = (2 - r) * rowh
    for lab, w, kind in row:
        cap(x + w * unit / 2, cy, w * unit, {"c": CREAM, "g": GREY, "a": ACCENT}[kind], ARROWS.get(lab, lab), r)
        x += w * unit
# ---------------------------------------------------------------- mouse: an asymmetric shell, wheel, thumb buttons
GRAPH = M("mouse", "#1d1d20", .42, grain=.04)
mdp = 4.1
c = V((xx(1170, mdp), mdp, TOP))
L_, Wd = px(67, mdp), .075
def shell_ring(s):
    """cross-section at s (0 nose, 1 heel)"""
    x = (s - .5) * L_
    wid = Wd / 2 * (math.sin(math.pi * (.08 + .84 * s)) ** .55)
    hgt = .046 * (math.sin(math.pi * (.06 + .86 * s ** 1.15)) ** .8)
    pts = []
    for i in range(21):
        a = math.pi * i / 20
        side = math.cos(a)
        pts.append(V((x, side * wid * (1 + .06 * (side > 0)), .003 + math.sin(a) ** .72 * hgt * (1 - .14 * side))))
    pts += [V((x, -wid * .85, .0015)), V((x, wid * .85, .0015))]
    return pts
Mm = Matrix.Translation(c) @ Matrix.Rotation(math.radians(12), 4, "Z")
loft([[Mm @ p for p in shell_ring(i / 18)] for i in range(19)], GRAPH, smooth=60)
cyl(Mm, (-L_ * .2, 0, .036), .0095, .008, ALUM, 24, .002, "y")
for dx in (-.008, .02):
    slab(Mm @ Matrix.Translation((dx, -Wd * .47, .019)) @ Matrix.Rotation(math.pi / 2, 4, "X"), .024, .007, .004, .003, M("btn", "#2a2a2e", .35), .001)
tube([Mm @ V((-L_ * .42, 0, .024)), Mm @ V((-L_ * .24, 0, .044))], .0007, MATTE, 0)
