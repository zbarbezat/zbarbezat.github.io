"""The MacBook (model by timblewee), lid opened, with our own screen."""
mac = load("macbook")
LID = {"Object_4", "Object_5", "Object_6", "Object_7", "Object_8", "Object_9", "Object_12"}
hinge = V((0, .099, .011))
for k, o in mac.items():
    if k in LID: o.data.transform(Matrix.Translation(hinge) @ Matrix.Rotation(math.radians(-93), 4, "X") @ Matrix.Translation(-hinge))
mo = list(mac.values()); mn, mx = bounds(mo)
front = 4.238
body = [o for k, o in mac.items() if k not in LID]
bmn, bmx = bounds(body)
hinge_d = front + (bmx.y - bmn.y) * ((px(218, 4.5)) / (mx.x - mn.x))
s = px(218, hinge_d) / (mx.x - mn.x)
place(mo, Matrix.Translation((xx(912, hinge_d), front, TOP + .001)) @ Matrix.Scale(s, 4) @ Matrix.Translation((-(mn.x + mx.x) / 2, -bmn.y, -mn.z)))
scr_o = mac["Object_7"]; pts = [v.co.copy() for v in scr_o.data.vertices]
ztop = max(p.z for p in pts); zbot = min(p.z for p in pts)
tops = sorted([p for p in pts if p.z > (ztop + zbot) / 2], key=lambda p: p.x); bots = sorted([p for p in pts if p.z <= (ztop + zbot) / 2], key=lambda p: p.x)
right = (tops[1] - tops[0]).normalized(); down = (bots[0] - tops[0]).normalized()
bpy.data.objects.remove(scr_o); del mac["Object_7"]
LOOK_SRC, LOOK_AT = excerpt("concepts/look.js", "(function step(ms){", 13)
sw_, sh_ = (tops[1] - tops[0]).length, (bots[0] - tops[0]).length
sn = right.cross(down).normalized()
if sn.y > 0: sn = -sn
Screen(tops[0] + sn * .001, right, down).editor(sw_, sh_, ["look.js"], TREE[:9], LOOK_SRC, 13, LOOK_AT, side=.15, at_line=5)
# charging cable looping away behind
tube([at(1020, 634, 4.42), at(1045, 626, 4.45), at(1095, 624, 4.47), at(1112, 632, 4.48), at(1080, 636, 4.52), at(1040, 628, 4.57), at(1035, 600, 4.6)], .0045, MATTE, 8)
