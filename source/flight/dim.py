"""Turn the street's cellar window down to match the dim room behind it, in finished pictures.
blender -b -P flight/dim.py -- POSES.json IN OUT [reverse]   IN/OUT: one picture, or two folders of frames f000.png..."""
import bpy, numpy as np, json, os, sys
from mathutils import Vector
exec(open("/Users/zak/src/site-redesign/street/rect.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
D = json.load(open(args[0])); SRC, DST = args[1:3]; REV = len(args) > 3
c0, c1, c2 = [Vector(p) for p in D["cellar"]]; out = Vector(D["out"])
ax = (c1 - c0).normalized(); up = Vector((0, 0, 1))
W_, H_ = (c1 - c0).length, c2.z - c0.z
def quad(s0, s1, z0, z1, d):
    return [c0 + ax * s + up * z - out * d for s, z in ((s0, z0), (s1, z0), (s1, z1), (s0, z1))]
def screen(q, pose, w, h):
    p, yaw, sh = Vector(pose[0]), pose[1], pose[2]
    fwd, right = Vector((-np.sin(yaw), np.cos(yaw), 0)), Vector((np.cos(yaw), np.sin(yaw), 0))
    r = q - p; depth = r.dot(fwd)
    if depth < .3: return None
    F = 40 / 36
    return (w / 2 + r.dot(right) / depth * F * w, h / 2 - (r.z / depth * F - sh) * w, depth)
def inside(pts, xx, yy):
    m = np.ones(xx.shape, np.float32)
    for i in range(4):                                        # soft-edged convex polygon
        (ax_, ay), (bx, by) = pts[i][:2], pts[(i + 1) % 4][:2]
        n = np.hypot(bx - ax_, by - ay) or 1
        side = ((bx - ax_) * (yy - ay) - (by - ay) * (xx - ax_)) / n
        m *= np.clip(.5 - side, 0, 1)                         # screen y runs down, so inside is negative
    return m
DOTS = [(1.0, .10, .07), (.10, .85, .35), (.12, .35, 1.0), (1.0, .50, .06), (1.0, .14, .40), (1.0, .76, .42)]
def dim(a, pose):
    h, w = a.shape[:2]
    if (Vector(pose[0]) - c0).dot(out) < .3: return a         # already indoors
    hole = [screen(q, pose, w, h) for q in quad(0, W_, 0, H_, 0)]
    glass = [screen(q, pose, w, h) for q in quad(.045, W_ - .045, .045, H_ - .045, .1)]
    if None in hole or None in glass: return a
    xs, ys = [p[0] for p in hole], [p[1] for p in hole]
    x0, x1, y0, y1 = int(max(0, min(xs) - 6)), int(min(w, max(xs) + 7)), int(max(0, min(ys) - 6)), int(min(h, max(ys) + 7))
    if x1 <= x0 or y1 <= y0: return a
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    m = (inside(hole, xx, yy) * inside(glass, xx, yy))[..., None]
    c = a[y0:y1, x0:x1, :3].copy()
    bright = np.clip((c @ np.array((.3, .6, .1), np.float32) - .18) * 3, 0, 1)[..., None]      # not the iron bars
    low = c * (.82 + (np.array((.34, .36, .40), np.float32) - .82) * bright)       # the lit part goes down, the frame stays
    for k in range(11):                                       # the string of lights along the top
        u = (k + .5) / 11
        q = screen(quad(u * W_, u * W_, H_ - .17 - .07 * abs(np.sin(u * np.pi * 3)), 0, .12)[0], pose, w, h)
        r = max(.7, .011 * 40 / 36 * w / q[2])
        col = np.array(DOTS[(k * 5) % 6], np.float32)
        d2 = (xx - q[0]) ** 2 + (yy - q[1]) ** 2
        g = (np.exp(-d2 / (r * r)) * .95 + np.exp(-d2 / (r * r * 14)) * .22)[..., None] * (.25 + .75 * bright)
        low = 1 - (1 - low) * (1 - np.clip(g * col, 0, 1))
    a[y0:y1, x0:x1, :3] = c * (1 - m) + low * m
    return a
if os.path.isdir(SRC):
    N = len(D["frames"])
    for n in range(N):
        a = load(f"{SRC}/f{n:03d}.png")
        save(dim(a, D["frames"][N - 1 - n if REV else n]), f"{DST}/f{n:03d}.png")
else:
    save(dim(load(SRC), D["frames"][0]), DST)
