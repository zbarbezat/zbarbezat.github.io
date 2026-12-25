"""Second basement: every object placed from pixel measurements of the approved photo (2048x1152),
then weathered. Same command line as basement.py, whose helpers and base objects it reuses."""
import os
ROOT = "/Users/zak/src/site-redesign/"
src = open(ROOT + "blender/basement.py").read()
src = src[:src.index("# ================================================================ build")]

def sub(a, b, n=1):
    global src
    assert src.count(a) == n, (a, src.count(a))
    src = src.replace(a, b)

# ---- the shell and window, to the photo's proportions
sub("BACK, LEFT, RIGHT, CEIL = 5.0, -1.86, 2.35, 1.87", "BACK, LEFT, RIGHT, CEIL = 5.0, -1.81, 2.35, 1.90")
sub("at(578, 232, BACK).x, at(882, 232, BACK).x, at(578, 232, BACK).z, at(578, 90, BACK).z",
    "at(585, 196, BACK).x, at(860, 196, BACK).x, at(585, 196, BACK).z, at(585, 40, BACK).z")
sub('lin("#8b938f"), bump=1.6, stains=.55, value=1.25', 'lin("#9aa5a6"), bump=2.6, stains=.42, value=1.5')
# ---- the guitar, registered to where it stands in the photo (outline still from your own picture)
sub("S = .00141\n    def q(px, py): return ((px - 137) * S, (778 - py) * S)\n    base = at(742, 1028, 3.52)\n    T = frame((base.x, base.y, max(.15, base.z)), rz=.16, rx=-.13)",
    """GD = 3.45
    S = 1.08 * GD / F
    def q(px, py):
        u = 756 + (px - 136) * 1.08 + 36 * min(1.25, max(0, (505 - py) / 357))
        if py >= 505: v = 742 + (py - 527) * 1.08
        elif py >= 148: v = 718 - (505 - py) * .969
        else: v = 372 - (148 - py) * .91
        return ((u - 1024) * GD / F, H - (v - V0) * GD / F)
    base = at(752, 1120, GD)
    T = frame((0, GD, 0))""")
sub("yoke = T @ Vector((sx * .115, 0, q(137 + sx * 80, 772)[1]))", "yoke = T @ Vector((q(136 + sx * 72, 768)[0], 0, q(136 + sx * 72, 772)[1]))")
sub('M("amber", "#663d14"', 'M("amber", "#6e4b1e"')
sub('M("guard", "#a79a7a"', 'M("guard", "#87836f"')
sub('M("maple", "#916729"', 'M("maple", "#8a6c34"')
sub('(.0, -.04, z), "electro-harmonix"', '(.0, -.04, z), "electro-harmonix"') if False else None
sub('tube([(LEFT, 4.82, CEIL - .035)', '0 and tube([(LEFT, 4.82, CEIL - .035)')
sub('for x in (-1.2, -.1, 1.0, 1.9): cyl(Matrix(), (x, 4.82', 'for x in (): cyl(Matrix(), (x, 4.82')
sub('lin("#5a4636"), bump=1.4', 'lin("#2a211a"), bump=1.6')
sub('lin("#3a2e24"), bump=1.0', 'lin("#1a1510"), bump=1.0')
# a chunkier, more beaten window frame
sub('(.05, .08, wz1 - wz0 + .08)), ((wx1', '(.062, .1, wz1 - wz0 + .1)), ((wx1')
sub('wear=("#3f3a30", .45), wscale=26', 'wear=("#35302a", .7), wscale=19')
sub('"#060607", "#3a3c42", 200', '"#030304", "#1c1d20", 200')
sub('M("night", (.004, .006, .012)', 'M("night", (.0022, .0018, .0018)')
sub('RUBBER = M("rubber", "#0c0c0d", .6', 'RUBBER = M("rubber", "#1a1a1c", .42')
sub('"#3d3a35")            # flaked', '"#5a5a54")            # flaked')
sub('.625, .635, .8)', '.62, .66, .45)')
sub('("Miller", .075, .024, SCRIPT, red), ("HIGH LIFE", .052, .0135, BOLD, red)', '("Miller", .073, .034, SCRIPT, red), ("HIGH LIFE", .05, .019, BOLD, red)')
sub("return rows(429, h - 8, 5), rows(8, 150, 4)", '''def soft_(p):
        for _ in range(3):
            p = [((p[i - 1][0] + 2 * p[i][0] + p[(i + 1) % len(p)][0]) / 4, (p[i - 1][1] + 2 * p[i][1] + p[(i + 1) % len(p)][1]) / 4) for i in range(len(p))]
        return p
    return soft_(rows(429, h - 8, 4)), soft_(rows(8, 150, 2))''')
sub("for sx in (-1, 1):\n        tube([T @ Vector((sx * .03, -.06, .68))", "for sx in ():\n        tube([T @ Vector((sx * .03, -.06, .68))")
exec(src)

random.seed(23)
FK = F

def px(d):
    return d / F

def beam(a, b, w, h, m, bev=.004):
    """a square-section member from a to b"""
    a, b = Vector(a), Vector(b); d = b - a
    q = d.to_track_quat("X", "Z").to_matrix().to_4x4()
    return box(Matrix.Translation((a + b) / 2) @ q, (0, 0, 0), (d.length, w, h), m, bev)

def droop(a, b, sag, r, m, n=1):
    a, b = Vector(a), Vector(b)
    mid = a.lerp(b, .5) + Vector((rnd(-.01, .01), rnd(-.01, .01), -sag))
    tube([a, a.lerp(mid, .5) + Vector((0, 0, -sag * .25)), mid, mid.lerp(b, .5) + Vector((0, 0, -sag * .25)), b], r, m, 10, 3)

def path_px(pts, r, m, smooth=10):
    tube([at(u, v, d) for u, v, d in pts], r, m, smooth, 3)

# ================================================================ Christmas lights, bulb for bulb
PINK, RED, AMB, GRN, TEAL, BLUE, WARM, MAG = BULB_COLS[4], BULB_COLS[0], BULB_COLS[3], BULB_COLS[1], (.02, .7, .75), BULB_COLS[2], BULB_COLS[5], (1.0, .03, .5)
BULB_COLS += [TEAL, MAG]
SEEN = []

def lamp(p, d, col, big=1.0):
    """a small faceted C7 glass on its socket; the light leaves from just outside the glass"""
    k = bulb_count[0]; bulb_count[0] += 1
    d = Vector(d).normalized()
    T = Matrix.Translation(Vector(p)) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(.92 * big, 4)
    wire = M("wire_green", "#0b1a11", .5)
    lathe(T, [(.0048, -.022), (.0072, -.018), (.0072, .002), (.0058, .006)], wire, 12)
    lit = GROUP is None or k % 3 == GROUP
    m = M(f"glass{BULB_COLS.index(col)}{'' if lit else 'off'}", col, .15, emit=1.4 if lit else 0)
    lathe(T, [(.0055, .006), (.0094, .016), (.0102, .024), (.0085, .034), (.005, .043), (.0015, .050), (0, .052)], m, 9, False)
    o = sc.collection.objects[-1]; o.visible_shadow = o.visible_diffuse = False
    o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    q_ = T @ Vector((0, 0, .028))
    SEEN.append([(1024 + q_.x / q_.y * F) / 2048, (V0 - (q_.z - H) / q_.y * F) / 1152, .0125 * big / q_.y * F / 2048, list(col)])
    if not lit: return
    L = bpy.data.lights.new("b", "POINT"); L.energy, L.color, L.shadow_soft_size = .34 * big, col, .012
    o = link(bpy.data.objects.new("b", L)); o.location = T @ Vector((0, 0, .03))
    o.visible_camera = o.visible_transmission = False

def string(items, d0=4.86, sag=.012, extra=True):
    """items: (u, v, colour or None for a bare bend, depth, size) in photo pixels"""
    pts, lamps = [], []
    for it in items:
        u, v, col = it[:3]
        d = it[3] if len(it) > 3 else d0
        big = it[4] if len(it) > 4 else 1.0
        p = at(u, v, d)
        if col is None: pts.append(p); continue
        aim = Vector((rnd(-.6, .6), rnd(-.9, -.2), rnd(-1.0, .4))).normalized()
        base = p - aim * .022 * big
        lamps.append((base, aim, col, big))
        pts.append(base - aim * .016 * big + Vector((0, .006, .012)))
    wire = M("wire_green", "#0b1a11", .5)
    path = smooth_path(pts, 14)
    for phase in (0, math.pi):
        out, run = [], 0.0
        for a, b in zip(path, path[1:]):
            t = (b - a).normalized(); s = t.orthogonal().normalized(); up = t.cross(s)
            out.append(a + (s * math.cos(run * 85 + phase) + up * math.sin(run * 85 + phase)) * .0038)
            run += (b - a).length
        tube(out, .0021, wire, 0, 2)
    if extra:                                                    # the spare slack that always ends up twisted round it
        for a, b in zip(pts, pts[1:]):
            if random.random() < .6: droop(a, b, rnd(.015, .06), .0019, wire)
    for base, aim, col, big in lamps:
        tube([base - aim * .016 * big, base - aim * .016 * big + Vector((0, .006, .012))], .0022, wire, 0, 2)
        lamp(base, aim, col, big)

def lights2():
    R_, G_, B_, A_, P_, T_, W_, M_ = RED, GRN, BLUE, AMB, PINK, TEAL, WARM, MAG
    string([(-20, 40, None, 3.7), (55, 22, P_, 4.0), (110, 8, None, 4.6), (150, 20, None), (163, 36, A_, 4.8, 1.3), (180, 70, None), (184, 99, T_, 4.86, 1.15),
            (205, 125, None), (221, 150, A_, 4.9, .8), (236, 180, R_, 4.88, 1.7), (258, 212, None), (300, 262, None)], extra=False)
    string([(150, 20, None), (230, 5, None), (286, 12, R_), (333, 35, G_, 4.84, 1.1), (366, 8, P_), (393, 2, B_), (450, -10, None), (524, 28, P_), (600, -5, None), (760, 8, None),
            (890, 40, None), (940, 90, R_), (971, 78, G_), (974, 62, G_, 4.9, .8), (990, 122, P_), (1010, 135, None), (1029, 143, R_), (1050, 145, None),
            (1074, 156, R_, 4.86, .9), (1095, 160, None), (1114, 163, G_, 4.86, .8), (1135, 160, None), (1157, 158, T_), (1176, 122, G_), (1188, 135, R_, 4.86, .9),
            (1209, 139, P_, 4.84, 1.25), (1228, 122, None), (1250, 115, A_), (1275, 104, None), (1307, 89, B_, 4.8, 1.3)])
    string([(880, 30, None, 4.9), (1000, 58, None), (1120, 122, None), (1230, 110, None), (1366, 100, R_, 4.7, .8), (1375, 20, W_, 4.3), (1435, 28, P_, 4.2, 1.1),
            (1490, 45, None, 4.3), (1538, 70, A_, 4.4), (1586, 46, M_, 4.4, 1.1), (1609, 81, G_, 4.45, .8), (1640, 59, T_, 4.4, .9), (1690, 40, None, 4.4),
            (1729, 48, M_, 4.4, 1.1), (1790, 38, G_, 4.45, .85), (1808, 69, A_, 4.5), (1836, 40, None, 4.4), (1861, 34, B_, 4.3, 1.45), (1893, 25, T_, 4.3, .9),
            (1940, 40, None, 4.4), (1988, 23, A_, 4.3, 1.5), (2060, 20, None, 4.3)], d0=4.4)
    string([(1930, 30, None, 4.5), (1997, 75, R_, 4.6), (2008, 60, None, 4.6), (2021, 93, R_, 4.6), (2070, 110, None, 4.6)], d0=4.6)
    # their reflections in the black panes, and a yard light beyond
    for u, v, col, s in ((603, 66, RED, 1), (616, 74, RED, .7), (692, 90, AMB, .8), (731, 119, PINK, 1.1), (714, 137, BLUE, .8), (746, 124, BLUE, .9), (760, 129, BLUE, .9),
                         (805, 162, AMB, .9), (600, 140, AMB, .5)):
        cyl(Matrix(), at(u, v, 5.05), .006 * s, .002, M(f"refl{BULB_COLS.index(col)}", col, 1, emit=1.3), 10, axis="y")

# ================================================================ ceiling, services, the left corner
def overhead():
    wood = M("beam_wood", "#1b1510", .75, grain=.5, gscale=14, bump=1.4, bscale=55, wear=("#57483a", .25), wscale=11)
    dark = M("sooty", "#14110e", .9, grain=.3)
    beam(at(880, 22, 4.86), at(1400, 68, 4.78), .16, .085, wood, .008)
    beam(at(1330, 40, 4.7), at(2100, -5, 3.9), .14, .1, wood, .008)
    beam(at(-40, -30, 4.2), at(900, -8, 4.9), .12, .075, wood, .008)
    for u in (560, 880, 1180, 1420, 1700, 1960):
        beam(at(u, -14, 4.95), at(u + (u - 1024) * .55, -90, 3.2), .055, .17, wood)
    iron = M("cast_iron", "#2b2a29", .6, .7, bump=1, bscale=160, wear=("#5a3418", .3), wscale=8)
    path_px([(1340, 66, 4.82), (1600, 108, 4.84), (1850, 96, 4.8), (2090, 60, 4.7)], .016, iron, 4)
    for k in range(5):                                            # old cloth-covered runs stapled along the joists
        v0_ = rnd(20, 70)
        path_px([(1280, v0_, 4.9), (1450, v0_ + rnd(20, 60), 4.92), (1640, v0_ + rnd(30, 80), 4.9), (1800, v0_ + rnd(0, 50), 4.86), (2080, v0_ - rnd(0, 30), 4.7)], rnd(.003, .0055), RUBBER)
    loop = M("twine", "#6a5236", .9)
    path_px([(976, 10, 4.8), (984, 46, 4.8), (974, 82, 4.8), (986, 98, 4.8), (996, 70, 4.8), (988, 42, 4.8), (1000, 12, 4.8)], .004, loop)
    path_px([(880, 74, 4.9), (940, 40, 4.85), (1010, 6, 4.8)], .0025, loop, 0)

def corner():
    cloth = M("cord_cloth", "#0d0d0e", .7, bump=.6, bscale=700)
    path_px([(118, -20, 4.55), (122, 60, 4.7), (124, 150, 4.74), (118, 300, 4.78), (108, 420, 4.8), (103, 600, 4.6)], .0065, cloth)
    path_px([(196, -10, 4.93), (190, 70, 4.94), (186, 200, 4.95), (184, 380, 4.95)], .012, M("conduit", "#3a3b3a", .55, .7, wear=("#4a3020", .25)))
    path_px([(262, -20, 4.9), (230, 25, 4.93), (216, 80, 4.94), (214, 240, 4.95), (213, 372, 4.95)], .012, M("conduit", "#3a3b3a", .55, .7))
    jb = M("jbox", "#222426", .55, .7, wear=("#5a3a22", .25))
    c = at(205, 408, 4.92)
    box(Matrix(), c, (.15, .08, .12), jb, .008)
    box(Matrix(), c + Vector((-.012, -.048, .008)), (.085, .02, .08), BLACK, .006)
    for du, dv in ((-30, -18), (28, -16), (-30, 16), (30, 18)):
        cyl(Matrix(), at(205 + du, 408 + dv, 4.87), .007, .01, STEEL, 12, axis="y")
    for u, x1 in ((190, 175), (210, 260), (228, 238), (222, 205)):
        path_px([(u, 432, 4.9), (u + rnd(-12, 12), 480, 4.86), (x1 + rnd(-20, 20), 545, 4.84), (x1, 640, 4.8), (x1 + 25, 760, 4.75)], .0055, RUBBER)
    path_px([(245, 405, 4.9), (262, 440, 4.86), (258, 520, 4.84), (240, 560, 4.8)], .004, RUBBER)
    path_px([(352, 345, 4.92), (338, 430, 4.93), (322, 500, 4.9), (335, 600, 4.85)], .0045, RUBBER)
    path_px([(492, 340, 4.85), (496, 430, 4.8), (482, 520, 4.75), (500, 640, 4.7)], .0045, RUBBER)

# ================================================================ the Deluxe, with its cloth woven thread by thread
def weave(T, x0, x1, z0, z1, y, warp, weft, pitch_x, pitch_z, r):
    nz_ = int((z1 - z0) / pitch_z)
    for j in range(nz_ + 1):
        z = z0 + j * pitch_z
        n = int((x1 - x0) / (pitch_x / 2))
        tube([T @ Vector((x0 + i * pitch_x / 2, y + (1 if (i + 2 * j) % 4 < 2 else -1) * r * .8, z + rnd(-.0004, .0004))) for i in range(n + 1)], r, weft, 0, 2)
    for i in range(int((x1 - x0) / pitch_x) + 1):
        x = x0 + i * pitch_x
        tube([T @ Vector((x + rnd(-.0004, .0004), y + r * .5, z0)), T @ Vector((x, y + r * .5, z1))], r * .65, warp, 0, 1)

def deluxe2():
    d = 3.93
    w, dp, h = .64, .36, .635
    T = frame((at(378, 800, d).x, d + .1, .14), .44)
    box(T, (0, .014, h / 2), (w, dp - .028, h), TOLEX, .024)
    for x in (-w / 2 + .017, w / 2 - .017): box(T, (x, -dp / 2 + .014, h / 2), (.034, .034, h), TOLEX, .01)
    for z in (.017, h - .017): box(T, (0, -dp / 2 + .014, z), (w, .034, .034), TOLEX, .01)
    zp = h - .095
    y = -dp / 2
    box(T, (0, y + .03, (h - .14) / 2 + .02), (w - .06, .006, h - .15), M("baffle", "#08080a", .8), .001)
    weave(T, -w / 2 + .036, w / 2 - .036, .04, h - .155, y + .018, M("thread_dark", "#3e4046", .6), M("thread_silver", "#8f9296", .38, .35, grain=.35, gscale=120), .0075, .0085, .0029)
    for a, b in (((-w / 2 + .034, .036), (w / 2 - .034, .036)), ((-w / 2 + .034, h - .148), (w / 2 - .034, h - .148)), ((-w / 2 + .034, .036), (-w / 2 + .034, h - .148)), ((w / 2 - .034, .036), (w / 2 - .034, h - .148))):
        tube([T @ Vector((a[0], y + .006, a[1])), T @ Vector((b[0], y + .006, b[1]))], .0032, ALU, 0)
    panel = M("panel_black", "#0c0c0f", .25, grain=.15, wear=("#3a3a3a", .08), wscale=60)
    box(T, (0, y + .012, zp + .008), (w - .056, .012, .106), panel, .002)
    silver = M("panel_print", "#c9ccd0", .4, emit=.012)
    box(T, (0, y + .0055, zp - .043), (w - .06, .0012, .0022), silver, 0)
    cap = M("knob_cap", "#c9ccd0", .2, 1, bump=.4, bscale=900)
    names = ["VOLUME", "TREBLE", "BASS", "VOLUME", "TREBLE", "BASS", "REVERB", "SPEED", "INTENSITY"]
    for i in range(8):
        x = -.19 + i * .0425
        knob(T, (x, y + .006, zp + .006), .0125, .023, cap=cap)
        text(T, (x, y + .0045, zp - .027), names[i], .0085, silver)
        for k in range(10):                                       # the printed scale round each knob
            a = -.6 + k * .49
            box(T, (x + .0205 * math.cos(a), y + .0055, zp + .006 + .0205 * math.sin(a)), (.0014, .001, .0014), silver, 0)
    for x in (-.262, -.232):
        lathe(T @ Matrix.Translation((x, y + .006, zp + .004)) @ Matrix.Rotation(math.pi / 2, 4, "X"), [(.0105, 0), (.0105, .005), (.0065, .007), (.006, .014), (0, .015)], CHROME, 20)
    text(T, (.17, y + .004, zp + .026), "Deluxe", .037, silver, SCRIPT, offset=.0003)
    text(T, (.197, y + .004, zp - .003), "Reverb-Amp", .03, silver, SCRIPT, offset=.0003)
    text(T, (.21, y + .004, zp - .027), "FENDER ELEC. INST. CO.", .0072, silver)
    lathe(T @ Matrix.Translation((.262, y + .006, zp + .012)) @ Matrix.Rotation(math.pi / 2, 4, "X"), [(.0135, 0), (.0135, .007), (.009, .009)], CHROME, 24)
    lathe(T @ Matrix.Translation((.262, y - .004, zp + .012)) @ Matrix.Rotation(math.pi / 2, 4, "X"), [(.0085, 0), (.0075, .004), (.004, .007), (0, .008)], M("jewel", "#ff1420", .08, emit=9), 10, False)
    # the raised script badge, running uphill with its tail
    B = T @ Matrix.Translation((-.155, y + .002, h - .265)) @ Matrix.Rotation(-.5, 4, "Y")
    edge = M("logo_edge", "#08080a", .35); chrome_l = M("logo_chrome", "#cfd3d8", .18, .85, emit=.02)
    text(B, (0, .002, 0), "Fender", .11, edge, SCRIPT, offset=.0042)
    text(B, (0, -.003, 0), "Fender", .11, chrome_l, SCRIPT, offset=.0013)
    tube([B @ Vector((-.098, -.004, -.03)), B @ Vector((-.02, -.004, -.029)), B @ Vector((.062, -.004, -.024))], .0036, chrome_l)
    cyl(T, (.17, y + .012, .15), .006, .006, CHROME, 14, axis="y")
    corners(T, w, dp, h, .034)
    strap_handle(T, -.12, .12, .02, h)
    for x in (-.21, .21): cyl(T, (x, -.04, -.01), .02, .02, RUBBER, 18)
    # a lead thrown over the top and down the front
    pts = [(.1, .1, h + .012), (-.12, .02, h + .014), (-.2, -.08, h + .016), (-.215, y - .004, h - .03), (-.222, y - .006, h - .19), (-.24, y - .006, h - .33), (-.27, y - .03, .1), (-.32, -.05, -.13)]
    tube([T @ Vector(p) for p in pts], .0062, RUBBER, 12)
    tube([T @ Vector(p) for p in [(.02, .08, h + .01), (-.19, .1, h + .012), (-.3, .14, h - .1), (-.33, .15, .2)]], .0055, RUBBER, 10)
    cyl(T, (.22, -.01, h + .004), .018, .007, CHROME, 24)
    crate = frame((T.translation.x, T.translation.y, 0), .44)
    milk_crate(crate, .5, .28, .13, "#18100e")
    can(T @ Matrix.Translation((-.09, -.07, h)) @ Matrix.Rotation(-.35, 4, "Z") @ Matrix.Scale(1.36, 4))

# ================================================================ the flight case in your lap
def prism(corners_, z0, z1, m, bev=.004):
    vs = [Vector((x, y, z)) for z in (z0, z1) for x, y in corners_]
    fs = [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
    return finish(bevelled(obj("prism", vs, fs, m), bev))

def case2():
    FR = Vector((-.705, 2.52, 0)); FL = Vector((-.86, 1.72, 0)); BL = Vector((-1.45, 3.18, 0))
    BK = FL + (BL - FR)
    top = .645
    ply = M("laminate", "#0d1016", .36, bump=.6, bscale=320, wear=("#70747a", .24), wscale=21, grain=.3)
    alu = M("case_alu", "#7d8288", .42, 1, grain=.35, gscale=45, wear=("#3c3832", .35), wscale=34, bump=.5, bscale=200)
    ring = [FR, FL, BK, BL]
    prism([(p.x, p.y) for p in ring], 0, top, ply, .003)
    for z in (top, top - .17, .03):
        for i in range(4):
            a, b = ring[i] + Vector((0, 0, z)), ring[(i + 1) % 4] + Vector((0, 0, z))
            beam(a, b, .03, .032, alu, .011)
            n = int((b - a).length / .048)
            for k in range(1, n):                                  # a rivet every couple of inches
                p = a.lerp(b, k / n)
                out = (p - Vector((sum(q.x for q in ring) / 4, sum(q.y for q in ring) / 4, p.z))).normalized()
                lathe(Matrix.Translation(p + out * .0155) @ out.to_track_quat("Z", "Y").to_matrix().to_4x4(), [(.0062, 0), (.0045, .0028), (0, .004)], CHROME, 10, False)
                lathe(Matrix.Translation(p + Vector((0, 0, .016))), [(.0058, 0), (.004, .0026), (0, .0036)], CHROME, 10, False)
    for p in ring:
        beam(p + Vector((0, 0, .03)), p + Vector((0, 0, top)), .034, .034, alu, .012)
        for z in (top, top - .17, .03):
            lathe(Matrix.Translation(p + Vector((0, 0, z))), [(0, -.033), (.026, -.022), (.035, 0), (.027, .02), (0, .028)], alu, 14, False)
    mid = FR.lerp(FL, .45); n_ = Vector((FR.y - FL.y, FL.x - FR.x, 0)).normalized()
    B = Matrix.Translation(mid + n_ * .008 + Vector((0, 0, top - .17))) @ n_.to_track_quat("-Y", "Z").to_matrix().to_4x4()
    box(B, (0, 0, 0), (.09, .008, .11), alu, .003)
    cyl(B, (0, -.006, 0), .026, .006, CHROME, 24, axis="y")
    box(B, (0, -.013, 0), (.04, .007, .012), STEEL, .002)
    red_t = M("red_tape", "#6e1c16", .6, wear=("#2a2422", .3), wscale=60)
    beam(BL.lerp(BK, .25) + Vector((0, 0, top + .019)), BL.lerp(BK, .25).lerp(FR, .22) + Vector((0, 0, top + .019)), .028, .0015, red_t, 0)
    for _ in range(4):
        p = FR.lerp(BL, rnd(.2, .8)).lerp(FL.lerp(BK, rnd(.2, .8)), rnd(.2, .8))
        box(Matrix.Translation((p.x, p.y, top + .0015)) @ Matrix.Rotation(rnd(-1, 1), 4, "Z"), (0, 0, 0), (rnd(.05, .15), rnd(.025, .05), .0008), CANVAS_TAPE, .0002)

# ================================================================ a rucksack slumped against the amp
def rucksack():
    d = 3.55
    T = frame((at(455, 990, d).x, d, at(455, 990, d).z), -.2, -.12, .42)
    creased(soft(T, (.42, .26, .45), NYLON, .014, 4, .35), deep=.007, size=.1, seed=1)
    creased(soft(T @ Matrix.Translation((.11, .0, -.2)) @ Matrix.Rotation(.3, 4, "Y"), (.34, .26, .2), NYLON, .012, 12, .1), deep=.006, size=.09, seed=2)
    soft(T @ Matrix.Translation((-.02, -.1, -.03)), (.25, .09, .27), NYLON2, .012, 9, .2)
    zipper(T, [(-.13, -.14, .06), (-.04, -.165, .11), (.06, -.16, .09), (.12, -.135, .03)])
    zipper(T, [(-.16, -.07, .15), (-.06, -.125, .2), (.07, -.12, .19), (.15, -.07, .11)])
    strap = M("webbing", "#17181b", .7, bump=1.4, bscale=500)
    path = [(.02, -.03, .24), (.075, -.13, .17), (.095, -.17, .03), (.11, -.165, -.09), (.14, -.14, -.21), (.16, -.08, -.27)]
    for dx in (-.012, .012):
        tube([T @ Vector((x + dx, y, z)) for x, y, z in path], .006, strap, 8)
    for z, x, y in ((.02, .097, -.176), (-.13, .12, -.163)):
        for c, s in (((0, 0, .013), (.05, .008, .007)), ((0, 0, -.013), (.05, .008, .007)), ((-.022, 0, 0), (.007, .008, .032)), ((.022, 0, 0), (.007, .008, .032))):
            box(T @ Matrix.Translation((x, y, z)), c, s, STEEL, .002)
    tube([T @ Vector(p) for p in [(-.07, .03, .22), (-.03, .0, .29), (.04, .02, .27), (.07, .05, .21)]], .012, strap, 8)

# ================================================================ PA speaker, leaning on its stand
def pa2():
    d = 4.6; c = at(449, 177, d)
    body = M("pa_plastic", "#141416", .48, bump=.7, bscale=240, wear=("#4a4844", .06), wscale=26)
    T = frame((c.x, c.y, c.z), .22, 0, .145)
    w, h = .405, .625
    vs = [T @ Vector((sx * (w / 2 if y < 0 else w / 3.1), y, sz * (h / 2 if y < 0 else h / 2 - .06))) for y in (-.11, .15) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    finish(bevelled(obj("pa", vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], body), .038, 5))
    for x, z, sx, sz in ((-w / 2 + .022, 0, .044, h - .02), (w / 2 - .022, 0, .044, h - .02), (0, h / 2 - .022, w - .05, .044), (0, -h / 2 + .022, w - .05, .044)):
        box(T, (x, -.119, z), (sx, .02, sz), body, .008)
    mesh_m = grille_mat("pa_cloth", "#060607", "#34363a", 150)
    box(T, (0, -.118, 0), (w - .09, .008, h - .09), mesh_m, .003)
    box(T, (0, -.127, .105), (w - .09, .006, .012), body, .003)
    badge = T @ Matrix.Translation((.01, -.128, -h / 2 + .095))
    box(badge, (0, 0, 0), (.046, .006, .046), STEEL, .003)
    box(badge, (0, -.0035, 0), (.032, .002, .032), BLACK, .001)
    for x in (-.12, .12): box(T, (x, -.04, -h / 2 - .008), (.045, .07, .022), body, .006)
    cyl(T, (0, .02, -h / 2 - .045), .03, .11, BLACK)
    knob(T, (.032, -.012, -h / 2 - .06), .012, .018)
    hub = at(430, 468, d)
    foot_z = 0
    cyl(Matrix(), (hub.x, hub.y, (c.z - h / 2) / 2), .016, c.z - h / 2, BLACK, 20)
    cyl(Matrix(), (hub.x, hub.y, hub.z), .042, .05, BLACK, 24, .006)
    cyl(Matrix(), (hub.x, hub.y, hub.z + .15), .025, .045, BLACK, 24)
    for k in range(3):
        a = k * 2.094 + .35
        foot = Vector((hub.x + .46 * math.cos(a), hub.y + .3 * math.sin(a), .016))
        beam((hub.x, hub.y, hub.z), foot, .022, .022, BLACK, .006)
        beam((hub.x, hub.y, .25), Vector((hub.x, hub.y, hub.z)).lerp(foot, .55), .012, .012, BLACK, .003)
        cyl(Matrix(), foot, .022, .025, RUBBER, 14)
    path_px([(505, 345, 4.7), (520, 420, 4.72), (512, 560, 4.7), (530, 700, 4.6)], .0055, RUBBER)

# ================================================================ drums, where the photo has them
def drum_kit2():
    wrap = M("wrap", "#2b2b30", .13, .35, grain=.75, gscale=38, coat=1, wear=("#55565c", .25), wscale=30)
    head = M("coated", "#83827c", .55, grain=.2, gscale=7, bump=.35, bscale=700, wear=("#55524a", .4), wscale=9)
    front = M("bass_front", "#7d7c75", .52, grain=.22, gscale=5, wear=("#5c5950", .25), wscale=13, bump=.45, bscale=500)
    d = 4.42
    c = at(1082, 757, d)
    T = Matrix.Translation(c) @ Euler((math.pi / 2, 0, -.34)).to_matrix().to_4x4()
    drum(T, .305, .40, wrap, front, 10)
    for k in range(10):                                            # claw hooks over the hoop
        R = T @ Matrix.Rotation(2 * math.pi * (k + .5) / 10, 4, "Z")
        box(R, (.322, 0, .206), (.02, .028, .02), CHROME, .005)
    for k in range(24):
        a, r_ = rnd(0, 6.283), rnd(.02, .25) ** 1
        q_ = T @ Vector((r_ * math.cos(a), r_ * math.sin(a), .2048))
        tube([q_, q_ + T.to_3x3() @ Vector((rnd(-.02, .02), rnd(-.02, .02), 0))], rnd(.0003, .0009), M("scuff", "#46443e", .8), 0, 1)
    for u, v in ((915, 945), (1240, 900)):
        a = at(u + (60 if u < 1000 else -40), v - 130, d - .1); b = at(u, v, d - .3)
        b.z = .014
        tube([a, b], .0095, CHROME, 0); lathe(Matrix.Translation(b), [(.012, -.012), (.016, .008), (.008, .022)], RUBBER, 12)
    # rack tom
    c = at(1172, 510, 4.42)
    T = Matrix.Translation(c) @ Euler((.34, -.27, 0)).to_matrix().to_4x4()
    drum(T, .185, .25, wrap, head, 6)
    post = at(1060, 640, 4.55)
    tube([post, at(1056, 530, 4.45), T @ Vector((-.205, 0, -.02))], .014, CHROME, 0)
    for p in (at(1058, 525, 4.45), at(1072, 518, 4.3)):
        cyl(Matrix(), p, .028, .055, CHROME, 20, axis="x"); knob(Matrix(), p + Vector((0, -.035, 0)), .012, .016, body=CHROME)
    # floor tom behind the guitar, snare to the right
    drum(Matrix.Translation(at(870, 600, 4.66)), .24, .34, wrap, head, 8)
    c = at(1338, 612, 4.45)
    drum(Matrix.Translation(c) @ Euler((.1, -.03, 0)).to_matrix().to_4x4(), .178, .15, M("snare_shell", "#9da2a8", .16, 1, grain=.3, wear=("#4a4a4a", .2)), head, 8)
    legs((c.x, c.y), c.z - .11, .21, .3)
    for k in range(3):
        a = k * 2.094 + 1.2
        tube([(c.x, c.y, c.z - .15), (c.x + .15 * math.cos(a), c.y + .15 * math.sin(a), c.z - .09), (c.x + .186 * math.cos(a), c.y + .186 * math.sin(a), c.z - .072)], .007, CHROME, 0)
    # second kit bag and shell behind the right-hand stands
    p = at(1545, 745, 4.8)
    cyl(frame((p.x, p.y, p.z), .3), (0, 0, 0), .2, .2, NYLON2, 64, .07, axis="y")
    # cymbals: dark, unpolished bronze
    cym = M("cym", "#4f442d", .27, 1, grain=.45, gscale=11, wear=("#30291b", .4), wscale=6)
    for (u, v, dd, r, rx, ry, sx, sv) in ((836, 347, 4.5, .276, .19, .13, 822, 445), (1323, 362, 4.45, .255, .14, -.2, 1322, 460)):
        p = at(u, v, dd)
        T = Matrix.Translation(p) @ Euler((rx, ry, 0)).to_matrix().to_4x4()
        prof = [(.0, .032), (r * .07, .031), (r * .16, .02), (r * .22, .012)]
        for i in range(70):
            f = .22 + .78 * i / 69
            prof.append((r * f, .012 * (1 - (f - .22) / .78) ** 1.3 + (.0004 if i % 2 else 0)))
        for off in (0, -.0018): lathe(T @ Matrix.Translation((0, 0, off)), prof, cym, 128, False)
        lathe(T, [(r, -.0018), (r, 0)], cym, 128, False)
        cyl(T, (0, 0, .036), .012, .012, BLACK); cyl(T, (0, 0, .05), .0042, .024, CHROME)
        box(T, (0, 0, .048), (.03, .009, .006), CHROME, .002)
        base = Vector((at(sx, sv, dd + .12).x, dd + .12, 0))
        legs((base.x, base.y), p.z - .2, .28, rnd(0, 2))
        j1, j2 = at(sx, sv, dd + .1), at(sx, sv - 50, dd + .1)
        tube([(base.x, base.y, p.z - .22), (j1.x, j1.y, j1.z), (j2.x, j2.y, j2.z), (p.x, p.y, p.z - .012)], .0085, CHROME, 0)
        for j in (j1, j2):
            cyl(Matrix(), j, .026, .032, CHROME, 24, .008, axis="y"); cyl(Matrix(), j, .017, .06, CHROME, 16, axis="x")
            knob(Matrix(), j + Vector((0, -.026, 0)), .009, .014, body=CHROME)
    p = at(1457, 463, 4.2)
    cymbal(p, .18, .035); cymbal(p + Vector((0, 0, -.03)), .18, math.pi, 0)
    legs((p.x, p.y), p.z - .07, .25, 1.0)
    cyl(Matrix(), (p.x, p.y, p.z + .11), .004, .3, CHROME, 10)
    cyl(Matrix(), (p.x, p.y, p.z + .05), .013, .025, CHROME, 16)
    q = at(1425, 870, 4.35)
    box(Matrix(), (q.x, 4.3, .1), (.075, .05, .14), ALU, .012)
    box(Matrix(), (q.x, 4.15, .025), (.085, .27, .014), ALU, .004)
    # shell hardware low down, left of the kick
    a, b = at(940, 800, 4.1), at(898, 945, 4.05)
    tube([a, b], .011, CHROME, 0); cyl(Matrix(), a, .02, .04, CHROME, 20)
    tube([at(906, 890, 4.07), at(945, 870, 4.2)], .006, CHROME, 0)

# ================================================================ microphone and boom
def mic2():
    D = 3.75
    head = at(1402, 159, D); tail = at(1564, 227, D + .1)
    d = (tail - head).normalized(); L = (tail - head).length
    T = Matrix.Translation(head) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    mesh = M("mic_mesh", "#80868c", .32, 1, bump=2.5, bscale=750)
    lathe(T, [(0, -.031), (.014, -.027), (.026, -.017), (.0315, 0), (.028, .016), (.022, .026)], mesh, 48, False)
    for a in range(16):                                            # the woven ball
        R = T @ Matrix.Rotation(a / 16 * 6.283, 4, "Z")
        tube([R @ Vector((.0318 * math.cos(t), 0, .0318 * math.sin(t))) for t in [-1.45 + i * .2 for i in range(12)]], .00045, STEEL, 0, 1)
    lathe(T, [(.029, -.008), (.0328, -.004), (.0328, .004), (.029, .008)], M("blue_band", "#27466e", .3, .7), 48, False)
    lathe(T, [(.025, .022), (.0262, .036), (.022, .042), (.0205, .075), (.0155, .19), (.0145, L - .005), (.01, L)], M("mic_body", "#232528", .34, .7, wear=("#77787a", .08), wscale=40), 36)
    lathe(T, [(.022, .098), (.0238, .104), (.0238, .148), (.0205, .156)], BLACK, 28)
    clip = T @ Vector((0, 0, .126))
    swivel = at(1472, 214, D + .05); pivot = at(1587, 452, D + .05); weight = at(1697, 543, D + .02)
    tube([clip, swivel], .011, BLACK, 0)
    tube([swivel, pivot], .0075, BLACK, 0)
    tube([pivot, weight], .0075, BLACK, 0)
    cyl(Matrix(), swivel, .018, .048, BLACK, 24, axis="y"); knob(Matrix(), swivel + Vector((0, -.028, 0)), .013, .018)
    w0 = at(1660, 514, D + .03)
    q = (weight - w0).to_track_quat("Z", "Y").to_matrix().to_4x4()
    lathe(Matrix.Translation(w0) @ q, [(.014, 0), (.022, .006), (.022, (weight - w0).length), (.012, (weight - w0).length + .008)], M("pink_tape", "#8d7078", .7, grain=.25, gscale=90, wear=("#1a181a", .3), wscale=50), 24)
    for p in (pivot, ):
        cyl(Matrix(), p, .03, .055, BLACK, 28, .008, axis="y"); knob(Matrix(), p + Vector((-.028, -.035, -.01)), .016, .022)
        cyl(Matrix(), p + Vector((-.01, 0, -.055)), .019, .06, BLACK, 24)
    base = at(1540, 1000, D + .08)
    bz = max(.075, base.z)
    low = Vector((base.x, base.y, bz))
    top = at(1578, 500, D + .06)
    tube([top, top.lerp(low, .42)], .0095, STEEL, 0)
    tube([top.lerp(low, .42), low], .0135, BLACK, 0)
    cyl(Matrix(), top.lerp(low, .42), .021, .045, CHROME)
    box(frame(top.lerp(low, .1), ry=-.05), (0, -.011, 0), (.034, .008, .11), M("pink_tape", "#8d7078", .7), .002)
    lathe(Matrix.Translation(low), [(.045, -.04), (.04, .0), (.022, .04), (.016, .065)], BLACK, 28)
    for u, v, dd in ((1345, 1105, 3.6), (1668, 1048, 3.75), (1590, 940, 4.25)):
        f_ = at(u, v, dd); f_.z = .016
        tube([low, f_], .0115, BLACK, 0)
        cyl(Matrix(), f_, .019, .024, RUBBER, 14)
    end = T @ Vector((0, 0, L))
    tube([end, end + d * .035, at(1588, 262, D), at(1601, 330, D - .02), at(1600, 470, D - .06), at(1586, 600, D - .05), at(1592, 720, D - .06),
          at(1622, 850, D - .05), at(1668, 950, D - .02), at(1700, 1015, D - .05), at(1720, 1075, 3.6), at(1690, 1140, 3.5), at(1600, 1190, 3.4)], .0044, RUBBER, 12)
    tube([at(1575, 640, D + .02), at(1562, 800, D), at(1590, 960, D + .02), at(1500, 1030, 3.8), at(1420, 1080, 3.7), at(1300, 1100, 3.65)], .0038, RUBBER, 12)

# ================================================================ pedals: switch away from you, knobs toward the camera
def pedal2(u, v, w_px, h_px, body, kind, rz):
    d = 3.62
    c = at(u, v, d)
    w, dp = w_px * px(d), h_px * px(d) * 1.45
    T = frame((c.x, d + .04, .016), rz, .2)
    th = .052
    box(T, (0, 0, th / 2 + .006), (w, dp, th), body, .009)
    z = th + .0065
    for sx in (-1, 1):
        for sy in (-1, 1): cyl(T, (sx * (w / 2 - .012), sy * (dp / 2 - .012), z), .0045, .002, CHROME, 12)
    ink = M("ink", "#0d0c0c", .45)
    xs = (-.34, 0, .34) if kind == "muff" else (-.3, .02, .3)
    for k, fx in enumerate(xs):
        small = kind != "muff" and k == 1
        knob(T, (fx * w, -dp * (.24 if not small else .12), z), .0175 if kind == "muff" else (.009 if small else .0135), .025 if kind == "muff" else .02, axis="z",
             cap=None if kind != "ds" else CHROME)
    footswitch(T, .0, dp * .34, z)
    if kind == "muff":
        box(T, (0, dp * .04, z), (w * .82, dp * .2, .0012), M("muff_red", "#8c1410", .4), .0004)
        box(T, (0, dp * .04, z + .0008), (w * .78, dp * .165, .0012), M("muff_cream", "#b5ae9c", .4, wear=("#7a7466", .2), wscale=60), .0004)
        text(T, (0, dp * .04, z + .0022), "BIG MUFF", w * .25, M("muff_red", "#8c1410", .4), stand=False, offset=.0007)
        text(T, (0, dp * .18, z), "electro-harmonix", w * .085, ink, stand=False)
    else:
        white = M("pedal_white", "#cfcfc4", .4, emit=.008)
        box(T, (0, dp * .06, z), (w * .9, dp * .19, .0008), ink if kind == "ds" else M("ts_band", "#1b5c3e", .3), .0003)
        text(T, (0, dp * .06, z + .0012), "DISTORTION" if kind == "ds" else "TUBE SCREAMER", w * (.19 if kind == "ds" else .14), white, stand=False, offset=.0003)
        text(T, (0, dp * .2, z), "DS-1  BOSS" if kind == "ds" else "TS9  Ibanez", w * .11, ink, stand=False, offset=.0002)
    cyl(T, (w * .28, dp * .3, z + .002), .0038, .004, RED_LED if kind == "muff" else M("led_dim", "#601008", .3), 10)
    return pedal_jacks(T, w, dp * .08, .036)

def pedals2():
    m = pedal2(1019, 1078, 122, 112, M("muff_steel", "#8d8b83", .34, .85, grain=.18, wear=("#474136", .28), wscale=30, bump=.2), "muff", -.04)
    t = pedal2(1166, 1076, 94, 104, M("ts_green", "#2d7c62", .36, .55, grain=.15, wear=("#8e9490", .22), wscale=45), "ts", .03)
    o = pedal2(1299, 1070, 88, 104, M("ds_orange", "#b9781e", .38, .3, grain=.15, wear=("#8b8b86", .2), wscale=46), "ds", .1)
    for a, b, sag in ((m[1], t[0], -.1), (t[1], o[0], .11)):
        mid = a.lerp(b, .5) + Vector((0, sag, -a.z * .75))
        tube([a, a + Vector((.03, sag * .35, -.01)), mid, b + Vector((-.03, sag * .35, -.01)), b], .0042, RUBBER, 10)
    tube([m[0], m[0] + Vector((-.05, -.01, -.02)), at(905, 1062, 3.7), at(868, 1100, 3.6), at(880, 1145, 3.45), at(960, 1175, 3.35)], .0048, RUBBER, 12)
    tube([o[1], o[1] + Vector((.06, .03, -.02)), at(1400, 1010, 3.95), at(1330, 940, 4.2), at(1180, 915, 4.35), at(930, 900, 4.45), at(700, 930, 4.3)], .0048, RUBBER, 12)

# ================================================================ the floor: cables, tape, strip, cans, crate
def crate_and_cable():
    c = at(1940, 900, 4.3)
    T = frame((c.x + .02, c.y, 0), -.2)
    w, d, h = .42, .36, .50
    m = M("crate_dark", "#17191d", .42, wear=("#3a3b3c", .22), wscale=30, bump=.25)
    for z in (.012, .1, h - .13, h - .018):
        for s in (-1, 1):
            box(T, (0, s * d / 2, z), (w, .02, .034 if z > h - .05 else .022), m, .004)
            box(T, (s * w / 2, 0, z), (.02, d, .034 if z > h - .05 else .022), m, .004)
    for sx in (-1, 1):
        for sy in (-1, 1): box(T, (sx * w / 2, sy * d / 2, h / 2), (.028, .028, h), m, .005)
    for i in range(1, 7):
        x = -w / 2 + w * i / 7
        for s in (-1, 1): box(T, (x, s * d / 2, h - .072), (.012, .014, .11), m, .002)
        y = -d / 2 + d * i / 7
        for s in (-1, 1): box(T, (s * w / 2, y, h - .072), (.014, .012, .11), m, .002)
    zz0, zz1 = .11, h - .14
    for s in (-1, 1):                                              # the diamond lattice below the handholds
        for i in range(-6, 8):
            x = i * .06
            for dirn in (1, -1):
                pts = [(x + dirn * (z - zz0) * .72, z) for z in [zz0 + (zz1 - zz0) * k / 8 for k in range(9)]]
                pts = [p for p in pts if abs(p[0]) < w / 2]
                if len(pts) > 1:
                    beam(T @ Vector((pts[0][0], s * d / 2, pts[0][1])), T @ Vector((pts[-1][0], s * d / 2, pts[-1][1])), .01, .009, m, .002)
    orange = M("ext_orange", "#b4490d", .42, grain=.2, wear=("#4a2a14", .3), wscale=30)
    for k in range(26):
        cx, cy, z = rnd(-.05, .03), rnd(-.04, .04), .24 + k * .0095
        rr = rnd(.07, .15)
        tube([T @ Vector((cx + rr * math.cos(a) * rnd(.85, 1.1), cy + rr * .8 * math.sin(a) * rnd(.85, 1.1), z + rnd(-.02, .025))) for a in [i * .7 + k * 1.7 for i in range(11)]], .0062, orange, 6, 3)
    tube([T @ Vector(p) for p in [(-.1, -.08, .46), (-.02, -.12, .57), (.05, -.08, .54), (.06, -.02, .47)]], .004, M("cord_grey", "#55575a", .5), 10)
    tube([T @ Vector(p) for p in [(-.12, -.1, .4), (-.17, -.2, .48), (-.23, -.19, .3), (-.2, -.24, .02), (-.4, -.35, .009)]], .0062, orange)

def strip_and_tape():
    d = 3.66
    a, b = at(1690, 1041, d + .12), at(1915, 1098, d - .12)
    a.z = b.z = .024
    ang = math.atan2(b.y - a.y, b.x - a.x); L = (b - a).length
    T = frame(((a.x + b.x) / 2, (a.y + b.y) / 2, 0), ang)
    off = M("strip", "#8b887e", .42, wear=("#4a463c", .28), wscale=55, grain=.12)
    box(T, (0, 0, .025), (L, .066, .046), off, .01)
    sock = M("socket", "#1c1c1c", .5)
    for i in range(6):
        x = -L / 2 + .055 + i * (L - .14) / 5
        box(T, (x, 0, .0485), (.036, .044, .0016), M("strip_in", "#77746a", .5), .001)
        for dx in (-.007, .007): box(T, (x + dx, .006, .0498), (.0028, .013, .001), sock, 0)
        cyl(T, (x, -.011, .0495), .0034, .001, sock, 10)
    cyl(T, (L / 2 - .03, 0, .05), .014, .006, BLACK, 24)
    box(T, (L / 2 - .03, 0, .054), (.019, .012, .006), RED_LED, .002)
    for i, x in enumerate((-L / 2 + .06, -L / 2 + .06 + (L - .14) * .4, -L / 2 + .06 + (L - .14) * .6)):
        box(T, (x, 0, .068), (.042, .038, .038), PLASTIC_K, .009)
        tube([T @ Vector(p) for p in [(x, 0, .086), (x + .012, .012, .14), (x + .05, .035, .155), (x + .08, .06, .1), (x + .07 + i * .02, .12, .012), (x - .05, .28 + i * .05, .009)]], .0052, RUBBER, 10)
    tube([T @ Vector((L / 2, 0, .024)), T @ Vector((L / 2 + .06, -.004, .02)), at(2010, 1125, 3.45), at(2080, 1160, 3.3)], .0085, M("cord_grey", "#55575a", .5))
    tape = M("duct", "#8b9094", .3, .5, bump=1.6, bscale=260, grain=.2)
    for (u0, v0_, d0, u1, v1_, d1) in ((1392, 1062, 3.8, 1502, 1108, 3.7), (1412, 1128, 3.6, 1470, 1150, 3.5), (1432, 1078, 3.75, 1530, 1062, 3.85), (1648, 1018, 3.9, 1688, 1035, 3.85), (1630, 1062, 3.7, 1702, 1070, 3.7)):
        p, q = at(u0, v0_, d0), at(u1, v1_, d1)
        p.z = q.z = .021
        beam(p, q, .052, .0018, tape, .0006)

def crushed_can(T):
    r, h = .0331, .122
    prof = [(.02, .004), (.031, .002), (r, .014), (r, .036), (.024, .05), (.031, .058), (.022, .068), (r * .98, .084), (r, h - .016), (.027, h), (.022, h - .004)]
    o = lathe(T, prof, M("can_alu", "#b9bcc0", .24, 1), 14)
    for v in o.data.vertices:
        v.co += Vector((mnoise.noise(v.co * 90), mnoise.noise(v.co * 90 + Vector((3, 1, 2))), mnoise.noise(v.co * 70))) * .0045
    o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    lathe(T, [(r + .0006, .02), (r + .0006, .034)], M("hl_red", "#8e1220", .4), 14, False)

def empties():
    p = at(1920, 985, 3.95)
    crushed_can(frame((p.x, p.y, .034), -.25, 0, math.pi / 2))
    p = at(1383, 890, 4.3)
    crushed_can(frame((p.x, p.y, .034), .55, 0, math.pi / 2))

def cable_nest():
    """the tangle on the floor: every run starts somewhere and ends somewhere, mostly"""
    runs = [
        [(900, 960), (1010, 935), (1150, 955), (1300, 990), (1450, 975), (1530, 930), (1640, 905)],
        [(860, 1010), (940, 975), (1060, 1000), (1120, 970), (1240, 990), (1360, 1040), (1420, 1140)],
        [(690, 1100), (820, 1080), (890, 1030), (960, 965), (880, 935), (840, 990)],
        [(1460, 900), (1500, 945), (1600, 975), (1700, 990), (1790, 965), (1850, 990)],
        [(1330, 920), (1270, 950), (1350, 985), (1410, 955), (1370, 930)],
        [(1540, 1010), (1480, 1090), (1380, 1120), (1250, 1150), (1100, 1175)],
        [(905, 930), (875, 975), (910, 1010), (960, 995), (940, 950), (900, 955)],
        [(1600, 1045), (1700, 1010), (1790, 1022), (1860, 1055), (2000, 1045), (2090, 1070)],
        [(1100, 920), (1230, 905), (1310, 870), (1420, 850), (1520, 870)],
    ]
    for k, run in enumerate(runs):
        pts = []
        for u, v in run:
            d = F * H / (v - V0)
            p = at(u + rnd(-10, 10), v + rnd(-6, 6), d); p.z = .022 + rnd(0, .012)
            pts.append(p)
        tube(pts, .0036 + (k % 3) * .0009, RUBBER, 14, 3)

def rug2():
    """a threadbare Persian runner-up: small dense figures, faded to plum, slate and bone"""
    W_, D_ = 2048, 1536
    u, v = np.meshgrid(np.linspace(0, 1, W_), np.linspace(0, 1, D_))
    col = np.zeros((D_, W_, 3), np.float32)
    def paint(mask, hx): col[mask] = [int(hx[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    paint(u >= 0, "#3b2e31")
    e = np.minimum(np.minimum(u, 1 - u) * 4 / 3, np.minimum(v, 1 - v))
    def cell(k, ox=0.0): return ((u * 4 / 3 * k + ox) % 1 - .5), ((v * k + ox) % 1 - .5)
    field = e > .17
    for k, ox, shapes in ((15, 0, ((.46, "#282b36"), (.33, "#6a5f55"), (.24, "#3b2e31"), (.13, "#564044"))), (15, .5, ((.3, "#6a5f55"), (.21, "#282b36"), (.08, "#8a7d6a")))):
        a, b = cell(k, ox)
        ang = np.arctan2(b, a); r = np.hypot(a, b)
        for rad, hx in shapes: paint(field & (r < rad * (1 + .28 * np.cos(ang * 8))), hx)
    a, b = cell(46)
    paint(field & (np.abs(a) + np.abs(b) < .2), "#77695a")
    for lo, hi, hx in ((0, .018, "#5a5046"), (.018, .045, "#282b36"), (.045, .12, "#43282a"), (.12, .14, "#6a5f55"), (.14, .17, "#282b36")):
        paint((e >= lo) & (e < hi), hx)
    a, b = cell(26)
    paint((e > .05) & (e < .115) & (np.hypot(a, b) < .36 * (1 + .3 * np.cos(np.arctan2(b, a) * 6))), "#77695a")
    paint((e > .05) & (e < .115) & (np.hypot(a, b) < .17), "#282b36")
    rs = np.random.default_rng(3)
    def cloud(k):
        g = rs.random((k + 1, k + 1))
        xi, yi = u * k, v * k; x0, y0 = np.minimum(xi.astype(int), k - 1), np.minimum(yi.astype(int), k - 1); fx, fy = xi - x0, yi - y0
        return (g[y0, x0] * (1 - fx) + g[y0, x0 + 1] * fx) * (1 - fy) + (g[y0 + 1, x0] * (1 - fx) + g[y0 + 1, x0 + 1] * fx) * fy
    worn = np.clip((cloud(6) * .6 + cloud(29) * .4 - .47) * 3, 0, .7)[..., None]
    col = col * (1 - worn) + np.array((.34, .31, .28), np.float32) * worn
    col *= 1.45 * (.7 + .6 * rs.random((D_, W_)))[..., None] * (.72 + .56 * cloud(5))[..., None]
    col = col * .78 + col.mean((0, 1)) * .22
    img = bpy.data.images.new("rug2", W_, D_, alpha=True)
    img.pixels.foreach_set(np.concatenate([np.clip(col, 0, 1), np.ones((D_, W_, 1))], 2).astype(np.float32).ravel())
    img.pack()
    m = bpy.data.materials.new("rug2"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = .92; b.inputs["Specular IOR Level"].default_value = .2
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = img
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 230; nt.links.new(geo.outputs["Position"], n.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 1; bp.inputs["Distance"].default_value = .007
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    w, d, nx, ny = 2.75, 2.1, 150, 120
    T = frame((-.02, 3.62, 0), .04)
    vs, fs, uvs = [], [], []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = (i / nx - .5) * w, (j / ny - .5) * d
            z = .006 + .009 * max(0, mnoise.noise(Vector((x * 2.6, y * 3.4, 1.7))))
            vs.append(T @ Vector((x, y, z))); uvs.append((i / nx, j / ny))
    for j in range(ny):
        for i in range(nx):
            a_ = j * (nx + 1) + i; fs.append((a_, a_ + 1, a_ + nx + 2, a_ + nx + 1))
    me = bpy.data.meshes.new("rug2"); me.from_pydata([tuple(p) for p in vs], [], fs); me.materials.append(m)
    lay = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices: lay.data[li].uv = uvs[me.loops[li].vertex_index]
    finish(link(bpy.data.objects.new("rug2", me)), 70)
    fr = M("fringe", "#665c4a", .9)
    for i in range(260):
        y = (i / 259 - .5) * d
        for s in (-1, 1):
            tube([T @ Vector((s * w / 2, y, .006)), T @ Vector((s * (w / 2 + rnd(.02, .05)), y + rnd(-.014, .014), .003))], .0012, fr, 0, 1)

def walls_and_junk2():
    crack = M("crack", "#15140f", 1)
    for u, v, n in ((905, 262, 9), (1490, 560, 7)):
        p = at(u, v, BACK - .02); pts = [p]
        for i in range(n):
            p = p + Vector((rnd(-.03, .04), 0, rnd(-.06, -.01))); pts.append(p)
        tube(pts, .0008, crack, 0, 1)
    grit = (M("flake", "#939a98", .9), M("pit", "#6d7270", 1))
    for _ in range(260):                                           # pits, flakes and lumps in the old limewash
        x, z = rnd(LEFT, RIGHT), rnd(0, 1.85) ** 1
        if -.95 < x < -.35 and z > 1.48: continue
        lathe(Matrix.Translation((x, BACK - .012, z)) @ Matrix.Rotation(math.pi / 2, 4, "X"), [(rnd(.001, .0055), 0), (0, rnd(.0008, .002))], random.choice(grit), 7, False)
    for _ in range(150):
        y, z = rnd(2.8, 4.98), rnd(0, 1.85)
        lathe(Matrix.Translation((LEFT + .012, y, z)) @ Matrix.Rotation(math.pi / 2, 4, "Y"), [(rnd(.001, .005), 0), (0, rnd(.0008, .002))], random.choice(grit), 7, False)
    for _ in range(420):                                           # dirt, caps and picks on the floor
        x, y = rnd(-1.6, 2.2), rnd(3.0, 4.95)
        lathe(Matrix.Translation((x, y, .012)) @ Matrix.Rotation(rnd(-.3, .3), 4, "X"), [(rnd(.002, .008), 0), (0, rnd(.001, .003))], random.choice((STEEL, PAPER_T, BLACK, BRONZE, BLACK)), 6, False)

def gig_trim():
    piping = M("piping", "#1d1e22", .6, bump=1, bscale=600)
    def run(pts, d, r=.0038): tube([at(u, v, d) for u, v in pts], r, piping, 10, 3)
    d = 4.08
    run([(1704, 692), (1690, 780), (1662, 876)], d - .045, .004)
    run([(1735, 545), (1708, 640), (1722, 668), (1750, 640), (1745, 590)], d - .05, .007)
    c = at(1737, 590, d - .08)
    box(Matrix.Translation(c), (0, 0, 0), (.026, .012, .048), STEEL, .004)
    box(Matrix.Translation(c), (0, -.008, -.012), (.014, .006, .018), BLACK, .002)

# ================================================================ weathering, applied to every surface
def weather():
    chipped = {"tolex": .7, "black_paint": .6, "laminate": 1.0, "case_alu": .5, "crate_dark": .7, "crate_18100e": .5, "pa_plastic": .5, "muff_steel": .5, "ts_green": .7,
               "ds_orange": .7, "strip": .4, "jbox": .6, "panel_black": .4, "mic_body": .3}
    for m in list(bpy.data.materials):
        if not m.use_nodes or m.name in ("pane", "night", "far_lamp", "hole") or m.name.startswith(("glass", "refl", "bulb", "jewel", "led", "rug", "thread")):
            continue
        nt = m.node_tree; L = nt.links.new
        b = nt.nodes.get("Principled BSDF")
        if not b: continue
        sock = b.inputs["Base Color"]
        if sock.links: col = sock.links[0].from_socket
        else:
            rgb = nt.nodes.new("ShaderNodeRGB"); rgb.outputs[0].default_value = sock.default_value[:]; col = rgb.outputs[0]
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        def noise_(scale, detail=8):
            n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = detail
            L(geo.outputs["Position"], n.inputs["Vector"]); return n.outputs["Fac"]
        def map_(src_, a, c, d_, e_):
            r = nt.nodes.new("ShaderNodeMapRange"); L(src_, r.inputs[0])
            for i, val in zip((1, 2, 3, 4), (a, c, d_, e_)): r.inputs[i].default_value = val
            return r.outputs[0]
        def math_(op, x, y):
            n = nt.nodes.new("ShaderNodeMath"); n.operation = op
            for i, val in enumerate((x, y)):
                if isinstance(val, (int, float)): n.inputs[i].default_value = val
                else: L(val, n.inputs[i])
            return n.outputs[0]
        def mix_(fac, a, c, blend="MIX"):
            x = nt.nodes.new("ShaderNodeMix"); x.data_type, x.blend_type = "RGBA", blend
            if isinstance(fac, float): x.inputs[0].default_value = fac
            else: L(fac, x.inputs[0])
            L(a, x.inputs[6])
            if isinstance(c, tuple): x.inputs[7].default_value = (*c, 1)
            else: L(c, x.inputs[7])
            return x.outputs[2]
        ao = nt.nodes.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = .06; ao.samples = 4
        shade = map_(ao.outputs["AO"], .25, 1, .42, 1)
        grey = nt.nodes.new("ShaderNodeCombineColor")
        for i in range(3): L(shade, grey.inputs[i])
        col = mix_(1.0, col, grey.outputs[0], "MULTIPLY")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(geo.outputs["True Normal"], sep.inputs[0])
        dust = math_("MULTIPLY", map_(sep.outputs["Z"], .55, .95, 0, 1), map_(noise_(26), .42, .68, 0, .3))
        col = mix_(math_("MULTIPLY", dust, .12 if m.name in ("laminate", "panel_black", "tolex") else 1.0), col, lin("#6e6d68"))
        if m.name in chipped:
            bev = nt.nodes.new("ShaderNodeBevel"); bev.inputs["Radius"].default_value = .011; bev.samples = 6
            dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
            L(bev.outputs["Normal"], dot.inputs[0]); L(geo.outputs["True Normal"], dot.inputs[1])
            edge = map_(dot.outputs["Value"], .995, .9, 0, 1)
            chips = math_("MULTIPLY", edge, map_(noise_(55, 10), .46, .6, 0, chipped[m.name]))
            col = mix_(chips, col, lin("#928d80"))
        L(col, sock)


# ================================================================ scanned surfaces and kit (Poly Haven, CC0)
import numpy as np
ASSETS = ROOT + "assets/"
def scanned(name, asset, scale, color, rough, bump, var=1.0):
    """a scan's weave, pits and sheen, recoloured to the colour we want"""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; L = nt.links.new; b = nt.nodes["Principled BSDF"]
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3; L(geo.outputs["Position"], mp.inputs["Vector"])
    def tex(kind, data):
        t_ = nt.nodes.new("ShaderNodeTexImage"); im = bpy.data.images.load(ASSETS + asset + "/" + kind + ".jpg", check_existing=True)
        if data: im.colorspace_settings.name = "Non-Color"
        t_.image, t_.projection, t_.projection_blend = im, "BOX", .25
        L(mp.outputs["Vector"], t_.inputs["Vector"]); return t_
    def mean(t_, srgb):
        a = np.empty(len(t_.image.pixels), np.float32); t_.image.pixels.foreach_get(a)
        a = a.reshape(-1, 4)[::37, :3]
        if srgb: a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
        return max(.02, float((a @ np.array([.2126, .7152, .0722], np.float32)).mean()))
    def math_(op, x, y):
        n = nt.nodes.new("ShaderNodeMath"); n.operation = op
        for i, v in enumerate((x, y)):
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L(v, n.inputs[i])
        return n.outputs[0]
    d = tex("Diffuse", False)
    bw = nt.nodes.new("ShaderNodeRGBToBW"); L(d.outputs["Color"], bw.inputs[0])
    k = math_("ADD", 1 - var, math_("MULTIPLY", bw.outputs[0], var / mean(d, True)))
    sc_ = nt.nodes.new("ShaderNodeVectorMath"); sc_.operation = "SCALE"; sc_.inputs[0].default_value = lin(color); L(k, sc_.inputs["Scale"])
    L(sc_.outputs[0], b.inputs["Base Color"])
    r = tex("Rough", True)
    L(math_("MULTIPLY", r.outputs["Color"], rough / mean(r, False)), b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = bump
    L(tex("nor_gl", True).outputs["Color"], nm.inputs["Color"]); L(nm.outputs["Normal"], b.inputs["Normal"])
    MATS[name] = m
    return m

WALL = scanned("wall", "worn_plaster_wall", .5, "#88959a", .85, 1.8, .34)
TOLEX = scanned("tolex", "fabric_leather_01", 2.6, "#1b1b1f", .52, 1.0, .7)
NYLON = scanned("nylon", "denim_fabric_04", 2.8, "#17181d", .72, 1.3, 1.0)
NYLON2 = scanned("nylon_grey", "denim_fabric_04", 3.3, "#282c31", .66, 1.2, 1.0)
scanned("laminate", "fabric_leather_01", 3.4, "#11161f", .38, .7, .8)

def creased(o, voxel=.007, deep=.016, size=.12, seed=0):
    """wrinkle a smooth form the way slack fabric wrinkles"""
    r = o.modifiers.new("remesh", "REMESH"); r.mode, r.voxel_size = "VOXEL", voxel
    for i, (sz, st, basis) in enumerate(((size, deep, "BLENDER_ORIGINAL"), (size * .4, deep * .3, "ORIGINAL_PERLIN"))):
        tx = bpy.data.textures.new("cr%d_%d" % (seed, i), "CLOUDS"); tx.noise_scale, tx.noise_depth, tx.noise_basis = sz, 2, basis
        if i == 0: tx.noise_type = "HARD_NOISE"
        dm = o.modifiers.new("d%d" % i, "DISPLACE"); dm.texture, dm.strength, dm.mid_level, dm.texture_coords = tx, st, .5, "GLOBAL"
    for f in o.data.polygons: f.use_smooth = True
    return o

KIT = {}
def kit(name):
    if not KIT:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=ASSETS + "modular_electric_cables/modular_electric_cables.gltf")
        for o in [o for o in bpy.data.objects if o not in before]:
            if o.type == "MESH": KIT[o.name] = o.data
            bpy.data.objects.remove(o)
    return KIT[name]

def part(name, loc, rz=0.0, s=(1, 1, 1)):
    o = link(bpy.data.objects.new(name, kit(name))); o.location, o.rotation_euler, o.scale = loc, (0, 0, rz), s
    return o

def wiring():
    """the breaker side of the left corner: real conduit and boxes"""
    a = at(205, 408, 4.93)
    part("cable_box_4way", a, math.pi / 2)
    for u, v in ((190, 250), (222, 215)):
        part("cable_straight_long", at(u, v, 4.95), math.pi / 2, (1, 1, 1.25))
    part("cable_box_double", at(1590, 470, 4.97), math.pi / 2)
    part("cable_straight_long", at(1590, 250, 4.98), math.pi / 2, (1, 1, 1.6))

# ================================================================ build
room(); rug2(); overhead(); corner(); lights2()
deluxe2(); case2(); rucksack(); pa2(); drum_kit2(); mic2(); pedals2(); guitar()
bass_rig((at(1868, 500, 4.6).x, 4.6, .05), .12)
n0 = set(sc.collection.objects)
gig_bag()
for i, o in enumerate([o for o in sc.collection.objects if o not in n0 and o.name.startswith("slab")]): creased(o, .006, .02 if i == 0 else .014, .14, 5 + i)
gig_trim(); wiring(); crate_and_cable(); strip_and_tape(); empties(); cable_nest(); walls_and_junk2()
weather()

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)

def area(loc, aim, energy, color, size):
    if GROUP is not None: return
    L = bpy.data.lights.new("a", "AREA"); L.energy, L.color, L.size = energy, color, size
    o = link(bpy.data.objects.new("a", L)); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = o.visible_transmission = False

# little coloured catches on the chrome, from strings behind the photographer
for p_, col_ in (((-1.5, 3.4, 1.82), (1.0, .05, .08)), ((.6, 2.9, 1.82), (.03, .8, .7)), ((1.7, 3.3, 1.75), (1.0, .1, .5)), ((-.2, 3.4, 1.8), (.1, .3, 1.0))):
    if GROUP is None:
        L_ = bpy.data.lights.new("g", "POINT"); L_.energy, L_.color, L_.shadow_soft_size = 1.6, col_, .02
        o_ = link(bpy.data.objects.new("g", L_)); o_.location = p_; o_.visible_camera = False
# soft and low, like a photo taken by what spills down the stairs
area((-.5, .9, 1.75), (.0, 4.4, .55), 22, (.82, .90, 1.0), 1.7)
area((1.9, 2.7, 1.8), (.7, 4.5, .4), 4, (1.0, .86, .7), .7)
area((.1, 3.5, 1.78), (.1, 4.6, .2), 3, (.84, .9, 1.0), .9)

cam = bpy.data.cameras.new("c"); cam.lens, cam.sensor_width = 40, 36
cam.shift_y = (V0 - 576) / 2048
cam.dof.use_dof, cam.dof.focus_distance, cam.dof.aperture_fstop = True, 3.9, 1.7
co = link(bpy.data.objects.new("c", cam)); co.location = (0, 0, H); co.rotation_euler = (math.pi / 2, 0, 0); sc.camera = co

sc.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "METAL"; prefs.get_devices()
for dv in prefs.devices: dv.use = True
cy = sc.cycles
cy.device, cy.samples, cy.use_denoising, cy.use_adaptive_sampling = "GPU", SAMPLES, True, True
cy.sample_clamp_indirect, cy.use_light_tree, cy.max_bounces = 4.0, True, 6
cy.adaptive_threshold = .008
sc.render.resolution_x, sc.render.resolution_y = WIDTH, WIDTH * 9 // 16
sc.view_settings.view_transform = "AgX"
sc.view_settings.exposure = .25
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = OUT
if GROUP is None:
    import json
    json.dump(SEEN, open(ROOT + "shots/bulbs.json", "w"))
bpy.ops.render.render(write_still=True)
print("DONE", OUT, "bulbs", bulb_count[0], "objects", len(sc.collection.objects))
