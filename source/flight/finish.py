"""Give a move's frames the look the live page draws over its pictures, so neither end shows a seam; and cut the phone version.
blender -b -P flight/finish.py -- ROOM IN OUTWIDE OUTTALL
Numbers mirror the shaders in concepts/street_look.js, room_model.js and music_model.js. The CSS shade is added by flight.js."""
import bpy, numpy as np, json, os, sys
R = "/Users/zak/src/site-redesign/"
exec(open(R + "street/rect.py").read())
ROOM, SRC, WIDE, TALL = sys.argv[sys.argv.index("--") + 1:][:4]
PAN = json.load(open(R + "flight/pan.json"))[ROOM]; N = len(PAN)
music = ROOM == "music"
ZOOM, BEND, VIG = (1.04, .028, .22) if music else (1.035, .022, .20)
ss = lambda a, b, x: (lambda q: q * q * (3 - 2 * q))(np.clip((x - a) / (b - a), 0, 1))
def look(a, sx, sy, k):
    """the picture as the page shows it at stage positions sx, sy (0..1); k = 0 street, 1 room"""
    h, w = a.shape[:2]
    cx, cy = sx - .5, sy - .5
    r2 = (cx * 16 / 9) ** 2 + cy ** 2
    f = (1 + k * BEND * (r2 - .5)) / (1.034 + (ZOOM - 1.034) * k)
    px, py = (.5 + cx * f) * w - .5, (.5 + cy * f) * h - .5
    c = sample(a[..., :3], px, py)
    if k > 0:
        soft = ss(.3, .95, r2) * 2 * w / 2880 * k                         # corners fall off focus
        ring = [sample(a[..., :3], px + np.cos(q) * soft * m, py + np.sin(q) * soft * m) for q, m in zip(np.arange(8) * .785398, (1, 2) * 4)]
        c = sum(ring) / 8
        if music:
            hal = sum(np.maximum(sample(a[..., :3], px + np.cos(i * .5236) * (7 + i % 3 * 7) * w / 2880, py + np.sin(i * .5236) * (7 + i % 3 * 7) * w / 2880) - .72, 0) for i in range(12)) / 12
            d = c + hal * np.array((.55, .42, .4), np.float32)
            d = d + (d * d * (3 - 2 * d) - d) * .03
            c = c + (d * .985 + np.array((.004, .003, .002), np.float32) - c) * k
        c = c * (1 - VIG * k * ss(.2, 1.05, r2))[..., None]
    return np.clip(c, 0, 1)
for n in range(N):
    a = load(f"{SRC}/f{n:03d}.png"); h, w = a.shape[:2]; t = n / (N - 1)
    k = float(ss(.72, .97, t))
    for out, W_, cx in ((WIDE, w, None), (TALL, 608, PAN[n])):
        yy, xx = np.mgrid[0:h, 0:W_].astype(np.float32)
        sx = (xx + .5) / w if cx is None else cx + (xx + .5 - W_ / 2) / w     # the follow is sub-pixel, so it cannot step
        o = np.ones((h, W_, 4), np.float32); o[..., :3] = look(a, sx, (yy + .5) / h, k)
        save(o, f"{out}/f{n:03d}.png")
print("FINISHED", ROOM)
