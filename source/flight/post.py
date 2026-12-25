"""Composite, grade and join the two passes. ROOM=about (default), work, music or contact.  blender -b -P flight/post.py -- FGDIR BGDIR OUTDIR"""
import bpy, numpy as np, os, sys
ROOM = os.environ.get("ROOM", "about")
STILL = "basement" if ROOM == "music" else ROOM
R = "/Users/zak/src/site-redesign/"
FG, BG, OUT = sys.argv[sys.argv.index("--") + 1:][:3]
exec(open(R + "street/rect.py").read())                       # load / save
_f = open(R + "blender/film.py").read()
exec(_f[_f.index("LUMA = "):_f.index("def lens(")])            # the street's Portra grade, and its blur
def fit(a, w, h):
    im = bpy.data.images.new("t", a.shape[1], a.shape[0], alpha=True); im.pixels.foreach_set(np.ascontiguousarray(a[::-1], np.float32).ravel()); im.scale(w, h)
    o = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(o); bpy.data.images.remove(im); return o.reshape(h, w, 4)[::-1].copy()
PLATE = os.environ.get("PLATE")                               # make the page's own street picture instead: same scene, same finish
NIGHT = os.environ.get("NIGHT"); TREE = R + ("street/tree2n" if NIGHT else "street/tree2f")
N = 156 if ROOM == "contact" else 96
LINK = os.environ.get("LINK")                                 # one side of a window-to-window curve (flight/link.py)
if LINK: exec(open(R + "flight/link.py").read().split("if __name__")[0]); A_, B_ = LINK.split(",")
ONLY = [0] if PLATE else sorted(int(f_[1:4]) for f_ in os.listdir(FG) if f_.startswith("f") and f_.endswith(".png")) if LINK else [int(x) for x in os.environ["FRAMES"].split(",")] if os.environ.get("FRAMES") else range(N)
plate = load(R + ("street/plate3d_night_web.jpg" if NIGHT else "street/plate3d_film_web.jpg")) if not PLATE else np.zeros((2160, 3840, 4), np.float32); still = load(R + f"concepts/img/{STILL}_model.jpg"); raw = load(R + f"shots/{STILL}.png")
# the page draws its swaying tree over the plate, so the first frame has it too
_m = __import__("json").load(open(TREE + "/meta.json")); _t = load(TREE + "/f000.png")
_r = lambda n: np.clip(np.minimum(np.arange(n) + .5, n - np.arange(n) - .5) / 28, 0, 1).astype(np.float32)   # the page's soften(): no hard edge on its shadow
_t[..., 3] *= _r(_t.shape[0])[:, None] * _r(_t.shape[1])[None, :]
_h, _w = plate.shape[:2]; _k = _w / _m["res"][0]
_th, _tw = round(_t.shape[0] * _k), round(_t.shape[1] * _k)
_im = bpy.data.images.new("tr", _t.shape[1], _t.shape[0], alpha=True); _im.pixels.foreach_set(np.ascontiguousarray(_t[::-1], np.float32).ravel()); _im.scale(_tw, _th)
_o = np.empty(_tw * _th * 4, np.float32); _im.pixels.foreach_get(_o); _t = _o.reshape(_th, _tw, 4)[::-1]
_x, _y = round(_m["x"] * _w), round(_m["y"] * _h); _th, _tw = min(_th, _h - _y), min(_tw, _w - _x); _t = _t[:_th, :_tw]
plate[_y:_y + _th, _x:_x + _tw, :3] = plate[_y:_y + _th, _x:_x + _tw, :3] * (1 - _t[..., 3:]) + _t[..., :3] * _t[..., 3:]
# the room's own finishing, recovered from its still: what each raw level became
q = np.linspace(0, 1, 256)
lut = [(np.quantile(raw[..., c], q), np.quantile(still[..., c], q)) for c in range(3)]
ss = lambda a_, b_, t: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, (t - a_) / (b_ - a_))))
LAMP = __import__("json").load(open(f"{FG}/lamp.json"))
LAMP_FAR = LAMP["0"][2] if "0" in LAMP else 27.4
BULBS = __import__("json").load(open(f"{FG}/bulbs.json")) if os.path.exists(f"{FG}/bulbs.json") else {}
OPENS = __import__("json").load(open(f"{FG}/opens.json"))
def lens(c, opens, lamp, amt):
    """film.py's lens, following the lights as the camera moves: halation round what is lit, softness toward the corners"""
    h, w = c.shape[:2]; u, v = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32)); k_ = w / 2560
    rr = np.hypot((u - w / 2) / (w / 2), (v - h / 2) / (h / 2)) / 1.414
    soft = blur(c, max(1, round(w / 1920)), 2)
    k = np.maximum(np.clip(.16 + .84 * np.clip((rr - .45) / .55, 0, 1) ** 1.5, 0, .9), np.clip((v / h - .86) / .14, 0, 1) * .7)[..., None] * amt
    c = c * (1 - k) + soft * k
    src = np.zeros((h, w), np.float32); lit = np.clip((c @ LUMA - .35) / .4, 0, 1); near = 1.0
    for key, s in (("C1", .75), ("gC", 1.0), ("dC", .8), ("A1", .5), ("D1", .55), ("gF", .35), ("cellar", .16)):
        if key not in opens: continue
        p_ = np.array(opens[key][:4]) * (w, h); (x0, y0), (x1, y1) = p_.min(0), p_.max(0)
        np.maximum(src, ((u > x0) & (u < x1) & (v > y0) & (v < y1)) * lit * s, out=src)
        if key in ("gC", "dC", "C1", "cellar"): near = max(near, min(4.0, Z0 / opens[key][4]))
    def disc(x, y, rx, ry, s): np.maximum(src, s * np.clip(1.6 - 1.6 * np.hypot((u - x) / rx, (v - y) / ry), 0, 1), out=src)
    if "gC" in opens and "dC" in opens:                      # the porch lantern hangs between the door and the window
        d_, g_ = np.array(opens["dC"][:4]) * (w, h), np.array(opens["gC"][:4]) * (w, h)
        lx = d_[1] * (1 - LANT[0]) + g_[0] * LANT[0]; hh = g_[3, 1] - g_[0, 1]
        disc(lx[0], g_[0, 1] + LANT[1] * hh, .105 * hh, .16 * hh, 1.0)
    if lamp and lamp[2] > 1: z = min(3.0, LAMP_FAR / lamp[2]); disc(lamp[0] * w, lamp[1] * h, 42 * k_ * z, 24 * k_ * z, 1.0)
    halo = 0
    for radius, gain, tint in ((9, .07, (1.0, .52, .18)), (40, .26, (1.0, .53, .17)), (120, .8, (1.0, .58, .23))):
        halo = halo + np.clip(blur(src, max(1, round(radius * k_ / 1.5 * min(near, 2.5)))) * gain, 0, .15)[..., None] * np.array(tint, np.float32)
    return (1 - (1 - c) * (1 - np.clip(halo * amt, 0, 1))).astype(np.float32)
POSES = __import__("json").load(open(R + f"flight/poses_{ROOM}.json")) if not PLATE else None
WALL = {"about": 4.95, "work": 4.62, "music": 5.0, "contact": 4.28}[ROOM]
def held(a, n):
    """the still as the camera sees it from frame n, a little before it comes to rest: pinned to the far wall, so the dissolve never shows double"""
    h, w = a.shape[:2]; (p, _, sh), (e, _, se) = POSES["frames"][n], POSES["frames"][-1]; F = w * 40 / 36
    d = np.array(p) - np.array(e); D = WALL + (0 if ROOM == "contact" else float(d @ POSES["out"]))
    side = 0 if ROOM == "contact" else float(d @ POSES["ax"])
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    x = w / 2 + (xx - w / 2 + F * side / D) * D / WALL
    y = h / 2 + se * w + (yy - h / 2 - sh * w - F * float(d[2]) / D) * D / WALL
    edge = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))
    m = np.ones_like(edge) if n == len(POSES["frames"]) - 1 else np.clip(edge / 40 + 1e-3, 0, 1) if edge.min() < -.05 else np.ones_like(edge)
    return sample(a[..., :3], x, y), m[..., None]
_q = __import__("json").load(open(R + "street/open3d.json")); _d, _g = np.array(_q["dC"]), np.array(_q["gC"])
LANT = ((1134 - _d[1][0]) / (_g[0][0] - _d[1][0]), (783 - _g[0][1]) / (_g[3][1] - _g[0][1]))
Z0 = OPENS["0"]["gC"][4] if "0" in OPENS else 26.0
if LINK: LAMP_FAR, Z0 = [__import__('json').load(open(R + f'flight/frames/about/fg/{f_}.json')) for f_ in ('lamp', 'opens')]; LAMP_FAR, Z0 = LAMP_FAR['0'][2], Z0['0']['gC'][4]      # sizes are counted from the page's street view
for n in ONLY:
    t = n / (N - 1) if not LINK else state(ROOM, n if ROOM == A_ else M - n)
    f, b = load(f"{FG}/f{n:03d}.png"), load(f"{BG}/f{n:03d}.png")
    h, w = f.shape[:2]
    al = f[..., 3:]
    c = (f[..., :3] * al + b[..., :3] * (1 - al)).astype(np.float32)          # Blender's PNG alpha is straight
    k = ss(.42, .68, t)
    if str(n) in LAMP and LAMP[str(n)][2] > 1:                   # the lamp's bloom, as compose.py paints it on the plate
        lx, ly, depth = LAMP[str(n)]
        z = w / 2560 * min(3.0, LAMP_FAR / depth)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        dx, dy = xx - lx * w, yy - ly * h
        core, wide = np.exp(-(np.hypot(dx, dy * 2.2) / (22 * z)) ** 2), np.exp(-(np.hypot(dx, dy) / (85 * z)) ** 2)
        al_ = np.clip((230 * core + 75 * wide) / 255, 0, 1)[..., None]
        tint = np.stack([np.ones_like(core), (178 + 68 * core) / 255, (88 + 132 * core) / 255], -1)
        if ROOM == "contact": al_ = al_ * (1 - ss(.3, .42, t))    # indoors after this: the walls are in the way
        c = (c * (1 - al_) + tint * al_).astype(np.float32)
    if k < 1: street = grade(lens(c, OPENS.get(str(n), {}), LAMP.get(str(n)), 1 - ss(.3, .62, t)))
    else: street = c
    room = np.stack([np.interp(c[..., i], *lut[i]) for i in range(3)], -1).astype(np.float32)
    c = street * (1 - k) + room * k
    if str(n) in BULBS:                                          # each bulb as basement_post.py paints it
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        for bx, by, depth, col in BULBS[str(n)]:
            x, y = bx * w, by * h
            r = max(1.5, .0105 * w * 40 / 36 / depth)
            tint = np.array(col, np.float32) ** .75
            for rr, gain in ((r * 2.3, .42 * (.35 + .65 * k)), (r * 7.5, .11 * k)):
                x0, x1, y0, y1 = int(max(0, x - rr * 2)), int(min(w, x + rr * 2)), int(max(0, y - rr * 2)), int(min(h, y + rr * 2))
                if x1 <= x0 or y1 <= y0: continue
                d2 = ((xx[y0:y1, x0:x1] - x) ** 2 + (yy[y0:y1, x0:x1] - y) ** 2) / (rr * rr)
                add = np.exp(-d2 * 1.6)[..., None] * tint * gain
                c[y0:y1, x0:x1] = 1 - (1 - c[y0:y1, x0:x1]) * (1 - add)
    a0 = 0 if PLATE or LINK or os.environ.get("RAW0") else 1 - ss(0, .04, t)                      # leave from the page's exact street, arrive on the room's exact still
    a1 = ss(.92 if ROOM == "contact" else .925, .99, t)
    if a0 > 0: c = c * (1 - a0) + fit(plate, w, h)[..., :3] * a0
    if a1 > 0: st_, m_ = held(fit(still, w, h), n); m_ = m_ * a1; c = c * (1 - m_) + st_ * m_
    out = np.ones((h, w, 4), np.float32); out[..., :3] = np.clip(c, 0, 1)
    save(out, OUT if PLATE else f"{OUT}/f{n:03d}.png")
    print("POST", n, flush=True)
