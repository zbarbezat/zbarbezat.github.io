"""Night, from the same frames: take the evening sky's light out of what was rendered and leave the lamps burning.
blender -b -P flight/night.py -- FRAMEDIR OUTDIR   (FRAMEDIR holds fg bg ex) -> OUTDIR/fg OUTDIR/bg, for post.py with NIGHT=1"""
import bpy, numpy as np, json, os, sys, shutil, glob
import OpenImageIO as oiio, PyOpenColorIO as ocio
R = "/Users/zak/src/site-redesign/"; exec(open(R + "street/rect.py").read())
_f = open(R + "blender/film.py").read(); exec(_f[_f.index("def blur("):_f.index("def lens(")])
SRC, DST = sys.argv[sys.argv.index("--") + 1:][:2]
ONLY = [int(x) for x in os.environ["FRAMES"].split(",")] if os.environ.get("FRAMES") else None
cfg = ocio.Config.CreateFromFile(os.path.join(bpy.utils.resource_path("LOCAL"), "datafiles/colormanagement/config.ocio"))
cpu = cfg.getProcessor(ocio.DisplayViewTransform("scene_linear", "sRGB", "AgX")).getDefaultCPUProcessor()
def agx(lin):
    a = np.ascontiguousarray(lin, np.float32).copy(); cpu.applyRGB(a); return a
KEEP = np.array((.050, .085, .175), np.float32)                 # what is left of the sky after dark
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32)
enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - .055).astype(np.float32)
for d in ("fg", "bg"): os.makedirs(f"{DST}/{d}", exist_ok=True)
for j in glob.glob(f"{SRC}/fg/*.json"): shutil.copy(j, f"{DST}/fg/")
for p in sorted(glob.glob(f"{SRC}/fg/f*.png")):
    n = int(os.path.basename(p)[1:4]); ex = f"{SRC}/ex/f{n:03d}.exr"
    if ONLY and n not in ONLY: continue
    if os.path.exists(ex):
        im = oiio.ImageInput.open(ex); parts = {}; q = 0         # each layer is a part of its own
        while im.seek_subimage(q, 0):
            sp = im.spec()
            for i, c_ in enumerate(sp.channelnames): parts[c_] = (q, i)
            q += 1
        data = {q_: im.read_image(q_, 0, 0, im.spec(q_).nchannels, "float") for q_ in {v[0] for k_, v in parts.items() if "Combined" in k_ or "Noisy" in k_}}
        im.close()
        def get(key, chans="RGB"):
            out_ = []
            for k in chans:
                m_ = [v for c_, v in parts.items() if key in c_ and c_.endswith("." + k)]; assert len(m_) == 1, (key, list(parts))
                out_.append(data[m_[0][0]][..., m_[0][1]])
            return np.stack(out_, -1)
        al = get(".Combined.", "A")
        full, sky, noisy = get(".Combined."), get("Combined_sky"), get("Noisy Image")
        share = np.clip(blur(sky, 2, 2) / np.maximum(blur(noisy, 2, 2), 1e-4), 0, 1)      # smooth share of a clean picture: no grain
        dark = full * (1 - share * (1 - KEEP))
        c = agx(np.maximum(dark / np.maximum(al, 1e-3), 0) * 2 ** json.load(open(ex[:-3] + "json")))
        o = np.concatenate([np.clip(c, 0, 1), al], -1).astype(np.float32); save(o, f"{DST}/fg/f{n:03d}.png")
    else: shutil.copy(p, f"{DST}/fg/")
    b = load(f"{SRC}/bg/f{n:03d}.png"); c = lin(b[..., :3])
    warm = np.clip((c[..., 0] - c[..., 2]) / (c[..., 0] + c[..., 2] + 1e-4) * 2.6 - .1, 0, 1)[..., None]    # the lamp's pool on the road stays
    c = c * (np.array((.075, .095, .165), np.float32) * (1 - warm) + np.array((.62, .54, .42), np.float32) * warm)
    b[..., :3] = np.clip(enc(c), 0, 1); save(b, f"{DST}/bg/f{n:03d}.png")
    print("NIGHT", n, flush=True)
