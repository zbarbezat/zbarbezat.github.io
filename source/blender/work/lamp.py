"""The bronze dome lamp on its jointed brass arm and walnut foot."""
ldp = 4.22
BRONZE = M("bronze", "#2a2016", .34, .75, grain=.12, gscale=50, wear=("#4a361e", .2), wscale=20)
base = V((xx(514, ldp), ldp, TOP))
r_b = px(57, ldp)
lathe(Matrix.Translation(base), [(r_b - .006, 0), (r_b, .007), (r_b, .04), (r_b - .004, .049), (r_b - .016, .054), (.0, .055)], timber("lampfoot", "#70420e", .28, "x", 2.0, coat=.15), 72)
stem = lambda v: V((xx(494, ldp), ldp, zz(v, ldp)))
def seg(a, b, r, m): tube([a, b], r, m, 0)
seg(V((xx(494, ldp), ldp, TOP + .05)), stem(596), .0135, BRASS)
seg(stem(596), stem(556), .0115, BLKS)
seg(stem(556), stem(540), .0125, BRASS)
for v in (596, 556): cyl(Matrix(), stem(v), .0155, .006, BRASS, 28)
elbow = stem(537)
cyl(Matrix(), elbow, .019, .03, BRASS, 32, axis="y"); cyl(Matrix(), elbow + V((0, -.019, 0)), .007, .006, BRONZE, 16, axis="y")
top = at(603, 388, ldp + .02)
seg(elbow, top, .0088, BRASS)

# the shade, built level then tipped a little toward the room so we see into it
SC = at(608, 441, ldp - .03)
rr = px(121, ldp - .03)
before = set(sc.collection.objects)
def dome(profile, m, seg_=96): return lathe(Matrix.Translation(SC), profile, m, seg_, False)
dome([(rr * .985, -.002), (rr, .002), (rr * .995, .009), (rr * .95, .022), (rr * .84, .039), (rr * .66, .057), (rr * .44, .070), (rr * .22, .078), (0, .080)], BRONZE)
dome([(rr * .985, -.002), (rr * .955, -.001), (rr * .94, .006)], BRASS)
def lit(name, hx, s):
    m = M(name, "#000000", .5, spec=0); b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*lin(hx), 1); b.inputs["Emission Strength"].default_value = s
    return m
dome([(rr * .94, .006), (rr * .82, .016)], lit("lin_out", "#ffb65e", 2.6))
dome([(rr * .82, .016), (rr * .55, .024)], lit("lin_mid", "#ffd08a", 4.0))
dome([(rr * .55, .024), (rr * .2, .028), (0, .029)], lit("lin_in", "#fff0d0", 8.0))
# brass cap with its little button and the loop wire
lathe(Matrix.Translation(SC + V((0, 0, .076))), [(.031, 0), (.031, .006), (.026, .008), (.026, .04), (.022, .044), (.008, .046), (.006, .056), (0, .058)], BRASS, 40)
c0 = SC + V((0, 0, .078))
for s in (-1, 1):
    tube([c0 + V((s * .026, 0, .03)), c0 + V((s * .058, 0, .032)), c0 + V((s * .078, 0, .004))], .0036, BRASS, 8)
head = [o for o in sc.collection.objects if o not in before]
tip = Matrix.Translation(SC) @ Matrix.Rotation(math.radians(-14.5), 4, "X") @ Matrix.Translation(-SC)
bpy.context.view_layer.update()
for o in head: o.matrix_world = tip @ o.matrix_world

L_ = bpy.data.lights.new("lamp", "AREA"); L_.shape, L_.size, L_.energy, L_.color = "DISK", rr * 1.5, 16, (1.0, .64, .32)
o = link(bpy.data.objects.new("lamp", L_)); o.location = SC + V((0, 0, -.02)); o.visible_camera = False
point(SC + V((0, .02, -.05)), 8, (1.0, .66, .36), .06)
