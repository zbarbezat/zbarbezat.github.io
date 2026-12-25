"""side by side: the photo (top) and a render (bottom), both lifted so the shadows can be compared
blender -b --disable-autoexec -P blender/match.py -- render.png out.png [crop u0 v0 u1 v1]"""
import numpy as np, sys
R = "/Users/zak/src/site-redesign/"
exec(open(R + "street/rect.py").read())
a = sys.argv[sys.argv.index("--") + 1:]
def fit(img, w=2048):
    h0, w0 = img.shape[:2]; h = w * 9 // 16
    yy, xx = np.meshgrid(np.linspace(0, h0 - 1, h), np.linspace(0, w0 - 1, w), indexing="ij")
    return img[yy.astype(int), xx.astype(int)]
ref, ren = fit(load(R + "concepts/img/basement_photo.jpg")), fit(load(a[0]))
if len(a) > 2:
    u0, v0, u1, v1 = map(int, a[2:6]); ref, ren = ref[v0:v1, u0:u1], ren[v0:v1, u0:u1]
    out = np.concatenate([ref, ren], 1)
else:
    out = np.concatenate([ref, ren], 0)
out = out.copy(); out[..., :3] = np.clip(out[..., :3], 0, 1) ** (1 / 1.6)
save(out, a[1]); print("MATCHED")
