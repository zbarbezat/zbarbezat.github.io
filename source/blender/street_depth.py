"""shots/block_depth.png + the props and tree composited over the street -> street/depth.png
Run: DEPTH=1 blender -b --disable-autoexec -P blender/block.py -- $PWD/shots/block_depth.png 0.5 16
     blender -b --disable-autoexec -P blender/street_depth.py"""
import bpy, numpy as np, json
R = "/Users/zak/src/site-redesign/"
W, H = 1280, 720

def load(p, w=None, h=None):
    """rows top-down, raw values"""
    im = bpy.data.images.load(p); im.colorspace_settings.name = "Non-Color"
    if w: im.scale(w, h)
    a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a)
    return a.reshape(im.size[1], im.size[0], 4)[::-1].copy()

b = load(R + "shots/block_depth.png", W, H)
raw = b[..., 0] * (b[..., 3] > .5)
gx, gy = np.meshgrid(np.arange(W, dtype=float), np.arange(H, dtype=float))

def plane(mask):
    """nearness (1 / distance) of a flat surface is linear across the picture; fit it, ignoring what sticks out"""
    A = np.stack([np.ones(mask.sum()), gx[mask], gy[mask]], 1); v = raw[mask]; keep = np.ones(len(v), bool)
    for _ in range(4):
        c = np.linalg.lstsq(A[keep], v[keep], rcond=None)[0]
        err = np.abs(A @ c - v); keep = err < max(.004, np.percentile(err, 80))
    return c[0] + c[1] * gx + c[2] * gy

rows = gy
foot = np.array([np.nonzero(raw[:H - 12, x] > 0)[0].max(initial=0) for x in range(W)])[None, :]
wall = plane((raw > 0) & (rows > 260) & (rows < 480) & (gx < 1150))
walk = plane((raw > 0) & (rows > foot - 22) & (rows < foot - 3) & (gx < 1150))
# two planes and nothing else: no hard depth edges anywhere, so nothing can tear or bend. The sky rides with the wall.
d = np.maximum(wall, walk).astype(np.float32)

def shift(a, s, ax):
    n = a.shape[ax]
    return np.take(a, np.clip(np.arange(n) - s, 0, n - 1), axis=ax)

def blur(a, r):
    for _ in range(3):
        for ax in (0, 1):
            c = np.cumsum(np.concatenate([np.repeat(np.take(a, [0], ax), r + 1, ax), a, np.repeat(np.take(a, [-1], ax), r, ax)], ax), axis=ax, dtype=np.float64)
            n = a.shape[ax]
            a = ((np.take(c, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, range(n), ax)) / (2 * r + 1)).astype(np.float32)
    return a

# the pole and the ginkgo stand a touch proud of the wall behind them; wide soft halo so the shift is gradual
st = load(R + "street/statics3d.png", W, H)[..., 3] > .5
lift = np.zeros((H, W), np.float32)
lift[:int(436 * W / 960), int(795 * W / 960):int(900 * W / 960)] = st[:int(436 * W / 960), int(795 * W / 960):int(900 * W / 960)]
meta = json.load(open(R + "street/tree2f/meta.json"))
tree = load(R + "street/tree2f/f000.png")
tw, th = int(round(tree.shape[1] * W / meta["res"][0])), int(round(tree.shape[0] * W / meta["res"][0]))
tree = load(R + "street/tree2f/f000.png", tw, th)[..., 3] > .35
x0, y0 = int(meta["x"] * W), int(meta["y"] * H)
part = lift[y0:y0 + th, x0:x0 + tw]; part[tree[:part.shape[0], :part.shape[1]]] = 1
for ax in (0, 1):
    lift = np.max([shift(lift, s, ax) for s in range(-10, 11)], axis=0)
d = blur(d, 6) + blur(lift, 14) * .022
print("DEPTH facade", float(d[330, 640]), "road", float(d[700, 640]), "max", float(d.max()))
out = bpy.data.images.new("d", W, H, alpha=True); out.colorspace_settings.name = "Non-Color"
a = np.ones((H, W, 4), np.float32); a[..., :3] = np.clip(d, 0, 1)[::-1, :, None]; out.pixels.foreach_set(a.ravel())
out.filepath_raw = R + "street/depth.png"; out.file_format = "PNG"; out.save()
