"""grade the letter frames like the still and pack them: concepts/img/contact_letter.jpg (8 x 5 tiles)"""
import numpy as np, subprocess, glob, bpy
R = "/Users/zak/src/site-redesign/"
exec(open(R + "street/rect.py").read())
_b = open(R + "blender/basement_post.py").read()
exec(_b[_b.index("def blur("):_b.index("a = load(")])
curve = np.load(R + "shots/contact_curve.npy")
files = sorted(glob.glob(R + "shots/letter/*.png")); assert 20 < len(files) <= 40, len(files)
TW, TH = 375, 540
sheet = None
for n, f in enumerate(files):
    c = load(f)[..., :3]
    g = c.copy()
    for ch in range(3): g[..., ch] = np.interp(c[..., ch], curve[2 * ch], curve[2 * ch + 1])
    mix = .8
    g = c * (1 - mix) + g * mix
    g = g * .72 + blur(g.astype(np.float32), 1, 2) * .28
    save(np.dstack([np.clip(g, 0, 1), np.ones(g.shape[:2])]).astype(np.float32), R + "shots/letter_tmp.png")
    im = bpy.data.images.load(R + "shots/letter_tmp.png"); im.scale(TW, TH)
    a = np.empty(TW * TH * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
    if sheet is None: sheet = np.zeros((TH * 5, TW * 8, 4), np.float32); sheet[..., 3] = 1
    y, x = n // 8 * TH, n % 8 * TW
    sheet[y:y + TH, x:x + TW] = a.reshape(TH, TW, 4)[::-1]
save(sheet, R + "shots/letter_sheet.png")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", R + "shots/letter_sheet.png", "-q:v", "2", R + "concepts/img/contact_letter.jpg"], check=True)
print("PACKED", len(files))
