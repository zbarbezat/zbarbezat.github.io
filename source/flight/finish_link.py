"""The last step for a window-to-window clip: the look the live page draws over its rooms, at both ends, and the phone version's sideways follow.
blender -b -P flight/finish_link.py -- A B IN OUTWIDE OUTTALL      (IN: join.py's frames; the mirror of finish.py)
Also writes the follow for tablets held upright into flight/pan_links.json"""
import bpy, numpy as np, json, math, os, sys
R = "/Users/zak/src/site-redesign/"
exec(open(R + "street/rect.py").read()); exec(open(R + "flight/link.py").read().split("if __name__")[0])
_s = open(R + "flight/finish.py").read(); exec(_s[_s.index("ss = lambda"):_s.index("for n in range(N):")])
A, B, SRC, WIDE, TALL = sys.argv[sys.argv.index("--") + 1:][:5]
P = {r: json.load(open(F_ + f"poses_{r}.json")) for r in (A, B)}; PANS = json.load(open(F_ + "pan.json"))
def aim(r, q):                                                # where room r's window sits across the picture
    p, yaw, T = q[:3], q[3], P[r]["target"]; d = (T[0] - p[0], T[1] - p[1])
    depth = max(.3, d[1] * math.cos(yaw) - d[0] * math.sin(yaw)); u = .5 + (d[0] * math.cos(yaw) + d[1] * math.sin(yaw)) / depth * 40 / 36
    far = sum((p[i] - T[i]) * P[r]["out"][i] for i in range(3)); return .5 + (max(.16, min(.84, u)) - .5) * float(ss(.2, 2.5, far))
run = [(A, n / LAST[A], PANS[A][n]) for n in range(LAST[A], HAND[A] - 1, -1)]
for n, q in enumerate(plan(A, B)):
    if 0 < n < M: m = float(ss(.12, .88, n / M)); run.append((None, 0, aim(A, q) * (1 - m) + aim(B, q) * m))
run += [(B, n / LAST[B], PANS[B][n]) for n in range(HAND[B], LAST[B] + 1)]
N = len(run); w_ = [math.exp(-.5 * (i / 6) ** 2) for i in range(-15, 16)]
u_ = [sum(k * run[max(0, min(N - 1, n + i))][2] for k, i in zip(w_, range(-15, 16))) / sum(w_) for n in range(N)]
d0, d1 = run[0][2] - u_[0], run[-1][2] - u_[-1]                # exact where a live room takes over
u_ = [u + d0 * (1 - float(ss(0, 25, n))) + d1 * float(ss(N - 26, N - 1, n)) for n, u in enumerate(u_)]
f = R + "flight/pan_links.json"; t_ = json.load(open(f)) if os.path.exists(f) else {}
t_[f"{A}_{B}"] = [round(u_[round(i * (N - 1) / 24)], 3) for i in range(25)]; json.dump(t_, open(f, "w"))
if not SRC == "-":
    assert len([x for x in os.listdir(SRC) if x.endswith(".png")]) == N, "frames missing"
    for n, (r, t, _) in enumerate(run):
        a = load(f"{SRC}/f{n:03d}.png"); h, w = a.shape[:2]; k = float(ss(.72, .97, t)); music = r == "music"
        ZOOM, BEND, VIG = (1.04, .028, .22) if music else (1.035, .022, .20)
        for out, W_, cx in ((WIDE, w, None), (TALL, round(608 * h / 1080 / 2) * 2, u_[n])):
            yy, xx = np.mgrid[0:h, 0:W_].astype(np.float32)
            sx = (xx + .5) / w if cx is None else cx + (xx + .5 - W_ / 2) / w
            o = np.ones((h, W_, 4), np.float32); o[..., :3] = look(a, sx, (yy + .5) / h, k); save(o, f"{out}/f{n:03d}.png")
print("FINISHED", A, B, N, "pan", min(u_), max(u_), "biggest step", max(abs(a - b) for a, b in zip(u_, u_[1:])))
