"""Coffee mug on its coaster, the notebook with an elastic band, a fountain pen."""
MUG = speckled("mug", "#e0d2b4", "#3a2414", 1.0, 230)
mc = V((xx(705, 4.14), 4.14, TOP))
r = px(28.5, 4.14); hh = zz(579, 4.14) - TOP - .014
lathe(Matrix.Translation(mc), [(r * 1.16, 0), (r * 1.2, .004), (r * 1.2, .01), (r * 1.15, .013), (0, .013)], timber("coaster", "#7a421a", .3, "x", 3.0), 56)
lathe(Matrix.Translation(mc + V((0, 0, .013))),
      [(r * .8, 0), (r * .93, .001), (r * .99, .006), (r, .014), (r * .995, hh - .006), (r * 1.01, hh - .002), (r * .985, hh + .0015), (r * .94, hh + .0015), (r * .91, hh - .002), (r * .9, .016), (r * .8, .01), (0, .01)], MUG, 72, False)
cyl(Matrix(), mc + V((0, 0, .013 + hh - .012)), r * .9, .002, M("coffee", "#2a1206", .04, coat=1.0), 56)
lathe(Matrix.Translation(mc + V((0, 0, .013 + hh - .0112))), [(r * .9, 0), (r * .84, .0004)], M("crema", "#8a5a2c", .3, grain=.5, gscale=300), 56, False)
hz = lambda f: V((0, 0, .013 + hh * f))
hpts = [mc + hz(.8) + V((r * .93, 0, 0)), mc + hz(.84) + V((r * 1.28, 0, 0)), mc + hz(.7) + V((r * 1.56, 0, 0)), mc + hz(.46) + V((r * 1.56, 0, 0)), mc + hz(.26) + V((r * 1.3, 0, 0)), mc + hz(.2) + V((r * .93, 0, 0))]
tube(hpts, .0072, MUG, 10, 6)

# notebook: two boards with rounded corners round a block of pages, spine on the left, elastic near the fore edge
LEATHER = M("leather", "#1d1a17", .46, bump=.7, bscale=650, grain=.08)
PAGES = Nodes("pages")
PAGES.set("Base Color", PAGES.mix(PAGES.ramp(PAGES.noise(1, 2, (20, 20, 1400)), .42, .58), lin("#b8a582"), lin("#e6d8b8"))); PAGES.set("Roughness", .8)
T = frame((xx(602, 4.05), 4.07, TOP), rz=-.2)
nw, nd = .262, .178
slab(T, nw, nd, .0065, .01, LEATHER, .002)
slab(T @ Matrix.Translation((.001, 0, .0065)), nw - .012, nd - .012, .021, .005, PAGES.m, .001)
slab(T @ Matrix.Translation((0, 0, .0275)), nw, nd, .0065, .01, LEATHER, .002)
slab(T @ Matrix.Translation((-nw / 2 + .006, 0, 0)), .016, nd - .002, .034, .007, LEATHER, .006)
for z, t_ in ((.034, .0016), (0, .0016)):
    box(T, (nw / 2 - .036, 0, z), (.009, nd + .003, t_), MATTE, .0006)
box(T, (nw / 2 - .036, -nd / 2 - .001, .017), (.009, .002, .034), MATTE, .0006)
tube([T @ V((-.02, -nd / 2 + .004, .03)), T @ V((-.015, -nd / 2 - .006, .012)), T @ V((-.012, -nd / 2 - .012, .002))], .0016, M("ribbon", "#6a2418", .7), 6)
# pen lying across the cover
P = T @ Matrix.Translation((.01, .012, .0405)) @ Matrix.Rotation(.42, 4, "Z") @ Matrix.Rotation(math.pi / 2, 4, "Y")
LAC = M("lacquer", "#0b0b0d", .12, coat=1.0)
lathe(P, [(.0008, -.078), (.0036, -.068), (.0058, -.058), (.0062, -.008), (.0062, .004)], LAC, 28)
lathe(P, [(.0068, .002), (.0068, .007)], BRASS, 28)
lathe(P, [(.0067, .007), (.0067, .06), (.0058, .068), (.001, .072)], LAC, 28)
lathe(P, [(.0062, -.06), (.0062, -.056)], BRASS, 28)
lathe(P, [(.0068, .056), (.0068, .06)], BRASS, 28)
tube([P @ V((-.0066, 0, .058)), P @ V((-.0095, 0, .05)), P @ V((-.0082, 0, .014))], .0013, BRASS, 6)
