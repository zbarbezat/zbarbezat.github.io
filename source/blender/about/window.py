"""The tall front window, its sill, and two sheer linen curtains."""
TRIM_ = old_paint("parlor_trim", "#a89370", chips=.55, cracks=.55)
CASE = beads((.05, .2, .026), (.26, .32, .016), (.38, .55, .022), (.6, .66, .016), (.74, .95, .03), base=.012)
moulding(762, 934, -200, 590, D - .03, CASE, TRIM_)
moulding(1310, 1488, -200, 590, D - .03, [(1 - t, p) for t, p in CASE][::-1], TRIM_)
a, b = at(722, 615, D), at(1498, 589, D)
prof = [(.01, 0), (-.06, 0), (-.074, (b.z - a.z) * .2), (-.08, (b.z - a.z) * .5), (-.074, (b.z - a.z) * .8), (-.06, b.z - a.z), (.01, b.z - a.z)]
loft([[V((x, D + y, a.z + z)) for y, z in prof] for x in (a.x, b.x)], TRIM_, smooth=45)
moulding(750, 1470, 615, 642, D - .012, [(0, .014), (.18, .03), (.4, .022), (.85, .03), (1, .036)], TRIM_, "h")
def sash(u0, u1, v0, v1, d, top, bottom, mullion):
    stick = [(0, .018), (.14, .03), (.72, .03), (.84, .022), (1, .01)]
    moulding(u0, u0 + 20, v0, v1, d, stick, TRIM_)
    moulding(u1 - 20, u1, v0, v1, d, [(1 - t, p) for t, p in stick][::-1], TRIM_)
    moulding(u0 + 20, u1 - 20, v0, v0 + top, d, [(0, .012), (.25, .028), (1, .03)], TRIM_, "h")
    moulding(u0 + 20, u1 - 20, v1 - bottom, v1, d, [(0, .032), (.75, .03), (1, .014)], TRIM_, "h")
    if mullion:
        um = (u0 + u1) / 2
        moulding(um - 5, um + 5, v0 + top, v1 - bottom, d - .004, [(0, .004), (.3, .018), (.7, .018), (1, .004)], TRIM_)
sash(922, 1320, -200, 214, D + .04, 20, 18, True)
sash(922, 1320, 196, 590, D + .012, 22, 26, False)
pbox(1108, 1124, 196, 204, D - .02, .02, BRASS, .003)

n = Nodes("parlor_pane")
out_ = next(x for x in n.nt.nodes if x.type == "OUTPUT_MATERIAL")
tr = n.nt.nodes.new("ShaderNodeBsdfTransparent"); gl_ = n.nt.nodes.new("ShaderNodeBsdfGlossy"); gl_.inputs["Roughness"].default_value = .03
mx = n.nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .025; n.L(tr.outputs[0], mx.inputs[1]); n.L(gl_.outputs[0], mx.inputs[2]); n.L(mx.outputs[0], out_.inputs["Surface"])
quad([at(930, 590, D + .065), at(1312, 590, D + .065), at(1312, -200, D + .065), at(930, -200, D + .065)], n.m, "pane")

# sheer linen: a loose weave you can see through, hanging in soft folds
def sheer():
    n = Nodes("sheer")
    sep = n.nt.nodes.new("ShaderNodeSeparateXYZ"); n.L(n.pos, sep.inputs[0])
    def threads(src, f):
        t = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", src, f)), .5))
        return n.ramp(t, .1, .42, 1, 0)
    weave = n.math("MAXIMUM", threads(sep.outputs["X"], 75), threads(sep.outputs["Z"], 75))
    slub = n.ramp(n.noise(1, 3, (160, 160, 6)), .5, .68)
    n.set("Base Color", n.mix(slub, lin("#b49c74"), lin("#d6c29a"))); n.set("Roughness", .9)
    n.set("Alpha", n.math("MINIMUM", n.math("ADD", n.math("ADD", n.math("MULTIPLY", weave, .25), .3), n.math("MULTIPLY", slub, .3)), 1))
    b = n.b; b.inputs["Emission Color"].default_value = (*lin("#a07a48"), 1); b.inputs["Emission Strength"].default_value = .02
    return n.m
SHEER = sheer()
def curtain(u0, u1, v1, seed):
    nx, nz = 180, 60
    top, bot = zz(-220, D - .07), zz(v1, D - .07)
    vs, fs = [], []
    for j in range(nz + 1):
        t = j / nz; z = top + (bot - top) * t
        for i in range(nx + 1):
            s = i / nx
            gather = 1 - .1 * math.sin(math.pi * t) 
            x = xx(u0 + (u1 - u0) * (.5 + (s - .5) * gather), D - .07)
            x += .012 * mnoise.noise(Vector((s * 3 + seed, t * 2.2, 0)))
            y = D - .07 + .035 * math.sin(s * math.pi * 9 + 2.5 * mnoise.noise(Vector((s * 4, t * 1.4, seed)))) * (.5 + .5 * t)
            y += .012 * math.sin(s * math.pi * 23 + seed) * t
            vs.append((x, y, z + (.006 * mnoise.noise(Vector((s * 20, seed, 0))) if j == nz else 0)))
    for j in range(nz):
        for i in range(nx):
            a = j * (nx + 1) + i
            fs.append((a, a + 1, a + nx + 2, a + nx + 1))
    o = finish(obj("curtain", vs, fs, SHEER), 80)
    for dz in (.0, .035):                                               # hem
        tube([Vector(vs[(nz) * (nx + 1) + i]) + V((0, -.002, dz)) for i in range(0, nx + 1, 3)], .0016, M("hem", "#c2ae8a", .9), 0, 2)
curtain(788, 942, 622, 1.3)
curtain(1302, 1462, 618, 7.7)
tube([at(740, -40, D - .07), at(1500, -40, D - .07)], .012, BRASS, 0)
