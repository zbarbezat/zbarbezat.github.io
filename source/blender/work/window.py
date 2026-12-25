"""The double-hung window: fluted casing, two sashes, lock, stool and apron, all under old paint."""
CASE = beads((.05, .19, .026), (.24, .29, .017), (.34, .5, .022), (.54, .59, .016), (.66, .72, .019), (.8, .95, .03), base=.012)
moulding(441, 560, -200, 548, D - .03, CASE, TRIM)
moulding(1168, 1289, -200, 548, D - .03, [(1 - t, p) for t, p in CASE][::-1], TRIM)
moulding(556, 566, -200, 548, D - .02, [(0, .02), (.3, .034), (.7, .034), (1, .02)], TRIM)        # inner stop beads
moulding(1162, 1172, -200, 548, D - .02, [(0, .02), (.3, .034), (.7, .034), (1, .02)], TRIM)
# stool: a thick board with a rounded nose, then the apron moulded under it
a, b = at(428, 566, D), at(1270, 545, D)
prof = [(.01, 0), (-.03, 0), (-.042, (b.z - a.z) * .18), (-.048, (b.z - a.z) * .5), (-.042, (b.z - a.z) * .82), (-.03, b.z - a.z), (.01, b.z - a.z)]
loft([[V((x, D + y, a.z + z)) for y, z in prof] for x in (a.x, b.x)], TRIM, smooth=45)
moulding(446, 1252, 565, 614, D - .012, [(0, .012), (.1, .03), (.22, .02), (.3, .034), (.86, .034), (.93, .046), (1, .04)], TRIM, "h")

def sash(u0, u1, v0, v1, d, stile=35, top=22, bottom=44, mullion=True):
    stick = [(0, .02), (.12, .034), (.72, .034), (.82, .024), (1, .012)]                        # bevel toward the glass
    moulding(u0, u0 + stile, v0, v1, d, stick, TRIM)
    moulding(u1 - stile, u1, v0, v1, d, [(1 - t, p) for t, p in stick][::-1], TRIM)
    moulding(u0 + stile, u1 - stile, v0, v0 + top, d, [(0, .012), (.2, .03), (1, .034)], TRIM, "h")
    moulding(u0 + stile, u1 - stile, v1 - bottom, v1, d, [(0, .036), (.8, .034), (1, .016)], TRIM, "h")
    if mullion:
        um = (u0 + u1) / 2
        moulding(um - 8, um + 8, v0 + top, v1 - bottom, d - .004, [(0, .006), (.3, .024), (.5, .027), (.7, .024), (1, .006)], TRIM)
sash(565, 1163, -240, 164, D + .03, bottom=24)          # upper sash, set back
sash(565, 1163, 141, 546, D + .005, top=22, bottom=48)  # lower sash, in front, its top rail meeting the other
# sash lock and two lifts
lock = at(837, 138, D - .028)
slab(Matrix.Translation(lock + V((0, 0, -.006))), .06, .022, .01, .004, BRASS)
cyl(Matrix(), lock + V((0, 0, .008)), .011, .012, BRASS, 20)
tube([lock + V((0, 0, .012)), lock + V((.034, -.004, .013))], .004, BRASS, 0)
for u in (700, 1025):
    p = at(u, 528, D - .03)
    box(Matrix(), p, (.05, .012, .012), BRASS, .004)

# glass: nearly invisible, a breath of reflection, and dust
n = Nodes("pane")
out_ = next(x for x in n.nt.nodes if x.type == "OUTPUT_MATERIAL")
tr = n.nt.nodes.new("ShaderNodeBsdfTransparent"); gl_ = n.nt.nodes.new("ShaderNodeBsdfGlossy"); gl_.inputs["Roughness"].default_value = .05
haze = n.nt.nodes.new("ShaderNodeEmission"); haze.inputs["Color"].default_value = (.5, .4, .3, 1)
vo = n.nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 90; n.L(n.pos, vo.inputs["Vector"])
speck = n.math("MULTIPLY", n.ramp(vo.outputs["Distance"], .03, .09, 1, 0), n.ramp(n.noise(9, 3), .55, .7))
n.L(n.math("ADD", n.math("MULTIPLY", speck, .09), .0015), haze.inputs["Strength"])
mx = n.nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .02; n.L(tr.outputs[0], mx.inputs[1]); n.L(gl_.outputs[0], mx.inputs[2])
add = n.nt.nodes.new("ShaderNodeAddShader"); n.L(mx.outputs[0], add.inputs[0]); n.L(haze.outputs[0], add.inputs[1]); n.L(add.outputs[0], out_.inputs["Surface"])
quad([at(566, 546, D + .055), at(1162, 546, D + .055), at(1162, -200, D + .055), at(566, -200, D + .055)], n.m, "pane")
