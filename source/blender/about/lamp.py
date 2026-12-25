"""The floor lamp with its linen drum shade."""
ld = 4.66
def linen():
    n = Nodes("shade_linen")
    sep = n.nt.nodes.new("ShaderNodeSeparateXYZ"); n.L(n.pos, sep.inputs[0])
    weave = n.math("MULTIPLY", n.noise(1, 3, (420, 420, 14)), n.noise(1, 3, (14, 14, 420)))
    height = n.ramp(sep.outputs["Z"], zz(345, ld), zz(178, ld), 0, 1)
    col = n.mix(n.ramp(weave, .18, .34), lin("#94622a"), lin("#eec484"))
    n.set("Base Color", col); n.set("Roughness", .9)
    n.L(col, n.b.inputs["Emission Color"])
    n.set("Emission Strength", n.ramp(height, 0, 1, 1.35, .5))
    return n.m
SH = linen()
c = V((xx(728, ld), ld, 0))
rb, rt = px(123, ld), px(105, ld)
z0, z1 = zz(345, ld), zz(178, ld)
lathe(Matrix.Translation(c), [(rb, z0), (rt, z1)], SH, 96, False)
lathe(Matrix.Translation(c), [(rb - .004, z0 + .002), (rt - .004, z1 - .002)], M("shade_inside", "#e8d0a0", .8, emit=1.6), 96, False)
for r, z in ((rb, z0), (rt, z1)):
    tube([c + V((r * math.cos(a), r * math.sin(a), z)) for a in [i / 72 * 2 * math.pi for i in range(73)]], .0045, M("trim_tape", "#9a7a50", .7), 0, 3)
ellip(c + V((0, 0, z0 + .12)), .035, .035, .05, M("globe", "#fff0d0", .5, emit=12))
POLE = M("bronze_pole", "#3a2412", .32, .8, grain=.15)
lathe(Matrix.Translation(c), [(.015, .02), (.015, zz(372, ld)), (.02, zz(370, ld)), (.02, zz(362, ld)), (.008, zz(358, ld)), (.008, z0 + .09)], POLE, 24)
lathe(Matrix.Translation(c), [(.15, 0), (.15, .018), (.05, .03), (.018, .05)], POLE, 48)
cyl(Matrix(), c + V((0, 0, zz(354, ld))), .017, .03, BRASS, 20)
tube([c + V((-.012, -.01, zz(352, ld))), c + V((-.045, -.02, zz(358, ld)))], .002, BRASS, 0)
point(c + V((0, 0, z0 + .1)), 24, (1.0, .58, .24), .07)
def spot(loc, aim, energy, angle, color=(1.0, .64, .32)):
    L = bpy.data.lights.new("s", "SPOT"); L.energy, L.color, L.spot_size, L.spot_blend, L.shadow_soft_size = energy, color, angle, .8, .08
    o = link(bpy.data.objects.new("s", L)); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
spot(c + V((0, 0, z0 + .05)), c, 45, math.radians(125))
spot(c + V((0, 0, z1 - .06)), c + V((0, 0, 3)), 30, math.radians(110))
