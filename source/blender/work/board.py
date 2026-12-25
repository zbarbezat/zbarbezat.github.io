"""The cork board: granulated cork, mitred walnut frame, ruled cards, torn scraps, brass pins."""
cd = D - .016
def cork_tex():
    h, w = 626, 902
    img = np.zeros((h, w, 3), np.float32) + rgbf("#80532f")
    for cell, amt, seed in ((2.2, .42, 1), (4, .3, 2), (9, .2, 3), (60, .16, 4)):
        img *= (1 + (vnoise(h, w, cell, seed) - .5) * amt)[..., None]
    img = mixc(img, rgbf("#ae8356"), (vnoise(h, w, 3.4, 7) - .72) * 4)
    img = mixc(img, rgbf("#3c2210"), (vnoise(h, w, 2.6, 8) - .7) * 5)
    return np.clip(img, 0, 1)
a, b = at(1484, 410, cd), at(1931, 100, cd)
sheet("cork", [at(1484, 100, cd), at(1931, 100, cd), at(1931, 410, cd), at(1484, 410, cd)], cork_tex(), .92)
def mitre(o, i, m):
    ring = lambda pts, d: [at(u, v, d) for u, v in pts]
    rings = [ring([o[k], o[(k + 1) % 4], i[(k + 1) % 4], i[k]], 0) for k in range(4)]
out = [(1481, 97), (1934, 97), (1934, 413), (1481, 413)]
inn = [(1497, 112), (1918, 112), (1918, 398), (1497, 398)]
for k in range(4):
    quad_ = [out[k], out[(k + 1) % 4], inn[(k + 1) % 4], inn[k]]
    mat = WALNUT if k in (0, 2) else WALNUT_V
    front_, back_ = [at(u, v, cd - .026) for u, v in quad_], [at(u, v, D) for u, v in quad_]
    loft([back_, front_], mat, smooth=30).modifiers.new("b", "BEVEL").width = .004

def card_tex(w, h, kind, seed):
    W_, H_ = int(w * 4), int(h * 4)
    img = np.zeros((H_, W_, 3), np.float32) + rgbf({"ruled": "#ded2b8", "grid": "#d9d0bb", "kraft": "#c2a67a", "torn": "#cdbd9c", "tag": "#6a665e"}[kind])
    img *= (1 + (vnoise(H_, W_, 3, seed) - .5) * .07 + (vnoise(H_, W_, 40, seed + 1) - .5) * .1)[..., None]
    y, x = np.mgrid[0:H_, 0:W_]
    ink = rgbf("#6d7a8c")
    if kind == "ruled":
        img = mixc(img, ink, (((y % 25) < 2) & (y > H_ * .2)) * .6)
        img = mixc(img, rgbf("#a85a4c"), ((y > H_ * .19) & (y < H_ * .2 + 2)) * .7)
        rng = np.random.default_rng(seed)
        cx = W_ - 44
        for k in range(rng.integers(5, 9)):                     # a scribbled date in the corner
            x0_ = cx + k * 4
            img = mixc(img, rgbf("#2c2a30"), ((x >= x0_) & (x < x0_ + 3) & (y > 12 + rng.integers(0, 4)) & (y < 22)) * .7)
    if kind == "grid":
        img = mixc(img, ink, (((y % 21) < 2) | ((x % 21) < 2)) * .5)
    if kind in ("torn", "kraft"):
        img = mixc(img, rgbf("#4a3e34"), (np.abs(vnoise(H_, W_, (9, 16), seed + 2) - .5) < .025) & (vnoise(H_, W_, 50, seed + 3) > .55))
    return np.clip(img, 0, 1)

def pin(u, v):
    p = at(u, v, cd - .02)
    ellip(p, .0085, .007, .0085, M("pin_brass", "#d8ac58", .32, .65), 20)
    cyl(Matrix(), p + V((0, .007, 0)), .0045, .008, BRASS, 16, .001, "y")

def card(u0, v0, u1, v1, kind, seed, ang=0.0, curl=.006, ragged=0.0):
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    def corner(u, v):
        du, dv = u - um, v - vm
        return (um + du * math.cos(ang) - dv * math.sin(ang), vm + du * math.sin(ang) + dv * math.cos(ang))
    pts = [at(*corner(u, v), cd - .006) for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))]
    jit = [(rnd(-1, 1), rnd(-1, 1)) for _ in range(400)]
    def lift(s, t):
        off = V((0, -curl * t ** 2 - curl * .5 * abs(s - .5) * t, 0))
        if ragged and (s in (0, 1) or t in (0, 1)):
            j = jit[int(s * 17 + t * 19 * 18) % 400]
            off += V((px(j[0] * ragged, cd), 0, px(j[1] * ragged, cd)))
        return off
    sheet("card%d" % seed, pts + [lift], card_tex(u1 - u0, v1 - v0, kind, seed), .85, 16, 16)
    pin(um, v0 + 6)

for r_, v0 in enumerate((137, 214)):
    for k, u0 in enumerate((1531, 1627, 1723)):
        card(u0, v0 + rnd(-1, 1), u0 + 84, v0 + 59, "ruled", 40 + r_ * 3 + k, rnd(-.014, .014))
card(1862, 143, 1909, 237, "kraft", 51, -.16, .008, 1.6)
card(1521, 299, 1590, 383, "torn", 52, -.07, .009, 2.2)
card(1606, 312, 1638, 359, "tag", 53, .02, .003)
card(1818, 290, 1874, 355, "grid", 54, .025, .006)
