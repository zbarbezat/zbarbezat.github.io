"""Across the back alley at dusk: a painted rowhouse (flat, far, lit windows) behind a bare tree."""
U0, V0_, U1, V1_ = 420, -80, 1320, 640                        # photo-px rectangle the backdrop covers
K = 2                                                         # texels per photo px
W_, H_ = (U1 - U0) * K, (V1_ - V0_) * K
yy, xx_ = np.mgrid[0:H_, 0:W_].astype(np.float32)
U, Vv = xx_ / K + U0, yy / K + V0_

def rect(u0, v0, u1, v1, soft=.7):
    return np.clip(np.minimum(np.minimum(U - u0, u1 - U), np.minimum(Vv - v0, v1 - Vv)) / soft + .5, 0, 1)
def put(img, m, color): return mixc(img, rgbf(color) if isinstance(color, str) else color, m)

# sky: deep blue, paler just over the roofs, with thin cloud
t = np.clip((Vv + 20) / 260, 0, 1)[..., None]
sky = rgbf("#223a69") * (1 - t) + rgbf("#3b5688") * t
sky = sky * (1 + (vnoise(H_, W_, (70, 260), 3) - .5)[..., None] * .16)
img = sky.astype(np.float32)
# far roofline and its bare trees, hazy blue
far = np.clip((Vv - (228 + 26 * vnoise(H_, W_, (999, 90), 5) - 13)) / 2, 0, 1)
img = put(img, far * .8, "#1d2a48")
fuzz = np.clip(1 - np.hypot((U - 1085) / 75, (Vv - 200) / 45), 0, 1) * (vnoise(H_, W_, 5, 9) > .45)
img = put(img, fuzz * 1.2, "#1a2440")

def brickwork(u0, v0, u1, v1, base, seed):
    m = rect(u0, v0, u1, v1)
    bh, bw = 6.2, 17.0
    row = np.floor(Vv / bh); off = (row % 2) * bw / 2
    col_ = np.floor((U + off) / bw)
    tone = np.random.default_rng(seed).random(4096).astype(np.float32)[((row * 71 + col_ * 13) % 4096).astype(int)]
    c = rgbf(base) * (.72 + .55 * tone)[..., None] * (.85 + .3 * vnoise(H_, W_, 30, seed))[..., None]
    mortar = np.maximum((Vv % bh) < 1.0, ((U + off) % bw) < 1.0)
    c = np.where(mortar[..., None], c * .72 + rgbf("#3a3540") * .28, c)
    return mixc(img, c.astype(np.float32), m)

img = brickwork(420, 243, 760, 640, "#3a2024", 1)            # the house on the left
img = brickwork(760, 232, 995, 640, "#361e24", 2)            # the middle one
img = brickwork(995, 250, 1320, 640, "#40222a", 3)           # the taller one on the right
# chimneys
for u0, v0, u1, v1, s in ((656, 196, 688, 246, 11), (996, 118, 1049, 252, 12)):
    img = brickwork(u0, v0, u1, v1, "#3c2128", s)
    img = put(img, rect(u0 - 3, v0 - 5, u1 + 3, v0 + 3), "#2a2028")
for u in (660, 674, 1000, 1027):
    w, h, v = (10, 15, 180) if u < 700 else (17, 28, 90)
    img = put(img, rect(u, v + 4, u + w, v + h), "#45232a"); img = put(img, rect(u - 2, v, u + w + 2, v + 5), "#2c1c24")
    img = put(img, rect(u + 2, v + 4, u + 5, v + h), "#5a3440")
# cornices and copings, catching the last of the sky
for u0, u1, v in ((420, 760, 238), (760, 995, 226), (995, 1320, 244)):
    img = put(img, rect(u0, v - 4, u1, v + 2), "#56648a")
    img = put(img, rect(u0, v + 2, u1, v + 12), "#232338")
    img = put(img, rect(u0, v + 12, u1, v + 15), "#3a3850")
    dent = rect(u0, v + 15, u1, v + 22) * (((U % 14) < 7).astype(np.float32))
    img = put(img, dent, "#282336")
for u in (757, 992):                                          # downpipes
    img = put(img, rect(u, 245, u + 5, 640), "#171420")

def window(u0, v0, u1, v1, lit, seed):
    global img
    img = put(img, rect(u0 - 8, v0 - 12, u1 + 8, v0 - 1), "#6a7092" if not lit else "#726a78")        # stone lintel
    img = put(img, rect(u0 - 6, v1 + 1, u1 + 6, v1 + 8), "#5c5f80")                                   # sill
    img = put(img, rect(u0 - 9, v1 + 8, u1 + 9, v1 + 11), "#1a1420")
    img = put(img, rect(u0, v0, u1, v1), "#7a7c9a" if not lit else "#8a7464")                          # frame
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    for a, b in ((v0 + 4, vm - 2), (vm + 2, v1 - 4)):
        g = rect(u0 + 4, a, u1 - 4, b)
        if lit:
            d_ = np.hypot((U - um + 4) / (u1 - u0), (Vv - vm - 12) / (v1 - v0))
            warm = rgbf("#e6a44e") * (1 - np.clip(d_ * 1.1, 0, 1))[..., None] + rgbf("#8a5a2c") * np.clip(d_ * 1.1, 0, 1)[..., None]
            warm = warm * (.82 + .36 * vnoise(H_, W_, 9, seed))[..., None]
            img = mixc(img, warm.astype(np.float32), g)
            img = put(img, g * rect(u0 + 4, a, u0 + 14, b, 5) * .75, "#5a3418")                        # curtain
            img = put(img, g * rect(um + 6, v1 - 30, um + 17, v1 - 4, 2) * .7, "#4a2a18")              # something on the sill
            img = put(img, g * np.clip(1 - np.hypot(U - um - 9, Vv - vm - 24) / 8, 0, 1) * 1.5, "#ffe2a4")
        else:
            img = put(img, g, "#1c2038")
            img = put(img, g * rect(u0 + 4, a, um - 3, b, 6) * .55, "#5b5f7e")                          # a pale blind
            img = put(img, g * np.clip(1 - (Vv - a) / 26, 0, 1) * .5, "#4a5a86")                        # sky in the glass
        for x in (um - 1, um + 1):
            img = put(img, rect(x - 1, a, x + 1, b), "#6c6882" if not lit else "#6a4a34")
        img = put(img, rect(u0 + 4, (a + b) / 2 - 1, u1 - 4, (a + b) / 2 + 1), "#6c6882" if not lit else "#6a4a34")
    img = put(img, rect(u0, vm - 3, u1, vm + 3), "#66688a" if not lit else "#70503c")

window(694, 302, 740, 392, True, 21)
window(800, 306, 857, 418, False, 22)
window(922, 305, 974, 414, True, 23)
window(624, 318, 662, 398, False, 24)
window(1062, 306, 1112, 414, False, 25)
window(800, 470, 857, 560, False, 26)
# a porch light down in the yard, and fences
img = put(img, rect(420, 505, 1320, 640) * .72, "#0c0b14")
for u in range(424, 1320, 13):
    img = put(img, rect(u, 500 + (u % 39) * .2, u + 9, 640) * .6, "#14111c")
glow = np.exp(-((U - 764) ** 2 + (Vv - 482) ** 2) / 90)
img = put(img, glow, "#ffcf86"); img = put(img, np.exp(-((U - 764) ** 2 + (Vv - 488) ** 2) / 900) * .35, "#a8682c")
# night settles the masonry down; only the windows stay bright. Then a little distance haze and softness
keep_ = np.maximum.reduce([rect(694, 302, 740, 392, 4), rect(922, 305, 974, 414, 4), glow])
shade = np.clip((Vv - 222) / 14, 0, 1) * (1 - keep_)
img = img * (1 - .42 * shade)[..., None] + rgbf("#1a2038") * (.12 * shade)[..., None]
for _ in range(3):
    img = (img + np.roll(img, 2, 0) + np.roll(img, -2, 0) + np.roll(img, 2, 1) + np.roll(img, -2, 1)) / 5
img = img * (1 + (vnoise(H_, W_, 2, 31) - .5)[..., None] * .1)

B = D + 2.2
mat = image_mat("alley", np.clip(img, 0, 1), 1.0)
nt = mat.node_tree; bs = nt.nodes["Principled BSDF"]; tx = next(n_ for n_ in nt.nodes if n_.type == "TEX_IMAGE")
nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = .85
nt.links.remove(bs.inputs["Base Color"].links[0]); bs.inputs["Base Color"].default_value = (0, 0, 0, 1); bs.inputs["Specular IOR Level"].default_value = 0
quad([at(U0, V1_, B), at(U1, V1_, B), at(U1, V0_, B), at(U0, V0_, B)], mat, "outside")

# the bare tree: limbs that fork and fork again, finer each time
TWIG = M("twig", "#000000", 1.0, spec=0)
tw = TWIG.node_tree.nodes["Principled BSDF"]; tw.inputs["Emission Color"].default_value = (*lin("#0f0f1c"), 1); tw.inputs["Emission Strength"].default_value = 1
TD = D + 1.3
def grow(u, v, ang, length, width, depth):
    """in photo px; angle 0 is to the right, negative climbs"""
    pts = [at(u, v, TD)]
    a = ang
    for k in range(3):
        a += rnd(-.28, .28)
        u += math.cos(a) * length / 3; v += math.sin(a) * length / 3
        pts.append(at(u, v, TD + rnd(-.02, .02)))
        if depth and k < 2:
            side = random.choice((-1, 1))
            grow(u, v, a + side * rnd(.45, 1.1), length * rnd(.45, .7), width * .5, depth - 1)
    tube(pts, px(width, TD) / 2, TWIG, 2, 1)
    if depth:
        for s in (-1, 1): grow(u, v, a + s * rnd(.2, .65), length * rnd(.55, .75), width * .62, depth - 1)
grow(520, 330, -.75, 210, 13, 3)
grow(540, 190, -.25, 190, 8, 3)
grow(560, 60, .15, 170, 6, 3)
grow(575, 420, -1.15, 170, 6, 2)
grow(660, -30, .75, 140, 6, 2)
