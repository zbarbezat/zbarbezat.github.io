"""The felt pennant. With the team logo file at assets/sixers_logo.png it wears that; until then, plain lettering."""
pd = D - .012
SHIFT = -55                                                    # clear of the frame edge on narrower windows
pts = [(1577, 110), (1982, 204), (1577, 321)]
def tri(p, m, d): obj("pennant", [at(u + SHIFT, v, d) for u, v in p], [tuple(range(len(p)))], m)
def felt(name, c): return M(name, c, .97, grain=.3, gscale=380, bump=1.0, bscale=900, spec=.05)
tri(pts, felt("felt_red", "#9a1c22"), pd)
tri([(1580, 135), (1946, 203), (1580, 293)], felt("felt_cream", "#d8cbaa"), pd - .0015)
tri([(1580, 143), (1918, 204), (1580, 282)], felt("felt_black", "#141116"), pd - .003)
tri([(1555, 104), (1579, 108), (1579, 322), (1555, 325)], felt("felt_white", "#cdbf9c"), pd - .004)
for v in (118, 312): ellip(at(1566 + SHIFT, v, pd - .012), .009, .006, .009, BRASS, 16)
LOGO = ROOT + "assets/sixers_logo.png"
if os.path.exists(LOGO):
    im = bpy.data.images.load(LOGO); W_, H_ = im.size
    a = np.empty(W_ * H_ * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(H_, W_, 4)[::-1].copy()
    if a[..., 3].min() > .99:                                        # no transparency: key out the paper around it
        a[..., 3] = (np.abs(a[..., :3] - a[0, 0, :3]).sum(-1) > .12).astype(np.float32)
    ys, xs_ = np.nonzero(a[..., 3] > .1); a = a[ys.min():ys.max() + 1, xs_.min():xs_.max() + 1]
    asp = a.shape[1] / a.shape[0]
    h_ = min(118, 190 / asp); w_ = h_ * asp
    m = image_mat("logo", a[..., :3], .9)
    nt = m.node_tree; t = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
    al = nt.nodes.new("ShaderNodeTexImage")
    ai = bpy.data.images.new("logo_a", a.shape[1], a.shape[0], alpha=True); ai.colorspace_settings.name = "Non-Color"
    px_ = np.ones((*a.shape[:2], 4), np.float32); px_[..., :3] = a[::-1, :, 3:4]; ai.pixels.foreach_set(px_.ravel()); ai.pack(); al.image = ai
    nt.links.new(al.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Alpha"])
    bs = nt.nodes["Principled BSDF"]; bs.inputs["Specular IOR Level"].default_value = .05
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 380
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .8; bp.inputs["Distance"].default_value = .002
    nt.links.new(nz.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], bs.inputs["Normal"])
    u0, v0 = 1680 + SHIFT - w_ / 2, 212 - h_ / 2
    quad([at(u0, v0 + h_, pd - .005), at(u0 + w_, v0 + h_, pd - .005), at(u0 + w_, v0, pd - .005), at(u0, v0, pd - .005)], m, "logo")
else:
    cu = bpy.data.curves.new("p", "FONT"); cu.body, cu.font = "76ERS", bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Futura.ttc")
    cu.size = px(74, pd); cu.offset = cu.size * .022; cu.align_x, cu.align_y = "CENTER", "CENTER"; cu.materials.append(felt("felt_gold", "#c89c48"))
    o = link(bpy.data.objects.new("p", cu)); o.matrix_world = Matrix.Translation(at(1700, 213, pd - .005)) @ Matrix.Rotation(math.pi / 2, 4, "X")
