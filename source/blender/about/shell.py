"""Walls, the jamb into the dim hall on the left, baseboards and the plank floor."""
def plaster(name, tint, mix_):
    m = textured(name, "clay_plaster", .7, lin("#dccfb6"), bump=.5, stains=.02, value=1.7)
    nt = m.node_tree; L = nt.links.new; b = nt.nodes["Principled BSDF"]
    n = Nodes.__new__(Nodes); n.nt, n.L, n.b = nt, L, b
    n.pos = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    L(n.mix(mix_, b.inputs["Base Color"].links[0].from_socket, lin(tint)), b.inputs["Base Color"])
    return m
PLASTER = plaster("parlor_plaster", "#a89274", .55)
DIM = plaster("hall_plaster", "#4c3f32", .6)
WX0, WX1, SILL = 915, 1328, 590
def wall(u0, u1, z0, z1, m=PLASTER, d=D):
    x0, x1 = xx(u0, d), xx(u1, d)
    box(Matrix(), ((x0 + x1) / 2, d + .06, (z0 + z1) / 2), (x1 - x0, .12, z1 - z0), m, 0)
wall(478, WX0, 0, 2.8); wall(WX1, 2300, 0, 2.8); wall(WX0, WX1, 0, zz(SILL, D))
wall(-300, 520, 0, 2.8, DIM, D + .75)                                   # the hall beyond
box(Matrix(), (xx(478, D) - .03, D + .4, 1.4), (.06, .8, 2.8), DIM, 0)  # its return
JAMB = old_paint("jamb", "#8a7658", chips=.35, cracks=.4)
moulding(466, 508, -200, 930, D - .03, beads((.1, .3, .022), (.45, .7, .014), (.78, .95, .026), base=.01), JAMB)
pbox(2, 40, -200, 560, D + .7, .05, DIM, .01)                           # a door frame deep in the hall
BASE = old_paint("base_paint", "#a9946f", chips=.45, cracks=.4)
def baseboard(u0, u1, d):
    z0 = 0
    prof = [(0, 0), (.042, 0), (.044, .008), (.034, .02), (.022, .03), (.022, .128), (.027, .134), (.027, .146), (.018, .158), (.012, .172), (0, .176)]
    loft([[V((x, d - t, z)) for t, z in prof] for x in (xx(u0, d), xx(u1, d))], BASE, smooth=35)
baseboard(500, 2300, D); baseboard(-300, 520, D + .75)
# narrow old boards running away from the window
boards = [textured("pboard%d" % i, "wood_floor", .6 + .08 * i, lin(c), rough=.4, bump=.7, stains=.3, value=1.1) for i, c in enumerate(("#4a2614", "#3c1e10", "#542c18", "#43220f"))]
x = -3.0
while x < 3.0:
    w = .082
    y = 1.0 - rnd(0, 1.5)
    while y < D + .7:
        ln = rnd(.8, 2.0)
        box(Matrix(), (x + w / 2, y + ln / 2, -.02 + rnd(-.0007, .0007)), (w - .0028, ln - .0025, .04), random.choice(boards), .0014)
        y += ln
    x += w
box(Matrix(), (0, 3.3, -.06), (6.4, 5.6, .04), M("gap", "#060302", .9), 0)
