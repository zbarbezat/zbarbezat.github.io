"""Film a room render like its reference photo.  blender -b --disable-autoexec -P blender/room_post.py -- NAME"""
import numpy as np, subprocess, sys, bpy
R = "/Users/zak/src/site-redesign/"
NAME = sys.argv[sys.argv.index("--") + 1]
exec(open(R + "street/rect.py").read())
_b = open(R + "blender/basement_post.py").read()
LUMA = np.array((.2126, .7152, .0722), np.float32)
exec(_b[_b.index("def blur("):_b.index("a = load(")])
a = load(R + f"shots/{NAME}.png"); c = a[..., :3]
hot = c * np.clip((c @ LUMA - .62) / .3, 0, 1)[..., None]
c = 1 - (1 - c) * (1 - np.clip(blur(hot, 8) * .35 + blur(hot, 34) * .45, 0, .45))
h, w = c.shape[:2]
u, v = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
for ch, s in ((0, 1.0008), (2, .9992)):
    c[..., ch] = sample(c[..., ch:ch + 1], (u - w / 2) / s + w / 2, (v - h / 2) / s + h / 2)[..., 0]
ref = load(R + f"concepts/img/rooms/{dict(about='about_b').get(NAME, NAME + '_a')}.png")[..., :3]
qs = np.concatenate([np.linspace(0, .99, 100), [.995, .999, 1.0]])
# parts that deliberately differ from the photo (x0, y0, x1, y1 in its 2048x1152 pixels) are left out of the match
OWN = {"contact": [(834, 0, 1314, 564)]}.get(NAME, [])
def keep(img):
    hh, ww = img.shape[:2]; k = np.ones((hh, ww), bool)
    for x0, y0, x1, y1 in OWN: k[y0 * hh // 1152:y1 * hh // 1152, x0 * ww // 2048:x1 * ww // 2048] = False
    return k
kc, kr = keep(c), keep(ref)
if NAME in ("work", "about"):                      # this room's own colours are right: match only its brightness, so the sky stays blue
    yc, yr = c @ LUMA, ref @ LUMA
    y2 = np.interp(yc, np.quantile(yc[::3, ::3], qs), np.quantile(yr[::3, ::3], qs)).astype(np.float32)
    gain = 1 + .65 * (np.clip(y2 / np.maximum(yc, .02), .6, 1.7) - 1)
    c2 = np.clip(c * gain[..., None], 0, 1)
    if NAME == "about":                  # the parlor is all lamplight: lean its colour balance toward the photo's amber too
        want = ref[::4, ::4].reshape(-1, 3).mean(0) / yr.mean(); have = c2[::4, ::4].reshape(-1, 3).mean(0) / (c2 @ LUMA).mean()
        c2 = np.clip(c2 * (1 + .7 * (want / have - 1)).astype(np.float32), 0, 1)
    a[..., :3] = c2
    a[..., :3] = a[..., :3] * .8 + blur(a[..., :3], 1, 2) * .2
    save(a, R + f"shots/{NAME}_film.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", R + f"shots/{NAME}_film.png", "-q:v", "2", R + f"concepts/img/{NAME}_model.jpg"], check=True)
    print("POSTED"); sys.exit(0)
g = c.copy(); curve = []
for ch in range(3):
    xp, fp = np.quantile(c[..., ch][kc][::7], qs), np.quantile(ref[..., ch][kr][::7], qs); curve += [xp, fp]
    g[..., ch] = np.interp(c[..., ch], xp, fp)
np.save(R + f"shots/{NAME}_curve.npy", np.array(curve))
mix = np.where(kc, .8, .3)[..., None].astype(np.float32)
g = c * (1 - mix) + g * mix
g = g * .72 + blur(g, 1, 2) * .28
a[..., :3] = np.clip(g, 0, 1)
save(a, R + f"shots/{NAME}_film.png")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", R + f"shots/{NAME}_film.png", "-q:v", "2", R + f"concepts/img/{NAME}_model.jpg"], check=True)
print("POSTED")
