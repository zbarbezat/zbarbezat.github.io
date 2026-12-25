"""Basement: film the render the same way as the street, and build the glow masks for its lights.
blender -b --disable-autoexec -P blender/basement_post.py"""
import numpy as np, subprocess
R = "/Users/zak/src/site-redesign/"
exec(open(R + "street/rect.py").read())
LUMA = np.array((.2126, .7152, .0722), np.float32)

def grade(c):
    """colour only, so it can be applied to the photo plate and to every sprite alike"""
    y = (c @ LUMA)[..., None]
    chroma = c - y
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    red = np.clip((r - np.maximum(g, b)) * 3.2, 0, 1)[..., None]           # how red / blue / green a pixel is
    blue = np.clip((b - np.maximum(r, g)) * 3.2, 0, 1)[..., None]
    green = np.clip((g - np.maximum(r, b)) * 4.0, 0, 1)[..., None]
    chroma = chroma * (.90 - .16 * red - .10 * blue - .14 * green)
    out = y + chroma
    out = out + red * np.array((0.0, .022, -.004))                          # brick leans apricot, not crimson
    out = out + blue * np.array((-.012, .030, -.012))                       # sky leans teal
    out = out + green * np.array((.028, 0.0, -.012))                        # leaves lean olive
    out = np.clip(out, 0, 1)
    out = 1 - (1 - out) ** 1.10                                             # open the midtones, as overrated-by-a-stop negative does
    hi = np.clip((out - .70) / .30, 0, 1)
    out = out - .085 * hi ** 2                                              # long shoulder: highlights never clip
    out = .042 + out * (.985 - .042)                                        # milky blacks
    y = (out @ LUMA)[..., None]
    shadow = np.clip(1 - y * 2.4, 0, 1)
    light = np.clip((y - .22) * 1.8, 0, 1)
    out = out + shadow * np.array((.004, .007, -.002)) + light * np.array((.050, .012, -.046))
    out = out * np.array((1.028, 1.0, .958))                                # warm printing filter
    return np.clip(out, 0, 1).astype(np.float32)

def blur(a, r, passes=3):
    for _ in range(passes):
        for ax in (0, 1):
            pad = [(r + 1, r) if i == ax else (0, 0) for i in range(a.ndim)]
            acc = np.cumsum(np.pad(a, pad, mode="edge"), axis=ax, dtype=np.float64)
            n = a.shape[ax]
            a = ((np.take(acc, range(2 * r + 1, 2 * r + 1 + n), axis=ax) - np.take(acc, range(n), axis=ax)) / (2 * r + 1)).astype(np.float32)
    return a

a = load(R + "shots/basement.png")
c = a[..., :3]
# halation: the bulbs and jewels bleed a little into the film around them
hot = c * np.clip((c @ LUMA - .5) / .3, 0, 1)[..., None]
halo = blur(hot, 6) * .45 + blur(hot, 26) * .5
c = 1 - (1 - c) * (1 - np.clip(halo, 0, .5))
h, w = c.shape[:2]
u, v = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
for ch, s in ((0, 1.0008), (2, .9992)):
    c[..., ch] = sample(c[..., ch:ch + 1], (u - w / 2) / s + w / 2, (v - h / 2) / s + h / 2)[..., 0]
# print it like the photo: match each channel's distribution of tones, most of the way
ref = load(R + "concepts/img/basement_photo.jpg")[..., :3]
qs = np.concatenate([np.linspace(0, .99, 100), [.995, .999, 1.0]])
g = c.copy()
for ch in range(3):
    g[..., ch] = np.interp(c[..., ch], np.quantile(c[::3, ::3, ch], qs), np.quantile(ref[::3, ::3, ch], qs))
g = c * .12 + g * .88
# a real lens and sensor are never this crisp
g = g * .7 + blur(g, 1, 2) * .3
# each bulb as the camera saw it: a hot centre, its own colour round it, a wide faint spill
import json
core, mid, wide = (np.zeros((h, w, 3), np.float32) for _ in range(3))
for bx, by, br, col in json.load(open(R + "shots/bulbs.json")):
    x, y, r = bx * w, by * h, max(2.0, br * w)
    tint = np.array(col, np.float32) ** .75
    for buf, rr, k in ((core, r * .62, 1.0), (mid, r * 2.3, .42), (wide, r * 7.5, .11)):
        x0, x1, y0, y1 = int(max(0, x - rr * 2)), int(min(w, x + rr * 2)), int(max(0, y - rr * 2)), int(min(h, y + rr * 2))
        if x1 <= x0 or y1 <= y0: continue
        d2 = ((u[y0:y1, x0:x1] - x) ** 2 + (v[y0:y1, x0:x1] - y) ** 2) / (rr * rr)
        buf[y0:y1, x0:x1] = np.maximum(buf[y0:y1, x0:x1], (np.exp(-d2 * 1.6) * k)[..., None] * (tint * .85 + (.15 if buf is core else 0)))
for buf in (wide, mid):
    g = 1 - (1 - g) * (1 - np.clip(buf, 0, 1))
a_ = np.clip(core.max(-1) * 1.3, 0, 1)[..., None]
g = g * (1 - a_ * .8) + np.clip(core * 1.25, 0, 1) * a_ * .8 + np.clip(core - .6, 0, 1) * .3
g = np.clip(g, 0, 1)
a[..., :3] = g
save(a, R + "shots/basement_film.png")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", R + "shots/basement_film.png", "-q:v", "2", R + "concepts/img/basement_model.jpg"], check=True)

# glow mask: what share of each pixel's light comes from each third of the bulbs
full = load(R + "shots/basement.png")[..., :3]
def small(x): return (x[::2, ::2] + x[1::2, ::2] + x[::2, 1::2] + x[1::2, 1::2]) / 4
def linear(x): return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
total = small(full) @ LUMA
m = np.ones((*total.shape, 4), np.float32)
for k in range(3):
    g = load(R + f"shots/basement_g{k}.png")[..., :3]
    if g.shape[1] != total.shape[1]: raise SystemExit("glow pass size")
    share = linear(g) @ LUMA / np.maximum(linear(total), 1e-4)
    m[..., k] = np.clip(blur(np.clip(share, 0, 1)[..., None], 3)[..., 0], 0, 1) * np.clip(total * 6, 0, 1)
# things that shine by themselves (logo, jewels, the night sky) show up in every pass: keep them still
m[..., :3] *= np.clip((1.45 - m[..., :3].sum(-1)) / .35, 0, 1)[..., None]
m[..., :3] -= m[..., :3].min(-1, keepdims=True) * .85      # only what differs between groups should move
save(m, R + "concepts/img/basement_model_glow.png")
print("POSTED")
