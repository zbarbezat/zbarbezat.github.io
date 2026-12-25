"""Room A's move backwards, the curve, room B's move forwards: one run of frames.
blender -b -P flight/join.py -- A B CURVE_A CURVE_B OUT [night]     (CURVE_x: post.py's output for each side)"""
import bpy, numpy as np, os, sys
R = "/Users/zak/src/site-redesign/"; exec(open(R + "street/rect.py").read()); exec(open(R + "flight/link.py").read().split("if __name__")[0])
A, B, CA, CB, OUT, *night = sys.argv[sys.argv.index("--") + 1:]; os.makedirs(OUT, exist_ok=True)
fx = lambda r, n: f"{R}flight/frames/{r}/{'night/' if night else ''}fx/f{n:03d}.png"
first = load(f"{CA}/f001.png"); h, w = first.shape[:2]; k = 0
def put(a):
    global k
    save(a, f"{OUT}/f{k:03d}.png"); k += 1
def full(p):
    a = load(p)
    if a.shape[1] != w:                                       # a rough version: bring the finished frames down to its size
        im = bpy.data.images.load(p); im.scale(w, h); o = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(o); bpy.data.images.remove(im); a = o.reshape(h, w, 4)[::-1].copy()
    return a
for n in range(LAST[A], HAND[A] - 1, -1): put(full(fx(A, n)))
for n in range(1, M):
    m = min(1, max(0, (n - (M / 2 - OVER) + .5) / (2 * OVER + 1))); m = m * m * (3 - 2 * m)
    a = load(f"{CA}/f{n:03d}.png") if m < 1 and n <= M // 2 + OVER else None; b = load(f"{CB}/f{n:03d}.png") if n >= M // 2 - OVER else None
    put(a if b is None else b if a is None else a * (1 - m) + b * m)
for n in range(HAND[B], LAST[B] + 1): put(full(fx(B, n)))
print("JOINED", A, B, k)
