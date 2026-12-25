"""The walnut record cabinet: sliding door, a bay of LPs, splayed legs, a sleeve leaning on it."""
cd = 4.45
CW = timber("cab_walnut", "#522610", .24, "x", 1.2)
CWV = timber("cab_walnut_v", "#47200d", .26, "z", 1.0)
top_z, bot_z = zz(636, cd), zz(875, cd)
x0, x1 = xx(1390, cd), xx(1968, cd)
depth = D - .05 - cd
def shelf(z, t, inset=0.0, m=CW): box(Matrix(), ((x0 + x1) / 2, cd + depth / 2, z - t / 2), (x1 - x0 - inset, depth - inset, t), m, .004)
shelf(top_z, .03); shelf(bot_z + .028, .028)
for u0, u1 in ((1390, 1404), (1624, 1638), (1952, 1968)):
    box(Matrix(), ((xx(u0, cd) + xx(u1, cd)) / 2, cd + depth / 2, (top_z + bot_z) / 2 - .01), (xx(u1, cd) - xx(u0, cd), depth, top_z - bot_z - .03), CWV, .003)
box(Matrix(), ((x0 + x1) / 2, cd + depth, (top_z + bot_z) / 2), (x1 - x0, .012, top_z - bot_z - .02), M("cab_back", "#120804", .7), 0)
pbox(1404, 1624, 652, 850, cd + .018, .016, CWV, .002)
pbox(1592, 1602, 722, 776, cd + .002, .016, BRASS, .0028)
for u, du in ((1442, -12), (1900, 12)):
    for d_, k in ((cd + .05, 1.0), (cd + depth - .05, .85)):
        a_ = V((xx(u, d_), d_, bot_z)); b_ = V((xx(u + du, cd), d_ + (-.02 if d_ < cd + .1 else .02), .006))
        ax = a_ - b_
        lathe(Matrix.Translation(b_) @ ax.to_track_quat("Z", "Y").to_matrix().to_4x4(), [(.011, 0), (.013, .006), (.024 * k, ax.length)], CWV, 24)
# records, spine out: each a slightly different card, worn
SPINES = ["#cdbd98", "#d8cbaa", "#1c1a18", "#8a3424", "#2c4658", "#b59a6c", "#41362c", "#e0d6bc", "#6a2c20", "#27231f"]
def sleeve_mat(i): return M("sleeve%d" % i, SPINES[i], .65, grain=.22, gscale=130, wear=("#8a7a62", .45), wscale=55)
x = xx(1641, cd)
while x < xx(1930, cd):
    w = rnd(.0036, .0075); h = rnd(.31, .318)
    lean = rnd(-.012, .03) if x > xx(1890, cd) else rnd(-.01, .01)
    T = Matrix.Translation((x, cd + .03, bot_z + .028)) @ Matrix.Rotation(lean, 4, "Y")
    box(T, (w / 2, .155 + rnd(-.008, .008), h / 2), (w - .0006, .31, h), sleeve_mat(random.randrange(len(SPINES))), .0007)
    x += w
# the sleeve propped on the floor against the cabinet
def card_tex():
    h, w = 512, 512
    img = np.zeros((h, w, 3), np.float32) + rgbf("#8e7658")
    img *= (1 + (vnoise(h, w, 90, 1) - .5) * .18 + (vnoise(h, w, 4, 2) - .5) * .1)[..., None]
    y, x_ = np.mgrid[0:h, 0:w]
    ring = np.abs(np.hypot(x_ - 256, y - 256) - 236)
    img = mixc(img, rgbf("#d8c8a6"), np.clip(1 - ring / 14, 0, 1) * vnoise(h, w, 30, 3) * .8)          # ring wear
    edge = np.minimum(np.minimum(x_, w - x_), np.minimum(y, h - y)).astype(np.float32)
    img = mixc(img, rgbf("#d8c8a6"), np.clip(1 - edge / 10, 0, 1) * (vnoise(h, w, 14, 4) > .4))
    return np.clip(img, 0, 1)
sq = .315
T = Matrix.Translation((xx(1945, 4.36), 4.33, .003)) @ Matrix.Rotation(math.radians(5), 4, "Y") @ Matrix.Rotation(math.radians(-13), 4, "X")
box(T, (0, .006, sq / 2), (sq, .006, sq), sleeve_mat(5), .001)
quad([T @ V((-sq / 2 + .002, .002, .002)), T @ V((sq / 2 - .002, .002, .002)), T @ V((sq / 2 - .002, .002, sq - .002)), T @ V((-sq / 2 + .002, .002, sq - .002))], image_mat("propped", card_tex(), .7), "propped")
