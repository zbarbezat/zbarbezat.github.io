"""A six-section cast iron column radiator under old cream paint, with its brass valve."""
rd = 4.43
IRON = old_paint("iron_paint", "#ad9770", "#2c1a0e", chips=.75, cracks=.3, rough=.36, flecks=.85)
DARK = M("iron_dark", "#3a2a1a", .45, .6, grain=.3, gscale=60)
centres = (80, 112, 144, 176, 208, 242)
def vx(u, v, d=rd): return at(u, v, d)
def column(u, d, w, t):
    """one upright: oval section with a raised bead down its face"""
    x = xx(u, rd)
    def ring(z, k):
        pts = []
        for i in range(28):
            a = 2 * math.pi * i / 28
            c, s = math.cos(a), math.sin(a)
            ridge = 1 + .09 * max(0, -s) ** 14
            pts.append(V((x + c * w / 2 * k, d + s * t / 2 * k * ridge, z)))
        return pts
    z0, z1 = zz(968, rd), zz(560, rd)
    loft([ring(z0 - .02, .7), ring(z0, 1.12), ring(z0 + .035, 1), ring(z1 - .035, 1), ring(z1, 1.12), ring(z1 + .02, .7)], IRON, smooth=60)
for k, u in enumerate(centres):
    w = px(21 if k < 5 else 26, rd)
    for d_ in (rd - .055, rd + .06):
        column(u, d_, w, .062)
    for v, up in ((551, 1), (976, -1)):                        # the bulbous ends that join the two columns
        c = V((xx(u, rd), rd, zz(v, rd)))
        ellip(c, px(17, rd), .092, px(24, rd), IRON, 28)
        ellip(c + V((0, -.078, up * px(9, rd))), px(9.5, rd), .024, px(12, rd), IRON, 20)
        ellip(c + V((0, -.055, -up * px(14, rd))), px(11, rd), .026, px(10, rd), IRON, 20)
for v in (556, 964):                                           # push nipples between sections
    cyl(Matrix(), ((xx(80, rd) + xx(242, rd)) / 2, rd, zz(v, rd)), .03, xx(242, rd) - xx(80, rd), IRON, 24, .002, "x")
for v, u in ((556, 262), (964, 262)):
    cyl(Matrix(), at(u, v, rd), .034, px(14, rd), IRON, 8, .004, "x")
    cyl(Matrix(), at(u + 10, v, rd), .016, px(8, rd), DARK, 16, .002, "x")
for u, d_ in ((82, rd - .06), (242, rd - .06), (90, rd + .06), (248, rd + .06)):   # feet
    top = V((xx(u, rd), d_, zz(990, rd))); foot = V((xx(u - 2 if u < 150 else u + 3, rd), d_ - .006, .006))
    ax = top - foot
    lathe(Matrix.Translation(foot) @ ax.to_track_quat("Z", "Y").to_matrix().to_4x4(), [(.022, 0), (.02, .008), (.012, .022), (.015, ax.length * .6), (.024, ax.length)], IRON, 20)
# valve: union nut, elbow body, riser into the floor, spindle and round wheel
OLD = M("old_brass", "#7a5a2c", .36, 1, grain=.3, gscale=50, wear=("#2e2010", .55), wscale=30)
vd = rd - .03
e = at(306, 969, vd)
tube([at(266, 966, vd), e], .016, OLD, 0)
cyl(Matrix(), at(276, 967, vd), .027, px(10, vd), OLD, 6, .003, "x")
cyl(Matrix(), at(290, 968, vd), .021, px(6, vd), OLD, 24, .002, "x")
ellip(e, .029, .029, .033, OLD)
tube([e, V((e.x, vd, 0))], .017, OLD, 0)
for v in (990, 1036): cyl(Matrix(), at(306, v, vd), .024, .014, OLD, 8, .003)
lathe(Matrix.Translation(e + V((0, 0, .02))), [(.022, 0), (.022, .016), (.014, .022), (.011, .05), (.017, .054), (.017, .062), (.006, .066), (.005, .09)], OLD, 24)
w = at(306, 907, vd)
lathe(Matrix.Translation(w), [(.0, -.008), (.036, -.007), (.04, 0), (.036, .007), (.012, .01), (0, .012)], OLD, 12, False)
