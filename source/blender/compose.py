"""photo sky and road + modelled block (shots/block.png) + rendered street furniture -> street/plate3d.jpg
Run: blender -b --disable-autoexec -P compose.py"""
import bpy, numpy as np, subprocess, sys
R = "/Users/zak/src/site-redesign/"
exec(open(R + "street/rect.py").read())                      # load / save / sample

img = load(R + "street/plate_grid.png")
# a clean sky fitted to the photo's own open patches; the block and its wires are drawn over it
def basis(u, v):
    x, y = u / 2560.0, v / 760.0
    y = np.minimum(y, .5)                    # don't extrapolate the gradient down past what was fitted
    return np.stack([np.ones_like(x), x, y, x * x, x * y, y * y, y ** 3, x * y * y], -1)
pts, cols = [], []
for u0, u1, v0, v1 in ((1000, 1350, 0, 25), (1480, 1690, 0, 140), (1780, 2000, 0, 190), (2230, 2420, 40, 200), (2250, 2420, 230, 300), (2020, 2100, 120, 260), (2460, 2480, 250, 420), (2330, 2420, 320, 385)):
    uu, vv = np.meshgrid(np.arange(u0, u1, 5), np.arange(v0, v1, 5))
    pts.append(basis(uu.ravel().astype(float), vv.ravel().astype(float))); cols.append(img[vv.ravel(), uu.ravel(), :3])
A, c = np.concatenate(pts), np.concatenate(cols)
keep = np.ones(len(c), bool)
for _ in range(3):                                         # drop wires and twigs from the fit
    coef = np.linalg.lstsq(A[keep], c[keep], rcond=None)[0]
    err = np.abs(A @ coef - c).sum(1); keep = err < max(.03, np.percentile(err, 88))
uu, vv = np.meshgrid(np.arange(2480, dtype=float), np.arange(760, dtype=float))
sky = np.clip(basis(uu, vv) @ coef, 0, 1) + np.random.default_rng(5).normal(0, .006, (760, 2480, 1))
a = (np.clip((2478 - uu) / 18.0, 0, 1) * np.maximum(np.clip((2425 - uu) / 4.0, 0, 1), np.clip((545 - vv) / 20.0, 0, 1)))[..., None]
img[:760, :2480, :3] = img[:760, :2480, :3] * (1 - a) + sky * a
_rng, _src = np.random.default_rng(8), img.copy()
for (u0, v0), (u1, v1), r_ in (((2462, 121), (2560, 178), 3), ((2462, 231), (2560, 281), 4), ((2462, 463), (2560, 503), 4), ((2462, 506), (2560, 531), 3)):
    for u in range(u0 - 4, 2560):                           # the photo's leftover wires: open sky closes over them
        v = round(v0 + (v1 - v0) * (u - u0) / (u1 - u0)); near = _src[v - 16:v + 17, max(0, u - 9):u + 10, :3].reshape(-1, 3)
        open_ = near[near.sum(1) >= np.percentile(near.sum(1), 60)].mean(0)
        img[v - r_:v + r_ + 1, u, :3] = open_ + _rng.normal(0, .006, (2 * r_ + 1, 1))
img[..., 3] = 1
save(img, R + "shots/sky.png")
if __import__("os").environ.get("SKY_ONLY"): sys.exit(0)

G = 420                                            # soft bloom around the lamp lens
bloom = f"color=c=0xffb45a:s={G}x{G},format=rgba,geq=r='255':g='178+68*exp(-pow(hypot(X-{G/2},(Y-{G/2})*2)/20,2))':b='88+132*exp(-pow(hypot(X-{G/2},(Y-{G/2})*2)/20,2))':a='min(255,230*exp(-pow(hypot(X-{G/2},(Y-{G/2})*2.2)/22,2))+75*exp(-pow(hypot(X-{G/2},Y-{G/2})/85,2)))',trim=end_frame=1"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", R + "shots/sky.png", "-i", R + "shots/block.png",
                "-i", R + "street/statics3d.png", "-f", "lavfi", "-i", bloom, "-filter_complex",
                f"[0]scale=3840:2160:flags=lanczos[s];[2]scale=3840:2160:flags=lanczos[st];[3]scale={G * 3 // 2}:{G * 3 // 2}[bl];[s][1]overlay=0:0:format=auto[a];[a][st]overlay=0:0:format=auto[b];[b][bl]overlay={2356 * 3 // 2 - G * 3 // 4}:{226 * 3 // 2 - G * 3 // 4}:format=auto",
                "-frames:v", "1", "-q:v", "2", R + "street/plate3d.jpg"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", R + "street/plate3d.jpg", "-q:v", "3", R + "street/plate3d_web.jpg"], check=True)
print("COMPOSED")
