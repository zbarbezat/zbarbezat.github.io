"""The striped wool throw over the back of the chair, with its fringe."""
def wool_tex():
    h, w = 640, 420
    y = np.linspace(0, 1, h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)
    img = np.zeros((h, w, 3), np.float32) + rgbf("#a8906a")
    for a, b, c in ((.50, .58, "#7a2c1e"), (.66, .76, "#2c3450"), (.585, .60, "#a8886a")):
        img = mixc(img, rgbf(c), ((y > a) & (y < b)) * 1.0)
    img *= (1 + (vnoise(h, w, (2, 9), 1) - .5) * .28 + (vnoise(h, w, (9, 2), 2) - .5) * .2 + (vnoise(h, w, 3, 3) - .5) * .22)[..., None]
    return np.clip(img, 0, 1)
WOOL = image_mat("wool", wool_tex(), .95)
b_ = WOOL.node_tree.nodes["Principled BSDF"]; b_.inputs["Sheen Weight"].default_value = .6; b_.inputs["Specular IOR Level"].default_value = .1
# path from behind the back, over its crest, down the front (chair-local y, z)
path = [(.45, .9), (.425, .948), (.39, .968), (.33, .968), (.27, .95), (.235, .88), (.215, .78), (.195, .68), (.182, .61)]
path = smooth_path([V((0, y, z)) for y, z in path], 6)
nx, n_ = 60, len(path)
vs, uv, fs = [], [], []
for j, p in enumerate(path):
    t = j / (n_ - 1)
    for i in range(nx + 1):
        s = i / nx
        x = -.25 + .4 * s * (1 - .1 * math.sin(math.pi * t)) + .08 * t + .014 * mnoise.noise(Vector((s * 2, t * 6, 9))) - .04 + .006 * mnoise.noise(Vector((s * 5, t * 4, 1)))
        fold = .02 * math.sin(s * 11 + t * 3) * t + .018 * mnoise.noise(Vector((s * 7, t * 5, 4)))
        vs.append(L_(x, p.y - abs(fold) if t > .5 else p.y + abs(fold), p.z + .012 * max(0, 1 - (2 * (x + .07) / .5) ** 2) - (.07 * s * t) - .034 * s ** 3 + .012 * mnoise.noise(Vector((s * 4, t * 9, 2))))); uv.append((s, 1 - t))
for j in range(n_ - 1):
    for i in range(nx):
        a = j * (nx + 1) + i
        fs.append((a, a + 1, a + nx + 2, a + nx + 1))
o = obj("throw", vs, fs, WOOL)
lay = o.data.uv_layers.new()
for li, loop in enumerate(o.data.loops): lay.data[li].uv = uv[loop.vertex_index]
finish(o, 80); so = o.modifiers.new("t", "SOLIDIFY"); so.thickness, so.offset = .009, 0
FR = [M("fringe%d" % i, c, .95, grain=.3, gscale=200) for i, c in enumerate(("#b49a70", "#c8b088", "#9a7e56"))]
for i in range(0, nx + 1, 2):
    p = vs[(n_ - 1) * (nx + 1) + i]
    for k in range(2):
        q = p + V((rnd(-.006, .006), rnd(-.006, .004), -rnd(.018, .026)))
        tube([p + V((rnd(-.004, .004), -.002, 0)), q, q + V((rnd(-.007, .007), rnd(-.006, .004), -rnd(.022, .038)))], .0028, random.choice(FR), 4, 2)
