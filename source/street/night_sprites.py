"""The night tree graded like the street, and the passing car after dark.  blender -b -P street/night_sprites.py
(after NIGHT=1 blender -b -P street/tree_ph.py)"""
import numpy as np, glob, os, shutil, bpy
R = "/Users/zak/src/site-redesign/"; exec(open(R + "street/rect.py").read())
_f = open(R + "blender/film.py").read(); exec(_f[_f.index("LUMA = "):_f.index("def blur(")])
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32)
enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055).astype(np.float32)
for a, b in (("tree2n_raw", "tree2n"), ("drive5", "drive5n")):
    os.makedirs(R + f"street/{b}", exist_ok=True); shutil.copy(R + f"street/{a}/meta.json", R + f"street/{b}/")
    for p in glob.glob(R + f"street/{a}/f*.png"):
        im = load(p); c = im[..., :3]
        if a == "drive5":                                   # its own lamps and the sodium on its flanks stay, the sky on it goes
            y = (c @ LUMA)[..., None]; warm = np.clip((c[..., :1] - c[..., 2:3]) / (c[..., :1] + c[..., 2:3] + 1e-3) * 2.2, 0, 1); glow = np.clip((y - .62) / .25, 0, 1)
            keep = np.maximum(warm * .75, glow)
            c = enc(lin(c) * (np.array((.09, .12, .2), np.float32) * (1 - keep) + keep))
        im[..., :3] = grade(np.clip(c, 0, 1)); save(im, R + f"street/{b}/{os.path.basename(p)}")
print("NIGHT SPRITES")
