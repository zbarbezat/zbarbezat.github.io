"""Give the page's dusk tree the colour the 3D street gives it, so it does not change when the camera leaves.
blender -b -P street/tree_match.py -- FRAME0.png   (post.py with RAW0=1 FRAMES=0); reads flight/backup/tree2f, writes street/tree2f"""
import bpy, numpy as np, json, glob, os, sys
R = "/Users/zak/src/site-redesign/"; exec(open(R + "street/rect.py").read())
want = load(sys.argv[sys.argv.index("--") + 1]); m = json.load(open(R + "street/tree2f/meta.json")); h, w = want.shape[:2]
S = R + "flight/backup/tree2f/"; t = load(S + "f000.png"); th, tw = t.shape[:2]
x, y = round(m["x"] * w), round(m["y"] * h); k = w / m["res"][0]; assert abs(k - 1) < 1e-6, k
th, tw = min(th, h - y), min(tw, w - x); a = t[:th, :tw]; b = want[y:y + th, x:x + tw]
solid = a[..., 3] > .97; print("solid", int(solid.sum()))
q = np.linspace(0, 1, 65); from_, to = [], []
for c in range(3):
    f, g = np.quantile(a[..., c][solid], q), np.quantile(b[..., c][solid], q)
    f, i = np.unique(f, return_index=True); g = g[i]; g = np.convolve(np.pad(g, 3, "edge"), np.ones(7) / 7, "valid")
    from_.append(f); to.append(g); print("channel", c, "was", a[..., c][solid].mean().round(3), "wanted", b[..., c][solid].mean().round(3))
def ap(v, f, g): return np.where(v < f[0], g[0] * v / max(f[0], 1e-6), np.where(v > f[-1], g[-1] + (v - f[-1]) * (1 - g[-1]) / max(1 - f[-1], 1e-6), np.interp(v, f, g))).astype(np.float32)
for p in sorted(glob.glob(S + "f*.png")):
    im = load(p)
    for c in range(3): im[..., c] = ap(im[..., c], from_[c], to[c])
    save(im, R + "street/tree2f/" + os.path.basename(p))
im = load(R + "street/tree2f/f000.png")[:th, :tw]; print("now", [im[..., c][solid].mean().round(3) for c in range(3)]); print("TREE MATCHED")
