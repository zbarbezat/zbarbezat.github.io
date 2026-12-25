"""The turntable: walnut plinth, a record on the platter, the arm, and its smoked lid standing open."""
tt = 4.66
TP = timber("plinth", "#45200c", .2, "x", 2.0, coat=.5)
base_z = top_z
cx = (xx(1580, tt - .2) + xx(1900, tt - .2)) / 2
W2 = xx(1900, tt - .2) - xx(1580, tt - .2)
def Tt(z=0.0): return Matrix.Translation((cx, 4.64, z))
slab(Tt(base_z), W2 - .06, .32, .025, .012, BLKS, .004)
slab(Tt(base_z + .025), W2, .36, .066, .012, TP, .005)
for sx in (-1, 1): box(Matrix(), (cx + sx * (W2 / 2 - .012), 4.64, base_z + .058), (.022, .362, .066), BLKS, .003)
deck = base_z + .091
pc = V((cx - W2 * .1, 4.63, deck))
R_ = .148
lathe(Matrix.Translation(pc), [(R_ + .004, 0), (R_ + .004, .012), (R_, .014), (0, .014)], ALUM, 96)
def vinyl():
    n = Nodes("vinyl")
    sep = n.nt.nodes.new("ShaderNodeSeparateXYZ"); n.L(n.pos, sep.inputs[0])
    dx = n.math("SUBTRACT", sep.outputs["X"], pc.x); dy = n.math("SUBTRACT", sep.outputs["Y"], pc.y)
    r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", dy, dy)))
    groove = n.math("SINE", n.math("MULTIPLY", r, 1900))
    n.set("Base Color", lin("#060606")); n.set("Roughness", n.ramp(groove, -1, 1, .14, .34))
    n.set("Normal", n.bump(groove, .35, .0006))
    return n.m
cyl(Matrix(), pc + V((0, 0, .018)), R_ - .002, .004, vinyl(), 128)
def label_tex():
    n = 256
    y, x = np.mgrid[0:n, 0:n]
    img = np.zeros((n, n, 3), np.float32) + rgbf("#a83c20")
    r = np.hypot(x - 128, y - 128)
    img = mixc(img, rgbf("#e0c48a"), ((np.abs(r - 104) < 3)) * .8)
    img = mixc(img, rgbf("#2a1008"), ((y > 58) & (y < 74) & (np.abs(x - 128) < 56)) * .8)
    img = mixc(img, rgbf("#e0c48a"), ((y > 170) & (y < 180) & (np.abs(x - 128) < 40)) * .7)
    return img
LR = .05
ring = [pc + V((LR * math.cos(a), LR * math.sin(a), .0203)) for a in [i / 64 * 2 * math.pi for i in range(64)]]
o = obj("label", ring, [tuple(range(64))], image_mat("label", label_tex(), .5))
lay = o.data.uv_layers.new()
for li, loop in enumerate(o.data.loops):
    a = loop.vertex_index / 64 * 2 * math.pi
    lay.data[li].uv = (.5 + .5 * math.cos(a), .5 + .5 * math.sin(a))
cyl(Matrix(), pc + V((0, 0, .03)), .0035, .022, ALUM, 16)
def photo(p): return (1024 + p.x * F / p.y, V0 + (H - p.z) * F / p.y)
lc = photo(pc + V((0, 0, .0203)))
print("RECORD [%.4f,%.4f,%.4f,%.4f]" % (lc[0] / 2048, lc[1] / 1152, (photo(pc + V((LR, 0, .0203)))[0] - lc[0]) / 2048, abs(photo(pc + V((0, LR, .0203)))[1] - lc[1]) / 1152))
# arm
piv = pc + V((R_ + .06, .07, 0))
lathe(Matrix.Translation(piv), [(.032, 0), (.032, .012), (.016, .018), (.012, .05)], BLKS, 32)
j = piv + V((0, 0, .055))
head = pc + V((R_ * .62, -.045, .032))
tube([j + V((.035, .025, 0)), j, j.lerp(head, .8) + V((0, 0, .004)), head], .0045, ALUM, 6)
cyl(Matrix(), j + V((.042, .03, 0)), .018, .035, BLKS, 24, .003, "x")
cyl(Matrix(), j, .013, .028, BLKS, 20)
box(frame(head, rz=.55), (-.012, 0, -.006), (.03, .018, .012), BLKS, .003)
box(frame(head, rz=.55), (-.022, 0, -.013), (.012, .014, .008), M("stylus", "#a8301c", .4), .002)
for k, (dx, dy) in enumerate(((.17, -.11), (.175, -.03))): cyl(Matrix(), pc + V((dx, dy, .005)), .011 - k * .004, .012, ALUM, 24)
cyl(Matrix(), V((cx + W2 * .36, 4.64 - .183, base_z + .058)), .013, .014, ALUM, 24, .002, "y")
# the lid: smoked acrylic, hinged at the back, standing nearly upright
def smoke():
    n = Nodes("acrylic")
    out_ = next(x for x in n.nt.nodes if x.type == "OUTPUT_MATERIAL")
    tr = n.nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (*lin("#b4a48c"), 1)
    gl_ = n.nt.nodes.new("ShaderNodeBsdfGlossy"); gl_.inputs["Roughness"].default_value = .06
    mx = n.nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .05
    n.L(tr.outputs[0], mx.inputs[1]); n.L(gl_.outputs[0], mx.inputs[2]); n.L(mx.outputs[0], out_.inputs["Surface"])
    return n.m
SMK = smoke()
EDGE = M("acrylic_edge", "#4a3a28", .12, .3)
hinge = V((cx, 4.82, deck + .005))
LT = Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(-96), 4, "X")     # lid flat is -y from the hinge; swing it up
lw, ldp_, lh = W2 - .02, .34, .07
def P(x, y, z): return LT @ V((x, -y, z))
faces = [[(-lw / 2, 0, lh), (lw / 2, 0, lh), (lw / 2, ldp_, lh), (-lw / 2, ldp_, lh)],
         [(-lw / 2, ldp_, 0), (lw / 2, ldp_, 0), (lw / 2, ldp_, lh), (-lw / 2, ldp_, lh)],
         [(-lw / 2, 0, 0), (lw / 2, 0, 0), (lw / 2, 0, lh), (-lw / 2, 0, lh)],
         [(-lw / 2, 0, 0), (-lw / 2, ldp_, 0), (-lw / 2, ldp_, lh), (-lw / 2, 0, lh)],
         [(lw / 2, 0, 0), (lw / 2, ldp_, 0), (lw / 2, ldp_, lh), (lw / 2, 0, lh)]]
for f in faces:
    obj("lid", [P(*p) for p in f], [(0, 1, 2, 3)], SMK)
    for a, b in zip(f, f[1:] + f[:1]): tube([P(*a), P(*b)], .0022, EDGE, 0, 2)
for sx in (-.3, .3): box(Matrix(), (cx + sx * lw / 1.2, 4.815, deck + .012), (.035, .02, .03), BLKS, .003)
