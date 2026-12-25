"""Portra 400 through a 40 mm lens: grade the street plate, tree and car alike.
Run: blender -b --disable-autoexec -P blender/film.py   (after build.sh)"""
import numpy as np, os, shutil, glob, json
R = "/Users/zak/src/site-redesign/"
exec(open(R + "street/rect.py").read())                       # load / save / sample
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

def lens(a):
    """halation, a touch of softness that grows toward the corners, faint lateral colour"""
    h, w = a.shape[:2]
    c = a[..., :3]
    u, v = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    cx, cy = w / 2, h / 2
    rr = np.hypot((u - cx) / cx, (v - cy) / cy) / 1.414
    soft = blur(c, 2, 2)
    k = np.clip(.16 + .84 * np.clip((rr - .45) / .55, 0, 1) ** 1.5, 0, .9)[..., None]
    k = np.maximum(k, (np.clip((v / h - .86) / .14, 0, 1) * .7)[..., None])        # the near road falls just out of focus
    c = c * (1 - k) + soft * k
    for ch, s in ((0, 1.0007), (2, .9993)):
        c[..., ch] = sample(c[..., ch:ch + 1], (u - cx) / s + cx, (v - cy) / s + cy)[..., 0]
    # glow from the real light sources: lit openings, the porch lantern, the streetlamp
    k_ = w / 2560.0
    q = json.load(open(R + "street/open3d.json"))
    src = np.zeros((h, w), np.float32)
    def disc(x, y, rx, ry, s):
        np.maximum(src, s * np.clip(1.6 - 1.6 * np.hypot((u - x * k_) / (rx * k_), (v - y * k_) / (ry * k_)), 0, 1), out=src)
    for key, s in (("C1", .75), ("gC", 1.0), ("dC", .8), ("A1", .5), ("D1", .55), ("gF", .35)):
        p_ = np.array(q[key]); cx_, cy_ = p_.mean(0)
        rw, rh = (p_[:, 0].max() - p_[:, 0].min()) / 2, (p_[:, 1].max() - p_[:, 1].min()) / 2
        lit = np.clip((c @ LUMA - .35) / .4, 0, 1)                      # only the bright parts of each window
        box_ = (np.abs(u - cx_ * k_) < rw * k_) & (np.abs(v - cy_ * k_) < rh * k_)
        np.maximum(src, box_ * lit * s, out=src)
    disc(1134, 783, 20, 30, 1.0)
    disc(2352, 228, 42, 24, 1.0)
    disc(1270, 1069, 66, 38, .5)
    halo = 0
    for radius, gain, tint in ((9, .07, (1.0, .52, .18)), (40, .26, (1.0, .53, .17)), (120, .8, (1.0, .58, .23))):
        halo = halo + np.clip(blur(src, radius) * gain, 0, .15)[..., None] * np.array(tint, np.float32)
    a[..., :3] = 1 - (1 - c) * (1 - np.clip(halo, 0, 1))
    return a

def run(src, dst, optics=False):
    a = load(src)
    if optics:
        a = lens(a)
    a[..., :3] = grade(a[..., :3])
    save(a, dst)

tmp = R + "shots/film.png"
run(R + "street/plate3d.jpg", tmp, optics=True)
import subprocess
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-q:v", "3", R + "street/plate3d_film_web.jpg"], check=True)
for d in ("tree2", "drive5"):
    os.makedirs(R + "street/" + d + "f", exist_ok=True)
    shutil.copy(R + "street/" + d + "/meta.json", R + "street/" + d + "f/meta.json")
    for f in glob.glob(R + "street/" + d + "/f*.png"):
        run(f, R + "street/" + d + "f/" + os.path.basename(f))
print("FILM done")
