"""Walls, baseboards, plank floor and the jute rug."""
def plaster():
    """old lime plaster: warm, faintly mottled, with a few hairline cracks"""
    m = textured("plaster", "clay_plaster", .7, lin("#dccfb6"), bump=.45, stains=.015, value=1.75)
    nt = m.node_tree; L = nt.links.new; b = nt.nodes["Principled BSDF"]
    n = Nodes.__new__(Nodes); n.nt, n.L, n.b = nt, L, b
    n.pos = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    warp = nt.nodes.new("ShaderNodeVectorMath"); warp.operation = "ADD"
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 3.2; nz.inputs["Detail"].default_value = 8; L(n.pos, nz.inputs["Vector"])
    sc_ = nt.nodes.new("ShaderNodeVectorMath"); sc_.operation = "SCALE"; sc_.inputs["Scale"].default_value = .55; L(nz.outputs["Color"], sc_.inputs[0])
    L(n.pos, warp.inputs[0]); L(sc_.outputs[0], warp.inputs[1])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 1.7; L(warp.outputs[0], vo.inputs["Vector"])
    crack = n.math("MULTIPLY", n.ramp(vo.outputs["Distance"], .0, .006, 1, 0), n.ramp(n.noise(2.2, 3), .53, .62))
    col = n.mix(.55, b.inputs["Base Color"].links[0].from_socket, lin("#b09a7c"))       # limewash over it evens the blotches
    L(n.mix(n.math("MULTIPLY", crack, .32), col, lin("#6a553c")), b.inputs["Base Color"])
    under = b.inputs["Normal"].links[0].from_socket
    L(n.bump(n.math("SUBTRACT", n.ramp(n.noise(26, 4), .3, .7), crack), .35, .004, under), b.inputs["Normal"])
    return m
PLASTER = plaster()

WX0, WX1, SILL = 562, 1166, 548                               # window opening in photo px
def wall(x0, x1, z0, z1):
    box(Matrix(), ((x0 + x1) / 2, D + .06, (z0 + z1) / 2), (x1 - x0, .12, z1 - z0), PLASTER, 0)
wall(XL, xx(WX0, D), 0, 2.6); wall(xx(WX1, D), 2.6, 0, 2.6); wall(xx(WX0, D), xx(WX1, D), 0, zz(SILL, D))
box(Matrix(), (XL - .06, 2.9, 1.3), (.12, 3.6, 2.6), PLASTER, 0)
box(Matrix(), (0, 2.9, 2.75), (5.4, 3.6, .1), PLASTER, 0)

# baseboard: a plain board with an ogee cap and a shoe
def baseboard(a, b):
    """from point a to point b on the floor, standing off the wall toward the room"""
    a, b = V(a), V(b); along = (b - a).normalized(); out = V((along.y, -along.x, 0))
    if out.dot(V((0, 3, 0)) - a) < 0: out = -out
    prof = [(0, 0), (.04, 0), (.042, .006), (.036, .016), (.024, .022), (.022, .03), (.022, .132), (.026, .136), (.026, .145), (.02, .155), (.012, .162), (.01, .174), (0, .176)]
    loft([[p + out * t + V((0, 0, z)) for t, z in prof] for p in (a, b)], TRIM_Q, smooth=35)
baseboard((XL, D, 0), (2.6, D, 0)); baseboard((XL, 1.2, 0), (XL, D, 0))

# floor: individual old pine boards running left to right, each its own cut of the scan
boards = [textured("board%d" % i, "wood_floor", .55 + .07 * i, lin(c), rough=.42, bump=.7, stains=.3, value=1.15) for i, c in enumerate(("#5c2f19", "#4a2414", "#66361c", "#522a16"))]
y = 1.2; k = 0
while y < D:
    w = .128
    x = XL - rnd(0, 1.2)
    while x < 2.7:
        ln = rnd(.9, 2.2)
        box(Matrix(), (x + ln / 2, y + w / 2, -.02 + rnd(-.0008, .0008)), (ln - .003, w - .0035, .04), random.choice(boards), .0016)
        x += ln
    y += w
box(Matrix(), (0, 2.9, -.06), (5.4, 3.6, .04), M("gap", "#060302", .9), 0)

# jute rug: rows of braid, each stitch a slightly twisted bead of fibre
JUTE = [M("jute%d" % i, c, .95, grain=.35, gscale=260, bump=1.0, bscale=900, spec=.15) for i, c in enumerate(("#94704a", "#7e5e3a", "#a48256", "#6e4e2e"))]
def stitch(m):
    o = ellip(V(), 1, 1, 1, m, 8); me = o.data; sc.collection.objects.unlink(o); bpy.data.objects.remove(o); return me
STITCH = [stitch(m) for m in JUTE]
rx0, rx1, ry0, ry1 = xx(192, 3.99), xx(1945, 3.99), 2.6, 3.985
box(Matrix(), ((rx0 + rx1) / 2, (ry0 + ry1) / 2, .004), (rx1 - rx0, ry1 - ry0, .008), M("jute_base", "#5a4026", .95), .002)
ry = 3.36; row = 0
while ry < ry1 - .006:
    x = rx0 + (row % 2) * .011
    while x < rx1:
        o = link(bpy.data.objects.new("st", random.choice(STITCH)))
        o.location = (x, ry + rnd(-.0015, .0015), .009 + rnd(-.001, .001))
        o.scale = (.0145 * rnd(.9, 1.1), .0075, .0062 * rnd(.85, 1.15)); o.rotation_euler = (0, 0, (.5 if row % 2 else -.5) + rnd(-.1, .1))
        x += .0225
    ry += .0125; row += 1
