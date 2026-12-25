"""The street at night, painted: the rowhouse across the way, its stoop and porch light, the sodium lamp, a tree."""
U0, V0_, U1, V1_ = 860, -90, 1390, 660
K = 3
W_, H_ = (U1 - U0) * K, (V1_ - V0_) * K
yy, xx_ = np.mgrid[0:H_, 0:W_].astype(np.float32)
U, Vv = xx_ / K + U0, yy / K + V0_
def rect(u0, v0, u1, v1, soft=.6):
    return np.clip(np.minimum(np.minimum(U - u0, u1 - U), np.minimum(Vv - v0, v1 - Vv)) / soft + .5, 0, 1)
def put(img, m, color): return mixc(img, rgbf(color) if isinstance(color, str) else color, m)
def halo(u, v, r): return np.exp(-((U - u) ** 2 + (Vv - v) ** 2) / r ** 2)
t = np.clip(Vv / 230, 0, 1)[..., None]
img = (rgbf("#0b0b10") * (1 - t) + rgbf("#2a1c14") * t).astype(np.float32)
# the house across the street, lit from below by the street lamp
bh, bw = 4.4, 12.0
row = np.floor(Vv / bh); off = (row % 2) * bw / 2; col_ = np.floor((U + off) / bw)
tone = np.random.default_rng(4).random(4096).astype(np.float32)[((row * 71 + col_ * 13) % 4096).astype(int)]
brick = rgbf("#4a2414") * (.75 + .5 * tone)[..., None]
brick = np.where((((Vv % bh) < .8) | (((U + off) % bw) < .8))[..., None], brick * .7 + rgbf("#3a2c22") * .3, brick)
light_ = (.55 + .75 * halo(1210, 250, 220))[..., None]
img = mixc(img, (brick * light_).astype(np.float32), rect(860, 224, 1390, 660))
img = put(img, rect(860, 214, 1390, 226), "#3c2c22"); img = put(img, rect(860, 226, 1390, 232), "#140c08")
def window(u0, v0, u1, v1, glass, lintel=True):
    global img
    um, vm = (u0 + u1) / 2, (v0 + v1) / 2
    if lintel:
        img = put(img, rect(u0 - 6, v0 - 13, u1 + 6, v0 - 3), "#7a6248"); img = put(img, rect(um - 5, v0 - 17, um + 5, v0 - 3), "#8a7052")
    img = put(img, rect(u0 - 5, v1 + 1, u1 + 5, v1 + 7), "#6a543e")
    img = put(img, rect(u0, v0, u1, v1), "#8a765c")
    g = rect(u0 + 3, v0 + 3, u1 - 3, v1 - 3)
    if glass:
        warm = rgbf(glass)[None, None] * (.78 + .34 * vnoise(H_, W_, 14, int(u0)) + .25 * halo(um + 4, vm - 8, 16))[..., None]
        img = mixc(img, np.clip(warm, 0, 1).astype(np.float32), g)
        img = put(img, g * rect(u0 + 3, v0, u0 + 11, v1, 4) * .5, "#6a4024")
    else:
        img = put(img, g, "#17100e"); img = put(img, g * halo(u0 + 8, v0 + 12, 22) * .35, "#5a4636")
    for x in (um,): img = put(img, rect(x - 1, v0, x + 1, v1), "#6a5844" if glass else "#4a3c30")
    for k in (1, 2, 3):
        y = v0 + (v1 - v0) * k / 4
        img = put(img, rect(u0 + 2, y - (1.6 if k == 2 else .7), u1 - 2, y + (1.6 if k == 2 else .7)), "#70604a" if glass else "#4a3c30")
window(978, 232, 1022, 322, "#8a7a68", False); window(1090, 230, 1128, 318, "#b09a7a", False)
window(1172, 236, 1208, 316, None, False); window(1262, 244, 1300, 314, None, False)
window(981, 384, 1020, 480, "#d8a878"); window(1078, 380, 1115, 468, "#e4b478"); window(1268, 382, 1298, 468, None)
# the door: lit transom, surround, stoop, iron rails
img = put(img, rect(1160, 372, 1228, 385), "#8a6c4a"); img = put(img, rect(1186, 366, 1202, 385), "#9a7a52")
img = put(img, rect(1166, 385, 1222, 486), "#b08a58"); img = put(img, rect(1174, 388, 1214, 402), "#ffd08a")
img = put(img, rect(1176, 404, 1212, 486), "#140c0a")
for a_, b_ in ((410, 440), (448, 478)):
    for c_, d_ in ((1180, 1192), (1196, 1208)): img = put(img, rect(c_, a_, d_, b_) * .6, "#241610")
img = put(img, halo(1167, 396, 26) * .5, "#d89038"); img = put(img, halo(1167, 396, 3.5), "#ffe4b0")
for k in range(4): img = put(img, rect(1166 - k * 7, 486 + k * 11, 1224 + k * 7, 491 + k * 11), "#5a4634"); img = put(img, rect(1166 - k * 7, 491 + k * 11, 1224 + k * 7, 497 + k * 11), "#1c120c")
for u in list(range(1140, 1166, 8)) + list(range(1228, 1252, 8)): img = put(img, rect(u, 470, u + 2, 530), "#0c0807")
img = put(img, rect(1138, 466, 1168, 470), "#0c0807"); img = put(img, rect(1224, 466, 1254, 470), "#0c0807")
window(984, 520, 1040, 556, None); window(1085, 518, 1130, 556, None)
img = put(img, rect(860, 556, 1390, 660), "#100b09")
img = put(img, halo(1071, 470, 2.6) + halo(1071, 470, 12) * .35, "#ffd9a0")
img = put(img, rect(1070, 474, 1072.5, 560), "#0e0907")
# the street lamp
def stroke(img, pts, w, color):
    for (a_, b_), (c_, d_) in zip(pts, pts[1:]):
        dx, dy = c_ - a_, d_ - b_
        s = np.clip(((U - a_) * dx + (Vv - b_) * dy) / (dx * dx + dy * dy), 0, 1)
        img = put(img, np.clip(w / 2 + .5 - np.hypot(U - a_ - s * dx, Vv - b_ - s * dy), 0, 1), color)
    return img
img = stroke(img, [(1300, 660), (1300, 150), (1294, 130), (1278, 117), (1255, 113), (1240, 115)], 5, "#6a4a1c")
img = put(img, halo(1222, 118, 80) * .42, "#c86c10"); img = put(img, halo(1222, 118, 28) * .8, "#ffa424")
img = put(img, np.clip(1 - np.hypot((U - 1222) / 18, (Vv - 118) / 10), 0, 1) * 4, "#fff0c0")
# a tree: branches and the last dry leaves, rimmed with lamplight
rng = np.random.default_rng(9)
def limb(img, u, v, ang, ln, w, depth):
    pts = [(u, v)]
    for k in range(3):
        ang += rng.uniform(-.3, .3); u += math.cos(ang) * ln / 3; v += math.sin(ang) * ln / 3; pts.append((u, v))
        if depth and k < 2: img = limb(img, u, v, ang + rng.choice((-1, 1)) * rng.uniform(.5, 1.1), ln * rng.uniform(.45, .7), w * .55, depth - 1)
    col = "#4a2e18" if depth < 2 else "#30200f"
    img = stroke(img, pts, w, col)
    if depth == 0:
        for _ in range(5):
            lu, lv = u + rng.uniform(-14, 14), v + rng.uniform(-14, 14)
            img = put(img, np.clip(1.8 - np.hypot(U - lu, Vv - lv), 0, 1) * rng.uniform(.4, .9), "#8a4a14")
    return img
img = limb(img, 935, 215, -1.0, 140, 9, 2)
img = limb(img, 970, 160, -.35, 130, 5, 2)
img = limb(img, 930, 60, .2, 110, 4, 2)
img = put(img, rect(948, 240, 962, 660, 4) * .75, "#120c08")               # the trunk
for _ in range(2): img = (img + np.roll(img, 2, 0) + np.roll(img, -2, 0) + np.roll(img, 2, 1) + np.roll(img, -2, 1)) / 5
img = np.clip(img * (1 + (vnoise(H_, W_, 2, 31) - .5)[..., None] * .12), 0, 1)
keep_ = np.clip(halo(1222, 118, 40) + halo(1167, 396, 14) + rect(981, 384, 1020, 480, 3) * .7 + rect(1078, 380, 1115, 468, 3) * .7, 0, 1)
img = img * (1 - .55 * (1 - keep_) * np.clip((Vv - 200) / 30, 0, 1))[..., None]
for u_, v_, a_ in ((1290, 300, 2.6), (1310, 420, 3.4), (945, 280, -.6)):
    img = limb(img, u_, v_, a_, 90, 3, 2)                                   # twigs across the facade
for _ in range(3): img = (img + np.roll(img, 2, 0) + np.roll(img, -2, 0) + np.roll(img, 2, 1) + np.roll(img, -2, 1)) / 5
B = D + 2.4
mat = image_mat("front_street", img, 1.0)
nt = mat.node_tree; bs = nt.nodes["Principled BSDF"]; tx = next(n_ for n_ in nt.nodes if n_.type == "TEX_IMAGE")
nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 1.0
nt.links.remove(bs.inputs["Base Color"].links[0]); bs.inputs["Base Color"].default_value = (0, 0, 0, 1); bs.inputs["Specular IOR Level"].default_value = 0
quad([at(U0, V1_, B), at(U1, V1_, B), at(U1, V0_, B), at(U0, V0_, B)], mat, "outside")
