"""A cutaway steel-string resting on a folding stand back in the hall, barely lit."""
gd = 4.9
# the guitar: "Acoustic Guitar - steel string" by Glowbox 3D (CC BY 4.0), maker's name painted out
def clean_skin(o, mid):
    """rasterise the front faces into UV space, knowing where on the guitar every pixel sits"""
    me = o.data; me.calc_loop_triangles()
    img = next(n for n in me.materials[0].node_tree.nodes if n.type == "TEX_IMAGE" and "baseColor" in n.image.filepath + n.image.name).image
    W_, H_ = img.size
    px_ = np.empty(W_ * H_ * 4, np.float32); img.pixels.foreach_get(px_); px_ = px_.reshape(H_, W_, 4)
    uv = me.uv_layers.active.data
    hole, name = np.zeros((H_, W_), bool), np.zeros((H_, W_), bool)
    for t in me.loop_triangles:
        if abs(t.normal.y) < .5: continue          # the soundhole shows the inside of the back, which faces away
        P = np.array([me.vertices[k].co - mid for k in t.vertices])
        lo, hi = P.min(0), P.max(0)
        near_hole = lo[0] < .55 and hi[0] > -.55 and lo[2] < -.95 and hi[2] > -2.1
        near_name = t.normal.y < 0 and lo[0] < .3 and hi[0] > -.3 and hi[2] > 3.4
        if not (near_hole or near_name): continue
        T = np.array([uv[l].uv for l in t.loops]) * (W_, H_)
        x0, y0 = np.floor(T.min(0)).astype(int) - 1; x1, y1 = np.ceil(T.max(0)).astype(int) + 2
        yy, xx_ = np.mgrid[y0:y1, x0:x1]
        d = (T[1, 1] - T[2, 1]) * (T[0, 0] - T[2, 0]) + (T[2, 0] - T[1, 0]) * (T[0, 1] - T[2, 1])
        if abs(d) < 1e-9: continue
        w0 = ((T[1, 1] - T[2, 1]) * (xx_ + .5 - T[2, 0]) + (T[2, 0] - T[1, 0]) * (yy + .5 - T[2, 1])) / d
        w1 = ((T[2, 1] - T[0, 1]) * (xx_ + .5 - T[2, 0]) + (T[0, 0] - T[2, 0]) * (yy + .5 - T[2, 1])) / d
        w2 = 1 - w0 - w1
        inn = (w0 > -.02) & (w1 > -.02) & (w2 > -.02)
        X = w0 * P[0, 0] + w1 * P[1, 0] + w2 * P[2, 0]; Z = w0 * P[0, 2] + w1 * P[1, 2] + w2 * P[2, 2]
        hole[yy[inn & (X * X + (Z + 1.53) ** 2 < .47 ** 2)] % H_, xx_[inn & (X * X + (Z + 1.53) ** 2 < .47 ** 2)] % W_] = True
        m = inn & (np.abs(X) < .27) & (Z > 3.45) & (Z < 4.5)
        name[yy[m] % H_, xx_[m] % W_] = True
    rgb = px_[..., :3]
    if name.any():
        lum = rgb @ np.array((.21, .72, .07), np.float32)
        wood = np.median(rgb[name], axis=0)
        gold = name & (lum > np.median(lum[name]) + .05)
        for _ in range(3): gold |= name & (np.roll(gold, 1, 0) | np.roll(gold, -1, 0) | np.roll(gold, 1, 1) | np.roll(gold, -1, 1))
        rgb[gold] = wood
    rgb[hole] *= .08
    img.pixels.foreach_set(px_.ravel()); img.pack()
    print("GUITAR painted: hole", int(hole.sum()), "name", int(name.sum()))

if os.path.exists(GEAR + "acoustic/scene.gltf"):
    g = list(load("acoustic").values())
    mn, mx = bounds(g)
    for o in g: clean_skin(o, (mn + mx) / 2)
    s_ = px(452, gd) / (mx.z - mn.z)
    place(g, Matrix.Translation((xx(220, gd), gd + .03, zz(802, gd))) @ Matrix.Rotation(math.radians(3), 4, "Y")
             @ Matrix.Scale(s_, 4) @ Matrix.Translation((-(mn.x + mx.x) / 2, -(mn.y + mx.y) / 2, -mn.z)))
    dim(g, .8, .55)
STAND = M("stand", "#0c0c0e", .4, .7)
j = at(220, 790, gd + .06)
for u, v, d_ in ((128, 874, gd - .1), (318, 870, gd - .1), (230, 852, gd + .2)):
    tube([j, V((xx(u, d_), d_, .01))], .009, STAND, 0)
tube([j, at(222, 530, gd + .12)], .009, STAND, 0)
tube([at(208, 524, gd - .03), at(212, 540, gd + .11), at(258, 540, gd + .11), at(264, 532, gd - .03)], .008, STAND, 0)
for u in (170, 270): tube([at(220, 806, gd + .06), at(u, 808, gd - .03)], .009, STAND, 0)
