# Lay every door and window out on one grid, in the flattened facade. plate_win.png -> plate_grid.png + grid.json
# Run: blender -b --disable-autoexec -P grid.py
import json, numpy as np
D = "/Users/zak/src/site-redesign/street/"
exec(open(D + "rect.py").read())
VU, S0, T0, K = 4200.0, to_flat(0, 0, 4200.0)[0], -1100.0, 1.2317
img = load(D + "plate_win.png")
s, t = np.meshgrid(np.arange(S0, S0 + 3173), np.arange(T0, 1250))
src = sample(img, *to_img(s, t, VU)); flat = src.copy(); mask = np.zeros(flat.shape[:2], np.float32)
X = lambda x: int(round(x * K))
YU = lambda y: int(round(1000 + y * K))      # upper-floor measurements
YG = lambda y: int(round(1450 + y * K))      # ground-floor measurements

def resize(a, w, h):
    u, v = np.meshgrid((np.arange(w) + .5) * a.shape[1] / w - .5, (np.arange(h) + .5) * a.shape[0] / h - .5)
    return sample(a, u, v)
def put(patch, x0, y0, feather=1.5):
    h, w = patch.shape[:2]
    cx0, cy0 = max(x0, 0), max(y0, 0); cx1, cy1 = min(x0 + w, flat.shape[1]), min(y0 + h, flat.shape[0])
    if cx1 <= cx0 or cy1 <= cy0: return
    ry = np.minimum(np.arange(h) + 1, h - np.arange(h))[:, None]; rx = np.minimum(np.arange(w) + 1, w - np.arange(w))[None, :]
    a = np.clip(np.minimum(rx, ry) / feather, 0, 1).astype(np.float32)[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
    p = patch[cy0 - y0:cy1 - y0, cx0 - x0:cx1 - x0]
    flat[cy0:cy1, cx0:cx1] = flat[cy0:cy1, cx0:cx1] * (1 - a[..., None]) + p * a[..., None]
    mask[cy0:cy1, cx0:cx1] = np.maximum(mask[cy0:cy1, cx0:cx1], a)

def brick(x0, x1, y0, y1, strip):           # same rows, so the courses stay true; strip is mirrored sideways
    a, b = strip; x0, x1 = max(x0, 0), min(x1, flat.shape[1])
    n = b - a; i = np.arange(x1 - x0) % (2 * n); i = np.where(i < n, i, 2 * n - 1 - i) + a
    put(src[y0:y1, i], x0, y0, 5)
def cut(x0, x1, y0, y1): return src[y0:y1, max(x0, 0):x1].copy()

# ---- what is there now: (x0, x1, y0, y1) frames, in measuring units
UP = {"A0": (-6, 32, 366, 532), "A1": (76, 131, 355, 530), "B0": (219, 284, 334, 524), "B1": (375, 441, 322, 522),
      "C0": (552, 641, 285, 455), "C1": (714, 816, 272, 445), "D0": (974, 1046, 280, 462), "D1": (1151, 1221, 272, 462),
      "E0": (1378, 1446, 268, 465), "E1": (1555, 1620, 265, 458), "F0": (1740, 1800, 258, 462), "F1": (1873, 1930, 262, 460),
      "G0": (2082, 2130, 275, 468), "G1": (2209, 2256, 280, 468), "H0": (2347, 2392, 285, 470), "H1": (2440, 2482, 285, 468)}
DOOR = {"A": (72, 134, 285, 525), "B": (214, 287, 252, 532), "C": (553, 642, 218, 528), "D": (976, 1050, 228, 518),
        "E": (1361, 1438, 238, 532), "F": (1714, 1778, 230, 516), "G": (2250, 2310, 245, 520), "H": (2338, 2402, 240, 518)}
WIN = {"A": (-10, 28, 285, 480), "B": (370, 437, 262, 470), "C": (707, 828, 195, 425), "D": (1118, 1262, 228, 432),
       "E": (1569, 1646, 228, 423), "F": (1842, 1950, 235, 440), "G0": (2063, 2112, 238, 455), "G1": (2176, 2222, 238, 455),
       "H": (2447, 2492, 245, 440)}
UPSTRIP = {"A": (50, 62), "B": (300, 360), "C": (660, 698), "D": (1062, 1135), "E": (1462, 1540), "F": (1812, 1858), "G": (2150, 2192), "H": (2406, 2428)}
GSTRIP = {"A": (48, 60), "B": (176, 196), "C": (852, 890), "D": (1280, 1318), "E": (1452, 1540), "F": (1794, 1828), "G": (2124, 2160), "H": (2310, 2334)}

# ---- 1. brick over every old opening, lintel to sill
DROP = {"A": 56, "B": 40}                       # these two houses sit lower, as their cornices do
for k, (x0, x1, y0, y1) in UP.items():
    a, b = UPSTRIP[k[0]]; brick(X(x0 - 30), X(x1 + 30), YU(y0 - 46), YU(y1 + 32), (X(a), X(b)))
for k, (x0, x1, y0, y1) in WIN.items():
    a, b = GSTRIP[k[0]]; left = 14 if k == "C" else 30                              # C: keep clear of the lantern
    brick(X(x0 - left), X(x1 + 30), YG(y0 - 48), YG(y1 + (50 if k in ("B", "D", "G1") else 14 if k == "F" else 30)), (X(a), X(b)))
for k, (x0, x1, y0, y1) in DOOR.items():
    a, b = GSTRIP[k[0]]
    brick(X(x0 - 24), X(x1 + 24), YG(y0 - 46), YG(440), (X(a), X(b)))
    brick(X(x0 - 7), X(x1 + 7), YG(440), YG(y1 - 2), (X(a), X(b)))

# ---- 2. the grid
narrow = {"G": .8, "H": .76}
lin = cut(X(550), X(644), YU(255), YU(279))            # one stone lintel and one sill, reused everywhere
sill = cut(X(545), X(652), YU(458), YU(474))
def stone(tex, cx, y0, w, h, like):
    ref = src[like[1]:like[1] + 8, max(like[0] - 20, 0):like[0] + 20, :3].mean((0, 1))
    p = resize(tex, w, h); g = np.clip(ref / tex[..., :3].mean((0, 1)), .55, 1.25)
    p[..., :3] = np.clip(p[..., :3] * g.mean(), 0, 1); put(p, cx - w // 2, y0)

opening = {}
def window(key, house, cx, top, bottom, width, source, like):
    w = X(width * narrow.get(house, 1)); c = X(cx); h = bottom - top
    put(resize(source, w, h), c - w // 2, top)
    stone(lin, c, top - 32, w + X(24), X(24), like); stone(sill, c, bottom, w + X(26), X(15), like)
    opening[key] = (c - w // 2, c + w // 2, top, bottom)
def upcut(k): x0, x1, y0, y1 = UP[k]; return cut(X(x0), X(x1), YU(y0), YU(y1))
def like_up(k): x0, x1, y0, y1 = UP[k]; return (X((x0 + x1) / 2), YU(y0 - 24))

UC = {"A0": 8, "A1": 103, "B0": 250, "B1": 408, "C0": 597, "C1": 767, "D0": 1012, "D1": 1188, "E0": 1400, "E1": 1590,
      "F0": 1748, "F1": 1898, "G0": 2096, "G1": 2202, "H0": 2370, "H1": 2468}
UPSRC = {"B0": "E0", "B1": "E1", "D1": "D0"}          # these had air conditioners painted in; reuse the neighbour
for k, cx in UC.items():
    d = DROP.get(k[0], 0); window(k, k[0], cx, YU(290 + d), YU(474 + d), 74, upcut(UPSRC.get(k, k)), like_up(k))

def gcut(x0, x1, y0, y1): return cut(X(x0), X(x1), YG(y0), YG(y1))
single_e, single_g = gcut(*WIN["E"]), gcut(*WIN["G0"])
for house, cx, source in (("A", 8, single_e), ("B", 408, upcut("E0")), ("C", 767, gcut(*WIN["C"])),
                          ("D", 1188, single_e), ("E", 1590, single_e), ("F", 1898, single_e),
                          ("G0", 2096, single_g), ("G1", 2202, single_g), ("H", 2468, gcut(*WIN["H"]))):
    window("g" + house, house[0], cx, YG(244), YG(430), 96 if house[0] in "ABCDEF" else 70, source,
           (X(cx), YG(WIN[house][2] - 24)))
for house, cx in (("A", 103), ("B", 250), ("C", 597), ("D", 1012), ("E", 1400), ("F", 1748), ("G", 2282), ("H", 2370)):
    x0, x1, y0, y1 = DOOR[house]; w = X(82 * narrow.get(house, 1)); c = X(cx); top, bottom = YG(244), YG(527)
    put(resize(gcut(x0, x1, y0, y1), w, bottom - top), c - w // 2, top)
    stone(lin, c, top - 32, w + X(24), X(24), (X((x0 + x1) / 2), YG(y0 - 24)))
    stone(sill, c, bottom - 2, w + X(12), X(10), (X((x0 + x1) / 2), YG(y0 - 24)))
    opening["d" + house] = (c - w // 2, c + w // 2, top, bottom)

# ---- 3. back into perspective, touching only what changed
u, v = np.meshgrid(np.arange(img.shape[1], dtype=float), np.arange(img.shape[0], dtype=float))
fs, ft = to_flat(u, v, VU); x, y = fs - S0, ft - T0
inside = (x >= 0) & (x < flat.shape[1] - 1) & (y >= 0) & (y < flat.shape[0] - 1)
m = sample(mask[..., None], x, y)[..., 0] * inside
out = img * (1 - m[..., None]) + sample(flat, x, y) * m[..., None]; out[..., 3] = 1
p0, p1 = np.array((338., 381.)), np.array((858., -6.))          # the overhead wire the brickwork covered
d = p1 - p0; q = np.clip(((u - p0[0]) * d[0] + (v - p0[1]) * d[1]) / (d @ d), 0, 1)
dist = np.hypot(u - p0[0] - q * d[0], v - p0[1] - q * d[1]); a = (np.clip(1.9 - dist, 0, 1) * .85)[..., None]
out[..., :3] = out[..., :3] * (1 - a) + np.array((.035, .032, .035)) * a
save(out, D + "plate_grid.png")

def quad(key):
    x0, x1, y0, y1 = opening[key]
    pts = [to_img(x + S0, y + T0, VU) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    return [(round(float(a)), round(float(b))) for a, b in pts]
json.dump({k: quad(k) for k in opening}, open(D + "grid.json", "w"))
for k in ("C1", "gC", "dC"): print("Q", k, quad(k))
