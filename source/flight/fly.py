"""One camera from the sidewalk, through a window, to a room's view. ROOM=about (default), work, music or contact.
  blender -b --disable-autoexec -P flight/previz.py -- OUTDIR WIDTH SAMPLES [frames "0,20,71"]"""
import bpy, bmesh, json, math, os, sys
from mathutils import Vector, Matrix
R = "/Users/zak/src/site-redesign/"
args = sys.argv[sys.argv.index("--") + 1:]
OUT, WIDTH, SAMPLES = args[0], int(args[1]), int(args[2])
bpy.ops.wm.open_mainfile(filepath=R + "flight/block.blend")
sc = bpy.context.scene
ROOM = os.environ.get("ROOM", "about")
#        opening, eye height, window wall, horizon row, exposure, focus, f-stop, side walls, ceiling, lamp boost
K = {"about": ("gC", 1.32, 4.95, 300, 1.0, 4.3, 3.5, (-2.75, 2.75), 2.55, 11),
     "work":  ("C1", 1.758, 4.62, 110, .75, 4.2, 4.0, (-2.01, 2.75), 2.595, 3.5),
     "music": ("cellar", 1.25, 5.0, 330, .25, 3.9, 1.7, (-1.81, 2.35), 2.2, 1.25),
     "contact": ("dC", .95, 4.28, 500, 0.0, 3.9, 4.0, (-.95, 1.083), 2.45, 2)}[ROOM]
OPENING, EYE, DEEP, ROW, EXPO, FOCUS, FSTOP, XS, CEIL, LAMPS = K
a, b, c = [Vector(p) for p in json.loads(sc["openings"])[OPENING]]
CELLAR = json.loads(sc["openings"])["cellar"]
for m_ in bpy.data.materials:                                # the basement is dim: its window says so from the street
    if m_.name.startswith("base_C") and m_.use_nodes:
        for n_ in m_.node_tree.nodes:
            if n_.type == "BSDF_PRINCIPLED": n_.inputs["Emission Strength"].default_value *= .22
            if n_.type == "EMISSION": n_.inputs["Strength"].default_value *= .22
ax = (b - a).normalized(); out = ax.cross(Vector((0, 0, 1))).normalized(); ctr = (b + c) / 2
half_w = (b - a).length / 2
# clear the opening: the painted interior and the window cat go, the lower sash will slide up
sash = []
half_h = (c - a).length / 2
grille, hopper, blind = [], [], []
if ROOM == "music":
    for o in list(sc.collection.all_objects):
        if o.type not in ("MESH", "CURVE"): continue
        pts = [o.matrix_world @ Vector(p) for p in o.bound_box]
        m = sum(pts, Vector()) / 8 - ctr
        s, z, d = m.dot(ax), m.z, m.dot(out)
        if abs(s) > half_w + .01 or abs(z) > half_h + .01 or not -.3 < d < .03: continue
        if o.name.startswith("inside"): blind.append(o)
        elif o.name.startswith("tube"): grille.append(o)
        elif o.name.startswith(("box", "pane")) and d < -.04: hopper.append(o)
    print("CELLAR", len(grille), len(hopper), len(blind))
# a string of coloured lights in the cellar window, hung on its blind
v0_, v1_, v2_ = [Vector(p_) for p_ in CELLAR]
W_, H_ = (v1_ - v0_).length, v2_.z - v0_.z; mid_ = (v1_ + v2_) / 2; far_ = -.12
for o in sc.collection.all_objects:
    if o.name.startswith("inside") and o.type == "MESH":
        q_ = sum((o.matrix_world @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices) - mid_
        if abs(q_.dot(ax)) < W_ / 2 and abs(q_.z) < H_ / 2: far_ = q_.dot(out); print("BLIND at", round(far_, 3))
DOTS = [(1.0, .05, .03), (.05, .8, .25), (.06, .22, 1.0), (1.0, .4, .03), (1.0, .07, .3), (1.0, .7, .3)]
line_ = []
for k in range(23):
    u_ = k / 22; line_.append(v0_ + ax * (.03 + u_ * (W_ - .06)) + Vector((0, 0, H_ - .15 - .07 * abs(math.sin(u_ * math.pi * 3)))) + out * (far_ + .02))
cu = bpy.data.curves.new("string", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = .0035; sp = cu.splines.new("POLY"); sp.points.add(22)
for pt_, c_ in zip(sp.points, line_): pt_.co = (*c_, 1)
km = bpy.data.materials.new("flex"); km.use_nodes = True; km.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.01, .02, .012, 1); cu.materials.append(km)
string_ = [bpy.data.objects.new("string", cu)]
for k in range(11):
    m_ = bpy.data.materials.new("fairy"); m_.use_nodes = True; b_ = m_.node_tree.nodes["Principled BSDF"]
    b_.inputs["Emission Color"].default_value = (*DOTS[(k * 5) % 6], 1); b_.inputs["Emission Strength"].default_value = 1.5
    me = bpy.data.meshes.new("fairy"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=.016); bm.to_mesh(me); bm.free(); me.materials.append(m_)
    o = bpy.data.objects.new("fairy", me); o.location = line_[k * 2 + 1] - Vector((0, 0, .02)) + out * .006; o.scale = (1, 1, 1.5); string_.append(o)
for o in string_: sc.collection.objects.link(o)
if ROOM == "music": blind += string_
bpy.context.view_layer.update()
painted = []
for o in ([] if ROOM in ("music", "contact") else list(sc.collection.all_objects)):
    if o.type not in ("MESH", "CURVE"): continue
    pts = [o.matrix_world @ Vector(p) for p in o.bound_box]
    m = sum(pts, Vector()) / 8 - ctr
    s, z, d = m.dot(ax), m.z, m.dot(out)
    if abs(s) > half_w or abs(z) > 1.12 or not -.9 < d < .02: continue
    if o.name.startswith(("inside", "blob", "ear", "tube")): painted.append(o)   # the picture in the window dissolves to the real room behind it
    elif o.name.startswith(("box", "pane")) and -.93 < z < -.01 and d < -.02 and not o.name.startswith("box.512"): sash.append(o)
print("SASH", sorted(o.name for o in sash), "PAINTED", len(painted))
painted_fade = []
for o in painted:
    for sl in o.material_slots:
        if not sl.material: continue
        m_ = sl.material.copy(); sl.link = "OBJECT"; sl.material = m_; nt_ = m_.node_tree
        o_ = next(n_ for n_ in nt_.nodes if n_.type == "OUTPUT_MATERIAL" and n_.is_active_output); was = o_.inputs["Surface"].links[0].from_socket
        mx = nt_.nodes.new("ShaderNodeMixShader"); tr = nt_.nodes.new("ShaderNodeBsdfTransparent")
        nt_.links.new(was, mx.inputs[1]); nt_.links.new(tr.outputs[0], mx.inputs[2]); nt_.links.new(mx.outputs[0], o_.inputs["Surface"])
        mx.inputs[0].default_value = 0; painted_fade.append(mx.inputs[0])
# Their camera stood 1.4 m up and the block's stands 1.02 m, so shrink them toward the camera:
# the same picture from the start point, with their feet on this pavement
AXIS_ = Vector((1, 1 / math.tan(math.radians(45.75)), 0)).normalized()
OUTN_ = Vector((AXIS_.y, -AXIS_.x, 0))
FIT = Matrix.Translation((0, 0, 1.02)) @ Matrix.Scale(1.02 / 1.4, 4) @ Matrix.Translation((0, 0, -1.4))
lamp_lens = None
for f_ in ("statics", "tree"):
    with bpy.data.libraries.load(R + f"flight/{f_}.blend") as (src, dst): dst.objects = src.objects
    for o in dst.objects:
        if o is None or o.type == "CAMERA" or (o.type != "LIGHT" and o.is_shadow_catcher): continue   # (lamps say True too)
        if f_ == "tree" and os.environ.get("PLATE"): continue   # on the page the tree is its own, swaying, picture
        sc.collection.objects.link(o); o["kit"] = f_
        if o.type == "LIGHT": o.data.energy *= (1.02 / 1.4) ** 2 * 2 ** -.42; o.data.size *= 1.02 / 1.4; o.visible_glossy = False
        if o.parent is None:
            o.matrix_world = FIT @ o.matrix_basis
            if o.name.startswith("can"):                       # the bins were painted over the wall; stand them in front of it
                base = o.matrix_world.translation.copy()       # along the line of sight, so it stays where it looks to be
                d0 = (base - Vector((0, 26.3, 0))).dot(OUTN_)
                f = min(1.0, (26.3 * -OUTN_.y - .55) / (26.3 * -OUTN_.y - d0))
                o.matrix_world = Matrix.Translation((base.x * f, base.y * f, base.z)) @ Matrix.Scale(f, 4) @ Matrix.Translation(-base) @ o.matrix_world
        if o.name.startswith("lens"): lamp_lens = o
bpy.context.view_layer.update()
if ROOM == "contact":                                        # this route sees past the left end of the block: carry the row on
    edge = -1.34                                             # where house C begins, measured from the front door
    step = -ax * (8.74 + edge) - out * .004                  # the first wall really stops at -8.79: butt the copy against it
    n_new = 0
    for o in list(sc.collection.all_objects):
        if o.type not in ("MESH", "CURVE"): continue
        pts = [o.matrix_world @ v.co - ctr for v in o.data.vertices] if o.type == "MESH" else [o.matrix_world @ p_.co.to_3d() - ctr for sp in o.data.splines for p_ in list(sp.points) + list(sp.bezier_points)]
        if not pts: continue
        s_ = [p_.dot(ax) for p_ in pts]
        if min(s_) >= edge: continue
        o2 = o.copy()
        if max(s_) > edge + .06:                             # one mesh for the whole row (the bricks): keep only its left part
            if o.type != "MESH": continue
            o2.data = o.data.copy(); bm = bmesh.new(); bm.from_mesh(o2.data)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if (o.matrix_world @ v.co - ctr).dot(ax) > edge], context="VERTS")
            bm.to_mesh(o2.data); bm.free()
        sc.collection.objects.link(o2); o2.matrix_world = Matrix.Translation(step) @ o.matrix_world; n_new += 1
    print("EXTEND", n_new)
    bpy.context.view_layer.update()
# street furniture keeps the light it was photographed in: its own streetlamp, not the block's lamps
kit = {k_: [o for o in sc.collection.objects if o.get("kit") == k_ and o.type != "LIGHT"] for k_ in ("statics", "tree")}
def linked(name, objs, state):
    c_ = bpy.data.collections.new(name)
    for o in objs: c_.objects.link(o)
    for q_ in c_.collection_objects: q_.light_linking.link_state = state
    return c_
not_kit = linked("not_kit", kit["statics"] + kit["tree"], "EXCLUDE")
only = {k_: linked("only_" + k_, v_, "INCLUDE") for k_, v_ in kit.items() if v_}
for o in sc.collection.objects:
    if o.type == "LIGHT": o.light_linking.receiver_collection = only[o["kit"]] if o.get("kit") else not_kit
# the parlor, standing behind its own window: looking in from the street is looking "forward" in the room
with bpy.data.libraries.load(R + f"flight/{ROOM}.blend") as (src, dst): dst.objects = src.objects
FLOOR, BACK = (-.75 if ROOM == "music" else ctr.z - .62 - EYE), .9 
if ROOM == "contact": FLOOR = ctr.z - half_h
# the front door leaf (the frame and transom stay put), found by its real geometry
street_door = []
if ROOM == "contact":
    for o in list(sc.collection.all_objects):
        if o.type == "MESH": pts = [o.matrix_world @ v.co - ctr for v in o.data.vertices]
        elif o.type == "CURVE": pts = [o.matrix_world @ p.co.to_3d() - ctr for sp in o.data.splines for p in list(sp.points) + list(sp.bezier_points)]
        else: continue
        if pts and all(abs(p.dot(ax)) <= .508 and -half_h - .05 <= p.z <= .83 and -.175 < p.dot(out) < 0 for p in pts): street_door.append(o)
    print("DOOR", len(street_door))
    # the street door was only dressed on its street face: mirror the dressing onto the back
    mid = ctr - out * .135
    R_ = Matrix.Identity(3) - 2 * Matrix(((out.x * out.x, out.x * out.y, 0), (out.y * out.x, out.y * out.y, 0), (0, 0, 0)))
    flip = Matrix.Translation(mid) @ R_.to_4x4() @ Matrix.Translation(-mid)
    for o in list(street_door):
        d_ = [p_.dot(out) for p_ in ([o.matrix_world @ v.co - ctr for v in o.data.vertices] if o.type == "MESH" else [])]
        if d_ and max(d_) - min(d_) > .045: continue                       # the slab itself
        o2 = o.copy(); o2.data = o.data.copy(); sc.collection.objects.link(o2); o2.matrix_world = flip @ o.matrix_world; street_door.append(o2)
                                      # room floor height; camera's resting distance inside the wall
origin = Vector((ctr.x, ctr.y, FLOOR)) - out * BACK
T = Matrix(((ax.x, -out.x, 0, origin.x), (ax.y, -out.y, 0, origin.y), (0, 0, 1, origin.z), (0, 0, 0, 1)))
FD = 2048 * 40 / 36
if ROOM == "contact":                                        # the other way round: the room's door is the front door, seen from inside
    X_ = out.cross(Vector((0, 0, 1))).normalized()
    origin = Vector((ctr.x, ctr.y, FLOOR)) - X_ * .094 - out * (DEEP + .21)
    T = Matrix(((X_.x, out.x, 0, origin.x), (X_.y, out.y, 0, origin.y), (0, 0, 1, origin.z), (0, 0, 0, 1)))
room = [o for o in dst.objects if o and o.type != "CAMERA"]
for o in room:
    sc.collection.objects.link(o)
    if o.parent is None: o.matrix_world = T @ o.matrix_basis
bpy.context.view_layer.update()
room_door, across_ = [], []
if ROOM == "contact":
    Ti = T.inverted()
    xa, xb = (772 - 1024) * DEEP / FD - .012, (1376 - 1024) * DEEP / FD + .012
    for o in room:
        if o.type not in ("MESH", "CURVE"): continue
        q = [Ti @ (o.matrix_world @ Vector(c_)) for c_ in o.bound_box]
        if all(v.y > DEEP + .3 for v in q): across_.append(o)
        elif all(xa <= v.x <= xb and DEEP - .09 <= v.y <= DEEP + .1 and v.z < 2.17 for v in q): room_door.append(o)
    print("INSIDE DOOR", len(room_door), "ACROSS", len(across_))
for o in ([] if ROOM == "contact" else room):                # nothing of the room may poke out through the facade
    if o.type in ("MESH", "CURVE") and max((o.matrix_world @ Vector(p) - ctr).dot(out) for p in o.bound_box) > -.05:
        lo = min((o.matrix_world @ Vector(p) - ctr).dot(out) for p in o.bound_box)
        if lo > -.3: o.hide_render = True

if ROOM == "contact":                                        # the vestibule's own wall round the door must stay behind the brick
    for o in room:
        if o.type not in ("MESH", "CURVE") or o in room_door or o in across_: continue
        q_ = [o.matrix_world @ Vector(p_) - ctr for p_ in o.bound_box]
        if o.type != "MESH" or max(v.dot(out) for v in q_) <= -.03: continue
        o.data = o.data.copy(); inv_ = o.matrix_world.inverted()
        for v in o.data.vertices:
            w_ = o.matrix_world @ v.co; d_ = (w_ - ctr).dot(out)
            if d_ > -.12: v.co = inv_ @ (w_ - out * (d_ + .12))
    # and the evening outside does not glare along the trim indoors
    indoors = linked("not_indoors", kit["statics"] + kit["tree"] + [o for o in room if o.type in ("MESH", "CURVE")], "EXCLUDE")
    for o in sc.collection.objects:
        if o.type == "LIGHT" and not o.get("kit") and o not in room: o.light_linking.receiver_collection = indoors
# the road is a second pass underneath, so here it is clear: stop the cellar showing through it
me = bpy.data.meshes.new("ground"); me.from_pydata([Vector((ctr.x, ctr.y, -.121)) + ax * s_ + out * d_ for s_, d_ in ((-60, .02), (60, .02), (60, 60), (-60, 60))], [], [(0, 1, 2, 3)])
gr_ = bpy.data.objects.new("ground", me); sc.collection.objects.link(gr_); gr_.is_holdout = True
gr_.visible_diffuse = gr_.visible_glossy = gr_.visible_shadow = gr_.visible_transmission = False
# the room was only built as far as its own view reaches; give it a ceiling and side walls for the way in
pl = bpy.data.materials.new("plaster"); pl.use_nodes = True
pl.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.16, .11, .065, 1)
pl.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .95
def slab_(pts):
    if ROOM == "contact": return                              # hall.py has built its own
    me = bpy.data.meshes.new("shell"); me.from_pydata([T @ Vector(p) for p in pts], [], [(0, 1, 2, 3)]); me.materials.append(pl)
    o = bpy.data.objects.new("shell", me); sc.collection.objects.link(o)
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False             # seen, but it does not change the room's light
Y0, Y1, (XL_, XR_), Z = -BACK + .06, DEEP + .09, XS, CEIL
X = XR_
if ROOM == "music":                                          # the basement has its own ceiling; its side walls stop short
    for sx in XS: slab_([(sx, Y0, -.02), (sx, .56, -.02), (sx, .56, Z), (sx, Y0, Z)])
    slab_([(XL_, Y0, Z - .04), (XR_, Y0, Z - .04), (XR_, .6, Z - .04), (XL_, .6, Z - .04)])   # the gap between the wall and the joists
else:
  # seen close from outside, the shell's front edges drew lines over the neighbouring glass: near the wall keep only what is behind this window
  Yn, Yc = (Y0 + 1.0, -BACK + .24) if os.environ.get("LINK") else (Y0, Y0)
  slab_([(XL_, Yn, Z), (XR_, Yn, Z), (XR_, Y1, Z), (XL_, Y1, Z)])             # ceiling
  if Yn > Y0: slab_([(-.85, Yc, Z), (.85, Yc, Z), (.85, Yn, Z), (-.85, Yn, Z)])
  for sx in XS: slab_([(sx, Yn, -.02), (sx, Y1, -.02), (sx, Y1, Z), (sx, Yn, Z)])
if ROOM == "about": slab_([(-X, Y1, -.02), (-2.0, Y1, -.02), (-2.0, Y1, Z), (-X, Y1, Z)])
if ROOM != "music": slab_([(XL_, Yn, -.02), (XR_, Yn, -.02), (XR_, Y1, -.02), (XL_, Y1, -.02)])     # under the boards

if ROOM == "work":                                           # above the far window the wall was never built
    slab_([(-1.5, DEEP + .06, 2.38), (1.5, DEEP + .06, 2.38), (1.5, DEEP + .06, Z), (-1.5, DEEP + .06, Z)])
    slab_([(1.5, DEEP + .1, -.02), (XR_ + .02, DEEP + .1, -.02), (XR_ + .02, DEEP + .1, Z), (1.5, DEEP + .1, Z)])     # and stopped short on the right
    top_ = next(o for o in sc.collection.objects if o.name == "shell")                          # an even wash on the ceiling
    dark_ = linked("not_ceiling", [top_], "EXCLUDE")
    for o in room:
        if o.type == "LIGHT": o.light_linking.receiver_collection = dark_
    d_ = bpy.data.lights.new("wash", "AREA"); d_.energy, d_.size, d_.color = 26, 1.6, (1.0, .72, .42)
    w_ = bpy.data.objects.new("wash", d_); sc.collection.objects.link(w_); w_.matrix_world = T @ Matrix.Translation((-.6, 2.9, .7)) @ Matrix.Rotation(math.pi, 4, "X")
    w_.light_linking.receiver_collection = linked("ceiling", [top_], "INCLUDE"); room.append(w_)
nt_ = bpy.data.materials.new("night"); nt_.use_nodes = True
b_ = nt_.node_tree.nodes["Principled BSDF"]; b_.inputs["Base Color"].default_value = (0, 0, 0, 1); b_.inputs["Specular IOR Level"].default_value = 0
b_.inputs["Emission Color"].default_value = (.006, .006, .011, 1); b_.inputs["Emission Strength"].default_value = 1
me = bpy.data.meshes.new("beyond"); me.from_pydata([T @ Vector(p) for p in ((-1.6, DEEP + 2.5, .3), (1.6, DEEP + 2.5, .3), (1.6, DEEP + 2.5, 4.2), (-1.6, DEEP + 2.5, 4.2))], [], [(0, 1, 2, 3)])
me.materials.append(nt_); bk_ = bpy.data.objects.new("beyond", me); sc.collection.objects.link(bk_)
bk_.visible_diffuse = bk_.visible_glossy = bk_.visible_shadow = False
bk_.hide_render = ROOM in ("music", "contact")       # night above the backdrop seen through the far window
me = bpy.data.meshes.new("header"); me.from_pydata([T @ Vector(p) for p in ((-X, .02, Z - .02), (X, .02, Z - .02), (X, .02, 3.6), (-X, .02, 3.6))], [], [(0, 1, 2, 3)])
me.materials.append(nt_); hd_ = bpy.data.objects.new("header", me); sc.collection.objects.link(hd_)   # the window is taller than the room
hd_.visible_diffuse = hd_.visible_glossy = hd_.visible_shadow = False
hd_.hide_render = ROOM in ("music", "contact")

# a linen shade drawn half way down the upper sash, warm from the lamps behind it; the camera passes under it
sm = bpy.data.materials.new("shade"); sm.use_nodes = True; nt = sm.node_tree; L_ = nt.links.new
bs = nt.nodes["Principled BSDF"]; bs.inputs["Base Color"].default_value = (.25, .17, .09, 1); bs.inputs["Roughness"].default_value = .95
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); L_(tc.outputs["UV"], mp.inputs["Vector"])
def noise_(scale):
    m_ = nt.nodes.new("ShaderNodeMapping"); m_.inputs["Scale"].default_value = scale; L_(tc.outputs["UV"], m_.inputs["Vector"])
    n_ = nt.nodes.new("ShaderNodeTexNoise"); n_.inputs["Scale"].default_value = 1; L_(m_.outputs[0], n_.inputs["Vector"]); return n_.outputs["Fac"]
weave = nt.nodes.new("ShaderNodeMath"); weave.operation = "ADD"; L_(noise_((9, 90, 1)), weave.inputs[0]); L_(noise_((110, 7, 1)), weave.inputs[1])
rm = nt.nodes.new("ShaderNodeMapRange"); L_(weave.outputs[0], rm.inputs["Value"])
rm.inputs["From Min"].default_value, rm.inputs["From Max"].default_value = .7, 1.3
rm.inputs["To Min"].default_value, rm.inputs["To Max"].default_value = .55, 1.0
bs.inputs["Emission Color"].default_value = (1.0, .47, .14, 1); L_(rm.outputs[0], bs.inputs["Emission Strength"])
def shade_quad(z0, z1, d, m, name):
    pts = [ctr + ax * s_ + out * d + Vector((0, 0, z_)) for s_, z_ in ((-half_w - .1, z0), (half_w + .1, z0), (half_w + .1, z1), (-half_w - .1, z1))]
    me_ = bpy.data.meshes.new(name); me_.from_pydata(pts, [], [(0, 1, 2, 3)]); me_.materials.append(m)
    uv_ = me_.uv_layers.new()
    for i, c_ in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): uv_.data[i].uv = c_
    o_ = bpy.data.objects.new(name, me_); sc.collection.objects.link(o_)
    o_.visible_diffuse = o_.visible_glossy = o_.visible_shadow = False
if ROOM in ("about", "work"): shade_quad(.02, .97, -.22, sm, "blind")
rail = bpy.data.materials.new("rail"); rail.use_nodes = True
rail.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.06, .03, .012, 1)
if ROOM in ("about", "work"): shade_quad(-.012, .02, -.215, rail, "blind_rail")

N = 156 if os.environ.get("ROOM") == "contact" else 96   # 60 a second
ss = lambda a_, b_, t: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, (t - a_) / (b_ - a_))))
start = Vector((0, 0, 1.02))
gate = Vector((ctr.x, ctr.y, FLOOR + 1.45 if ROOM == "contact" else ctr.z - (.12 if ROOM == "music" else .49)))                           # through the open lower sash
end = T @ Vector((0, 0, EYE))
c1, c2 = start + Vector((0, 8, 0 if ROOM == "music" else .6)), gate + out * 9
bez = lambda t: start * (1 - t) ** 3 + c1 * 3 * t * (1 - t) ** 2 + c2 * 3 * t * t * (1 - t) + gate * t ** 3
path = [bez(i / 400) for i in range(401)] + [gate.lerp(end, i / 100) for i in range(1, 101)]
# steady to the eye: distance covered is proportional to how far off the window is
acc = [0.0]
for p, q in zip(path, path[1:]): acc.append(acc[-1] + (q - p).length / (((p + q) / 2 - gate).length + 1.6))
def where(u):
    want = u * acc[-1]
    i = next((i for i in range(1, len(acc)) if acc[i] >= want), len(acc) - 1)
    f = (want - acc[i - 1]) / max(acc[i] - acc[i - 1], 1e-9)
    return path[i - 1].lerp(path[i], min(1, max(0, f)))
cam = sc.camera.data; co = sc.camera
cam.dof.use_dof = True
yaw1 = math.atan2(out.x, -out.y)                             # facing straight into the house
S0, S1 = (1050 - 720) / 2560, (ROW - 576) / 2048
def pose(n):
    t = n / (N - 1)
    if ROOM == "contact": t = min(1, t / .92)                 # at rest before it hands over to the still
    u = t * t * t * (t * (t * 6 - 15) + 10) * .5 + ss(0, 1, t) * .5     # ease out of the street and into the chair
    p = where(u)
    e5 = lambda a_, b_: (lambda x: x * x * x * (x * (x * 6 - 15) + 10))(max(0, min(1, (t - a_) / (b_ - a_))))
    yaw = yaw1 * e5(.05, .68)
    if ROOM == "contact": yaw = yaw1 * e5(.02, .4) - math.pi * e5(.54, .99)   # in through the door, then turn round to it
    sh = S0 + (S1 - S0) * e5(0, 1)
    if ROOM == "work":                                        # an upstairs window: the lens shifts up to hold it on the way
        track = max(-.2, min(.42, cam.lens / 36 * (ctr.z - p.z) / max(math.hypot(gate.x - p.x, gate.y - p.y), 6)))
        sh += (track - sh) * e5(.04, .4) * (1 - e5(.5, .92))
    return p, yaw, sh, n / (N - 1)
_raw = pose
_sh = [_raw(n)[2] for n in range(N)]
_w = [math.exp(-.5 * (k / 6) ** 2) for k in range(-16, 17)]
def _soft(n):                                                 # ends are held, so the first and last frames stay exact
    at_ = lambda i: _sh[0] - (_sh[min(N - 1, -i)] - _sh[0]) if i < 0 else 2 * _sh[-1] - _sh[max(0, 2 * (N - 1) - i)] if i > N - 1 else _sh[i]
    return sum(w_ * at_(n + k) for w_, k in zip(_w, range(-16, 17))) / sum(_w)
def pose(n):
    p, yaw, sh, t = _raw(n)
    return p, yaw, _soft(n), t
LINK = os.environ.get("LINK")                                 # "work,about": the curve between two windows, from ROOM's side of it
if LINK:
    exec(open(R + "flight/link.py").read().split("if __name__")[0]); A_, B_ = LINK.split(","); _p = plan(A_, B_); N = M + 1
    def pose(n): return Vector(_p[n][:3]), _p[n][3], _p[n][4], state(ROOM, n if ROOM == A_ else M - n)
    _x = {"about": 1.0, "work": .75, "contact": 0.0}
    def expo_(r_, t_): return .25 if r_ == "music" else .42 + (_x[r_] - .42) * (lambda q: q * q * (3 - 2 * q))(max(0, min(1, (t_ - .45) / .4)))      # as each move sets it
if os.environ.get("DRY"):                                    # print the move without rendering it
    if os.environ.get("POSES"):                              # the camera and the cellar window, for touching up finished frames
        json.dump({"cellar": CELLAR, "target": list(ctr), "out": list(out), "ax": list(ax), "frames": [[list(p), yaw, sh] for p, yaw, sh, t in map(pose, range(N))]}, open(os.environ["POSES"], "w"))
        sys.exit(0)
    prev = None
    for n in range(N):
        p, yaw, sh, t = pose(n)
        if prev: print("MOVE %2d step %.3f  yaw %6.2f (%+.2f)  shift %+.3f (%+.4f)  dist %.2f" % (n, (p - prev[0]).length, math.degrees(yaw), math.degrees(yaw - prev[1]), sh, sh - prev[2], (p - gate).length))
        prev = (p, yaw, sh)
    sys.exit(0)
cy = sc.cycles
cy.samples, cy.use_denoising = SAMPLES, True
cy.transparent_max_bounces = 64
prefs = bpy.context.preferences.addons["cycles"].preferences
prefs.compute_device_type = "METAL"; prefs.get_devices()
for dv in prefs.devices: dv.use = True
cy.device = "GPU"
sc.render.resolution_x, sc.render.resolution_y = WIDTH, WIDTH * 9 // 16
sc.render.film_transparent = True          # sky and road are a second pass, underneath (BG=1)
sc.render.image_settings.color_mode = "RGBA"
sc.render.use_persistent_data = True
street_lights = [(o, o.data.energy) for o in sc.collection.objects if o.type == "LIGHT" and o not in room and (o.get("kit") or (o.matrix_world.translation - ctr).dot(out) > .0)]
sky_light = [(n_.inputs["Strength"], n_.inputs["Strength"].default_value) for n_ in (sc.world.node_tree.nodes if sc.world else ()) if n_.type == "BACKGROUND"]
BG = os.environ.get("BG")
EXR = None if BG else os.environ.get("EXR")                   # the sky's share of the light, kept apart: night is this picture without it
if EXR:
    vl = bpy.context.view_layer; vl.lightgroups.add(name="sky"); vl.cycles.denoising_store_passes = True
    sc.world.lightgroup = "sky"
    for o in sc.collection.objects:
        if o.type == "LIGHT" and not o.get("kit") and o not in room and o.data.color[2] > .9: o.lightgroup = "sky"
# from the sidewalk the parlor has to read as the lit window it is on the page: its lamps start stronger and settle
BOOST = float(os.environ.get("BOOST", str(LAMPS)))
room_light = [(o, o.data.energy) for o in room if o.type == "LIGHT"]
near_c = lambda c_, v_: all(abs(p_ - q_) < .02 for p_, q_ in zip(c_, v_))
fills = [o for o, e_ in room_light if ROOM == "contact" and o.data.type == "AREA" and not o.name.startswith("hall_") and e_ > 2.5 and (near_c(o.data.color, (1, .72, .46)) or near_c(o.data.color, (.72, .8, 1)))]
if fills:
    print("FILLS", [(o.name, round(o.data.energy, 1)) for o in fills]); nh_ = linked("not_hall", [o for o in room if o.name.startswith("hall_")], "EXCLUDE")
    for o in fills: o.light_linking.receiver_collection = nh_
if BG:
    # the photographed sky and road, projected from where the photograph was taken
    for o in list(sc.collection.all_objects):
        if o.type != "CAMERA": bpy.data.objects.remove(o)
    photo = bpy.data.images.load(R + "shots/sky.png")
    def projected(name, offset):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links.new
        nt.nodes.clear()
        def math_(op, a_, b_):
            n_ = nt.nodes.new("ShaderNodeMath"); n_.operation = op
            for i, v in enumerate((a_, b_)):
                if isinstance(v, (int, float)): n_.inputs[i].default_value = v
                else: L(v, n_.inputs[i])
            return n_.outputs[0]
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(offset(nt), sep.inputs[0])
        X_, Y_, Z_ = sep.outputs
        Y_ = math_("MAXIMUM", Y_, .01)
        u = math_("DIVIDE", math_("ADD", 1280, math_("DIVIDE", math_("MULTIPLY", X_, 2844), Y_)), 2560)
        v = math_("SUBTRACT", 1, math_("DIVIDE", math_("SUBTRACT", 1050, math_("DIVIDE", math_("MULTIPLY", Z_, 2844), Y_)), 1440))
        cv = nt.nodes.new("ShaderNodeCombineXYZ"); L(u, cv.inputs[0]); L(v, cv.inputs[1])
        tx = nt.nodes.new("ShaderNodeTexImage"); tx.image, tx.extension = photo, "EXTEND"; L(cv.outputs[0], tx.inputs[0])
        em = nt.nodes.new("ShaderNodeEmission"); L(tx.outputs[0], em.inputs["Color"])
        return m, nt, em
    def from_eye(nt):                                        # ground: where this point sits as seen by the photographer
        g_ = nt.nodes.new("ShaderNodeNewGeometry"); s_ = nt.nodes.new("ShaderNodeVectorMath"); s_.operation = "SUBTRACT"
        nt.links.new(g_.outputs["Position"], s_.inputs[0]); s_.inputs[1].default_value = (0, 0, 1.02); return s_.outputs[0]
    m, nt, em = projected("road", from_eye)
    o_ = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(em.outputs[0], o_.inputs["Surface"])
    bpy.ops.mesh.primitive_plane_add(size=800, location=(0, 0, -.12)); bpy.context.object.data.materials.append(m)
    # behind the bricks it is dark: a hairline gap in the model must not show sky
    dk = bpy.data.materials.new("behind"); dk.use_nodes = True; dk.node_tree.nodes.clear()
    e_ = dk.node_tree.nodes.new("ShaderNodeEmission"); e_.inputs["Color"].default_value = (.012, .010, .009, 1)
    dk.node_tree.links.new(e_.outputs[0], dk.node_tree.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    s_end = (Vector(json.loads(sc["openings"])["gF"][1]) - ctr).dot(ax); up_ = 7.4 - ctr.z
    me = bpy.data.meshes.new("behind"); me.from_pydata([ctr + ax * s_ - out * .3 + Vector((0, 0, z_)) for s_, z_ in ((-60, -.1 - ctr.z), (s_end, -.1 - ctr.z), (s_end, up_), (-60, up_))], [], [(0, 1, 2, 3)])
    me.materials.append(dk); sc.collection.objects.link(bpy.data.objects.new("behind", me))
    road_em, road_obj = em, bpy.data.objects["Plane"]
    def direction(nt): return nt.nodes.new("ShaderNodeTexCoord").outputs["Generated"]
    m, nt, em = projected("sky", direction)                  # the sky is at infinity: only the direction matters
    w = bpy.data.worlds.new("sky"); sc.world = w; w.use_nodes = True; wt = w.node_tree; wt.nodes.clear()
    g_ = bpy.data.node_groups.new("s", "ShaderNodeTree"); g_.interface.new_socket("S", in_out="OUTPUT", socket_type="NodeSocketShader")
    for n_ in wt.nodes: wt.nodes.remove(n_)
    tc = wt.nodes.new("ShaderNodeTexCoord"); sep = wt.nodes.new("ShaderNodeSeparateXYZ"); wt.links.new(tc.outputs["Generated"], sep.inputs[0])
    def wm(op, a_, b_):
        n_ = wt.nodes.new("ShaderNodeMath"); n_.operation = op
        for i, v in enumerate((a_, b_)):
            if isinstance(v, (int, float)): n_.inputs[i].default_value = v
            else: wt.links.new(v, n_.inputs[i])
        return n_.outputs[0]
    Y_ = wm("MAXIMUM", sep.outputs[1], .01)
    u = wm("DIVIDE", wm("ADD", 1280, wm("DIVIDE", wm("MULTIPLY", sep.outputs[0], 2844), Y_)), 2560)
    v = wm("SUBTRACT", 1, wm("DIVIDE", wm("SUBTRACT", 1050, wm("DIVIDE", wm("MULTIPLY", sep.outputs[2], 2844), Y_)), 1440))
    cv = wt.nodes.new("ShaderNodeCombineXYZ"); wt.links.new(u, cv.inputs[0]); wt.links.new(v, cv.inputs[1])
    tx = wt.nodes.new("ShaderNodeTexImage"); tx.image, tx.extension = photo, "EXTEND"; wt.links.new(cv.outputs[0], tx.inputs[0])
    bk = wt.nodes.new("ShaderNodeBackground"); wt.links.new(tx.outputs[0], bk.inputs["Color"])
    ow = wt.nodes.new("ShaderNodeOutputWorld"); wt.links.new(bk.outputs[0], ow.inputs["Surface"])
    sc.render.film_transparent = False
    sc.view_settings.view_transform, sc.view_settings.look = "Standard", "None"
    cy.samples, cy.use_denoising = 8, False
    sash, room, street_lights, sky_light, room_light, fills = [], [], [], [], [], []
    grille, hopper, blind, bulbs = [], [], [], []
    street_door, room_door, across_ = [], [], []
    painted, painted_fade = [], []
frames = [int(x) for x in args[3].split(",")] if len(args) > 3 else (range(N) if not LINK else range(1, M // 2 + OVER + 1) if ROOM == A_ else range(M // 2 - OVER, M))
home = {o: o.matrix_world.copy() for o in sash + grille + hopper + blind + street_door + room_door}
top = ctr + Vector((0, 0, half_h))
def about_(point, angle, axis): return Matrix.Translation(point) @ Matrix.Rotation(angle, 4, axis) @ Matrix.Translation(-point)
bulbs = [] if BG else [o for o in room if o.type == "LIGHT" and o.data.type == "POINT" and o.name.split(".")[0] == "b"]
glows, opens = {}, {}
lamp_at = {}
lamp_world = sum((lamp_lens.matrix_world @ Vector(c) for c in lamp_lens.bound_box), Vector()) / 8 if lamp_lens and not BG else None
for n in frames:
    p, yaw, sh, t = pose(n)
    co.location = p; co.rotation_euler = (math.pi / 2, 0, yaw); cam.shift_y = sh
    for o in sash: o.matrix_world = Matrix.Translation((0, 0, .9 * ss(.12, .5, t))) @ home[o]
    for o in grille: o.matrix_world = about_(ctr + ax * half_w - out * .012, math.radians(112) * ss(.14, .46, t), "Z") @ home[o]
    for o in hopper: o.matrix_world = about_(top - out * .1, math.radians(96) * ss(.22, .52, t), ax) @ home[o]
    for o in blind:                                            # gathered up to its head rail
        up = 1 - .97 * ss(.06, .4, t)
        o.matrix_world = Matrix.Translation(top) @ Matrix.Diagonal((1, 1, up, 1)) @ Matrix.Translation(-top) @ home[o]
        o.hide_render = up < .05
    if ROOM == "contact":                                      # one door, two faces: swapped while it is behind the lens
        hinge = T @ Vector(((772 - 1024) * DEEP / FD, DEEP - .03, 0))
        swing = Matrix.Translation(hinge) @ Matrix.Rotation(-math.radians(94) * (ss(.06, .34, t) - ss(.66, .88, t)), 4, "Z") @ Matrix.Translation(-hinge)
        for o in street_door + room_door: o.matrix_world = swing @ home[o]
        inside = (p - ctr).dot(out) < -.55
        for m_ in bpy.data.materials:                          # the hall's own glows go down with its lamps, so none shows in the glass
            if m_.name in ("globe_glow",):
                m_.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 4 * (1 - ss(.78, .93, t))
        for o in street_door: o.hide_render = inside
        for o in room_door + across_: o.hide_render = not inside
        if inside: print("INSIDE", n, flush=True)
    near_ = max(.8, (p - gate).length)
    cam.dof.focus_distance = near_ + (FOCUS - near_) * ss(.42, .6, t)
    cam.dof.aperture_fstop = 9 - (9 - FSTOP) * ss(.75, 1, t)
    if BG:
        cam.dof.use_dof = False
        if (p - ctr).dot(out) < .35: road_obj.hide_render = True; bk.inputs["Strength"].default_value = 0     # indoors
    for q_ in painted_fade: q_.default_value = ss(.03, .24, t)
    for o in painted: o.hide_render = t >= .24                 # gone: a stack of clear layers turns black past the renderer's limit
    for s_, v_ in sky_light: s_.default_value = v_ * (1 - ss(.48, .66, t))
    if fills:                                                  # the vestibule's photo lamps glare on the trim from the street side: up as we turn
        for o_ in fills: o_["k"] = .06 + .94 * ss(.56, .84, t)
    for o_, e_ in room_light: o_.data.energy = e_ * (1 + (BOOST - 1) * (1 - ss(.3, .66, t))) * (1 - ss(.78, .97, t) if o_.name.startswith("hall_") else 1) * o_.get("k", 1)
    for o_, e_ in street_lights: o_.data.energy = e_ * (1 - ss(.48, .66, t))
    sc.view_settings.exposure = 0 if BG else (EXPO if ROOM == "music" else .42 + (EXPO - .42) * ss(.45, .85, t))
    if LINK and not BG: _e = expo_(A_, state(A_, n)), expo_(B_, state(B_, M - n)); sc.view_settings.exposure = _e[0] + (_e[1] - _e[0]) * ss(0, 1, n / M)
    sc.render.filepath = f"{OUT}/f{n:03d}.png"
    if os.environ.get("SAVEB"): bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVEB"], copy=True); sys.exit(0)
    if EXR and t < .7:                                         # every layer to the EXR, then the same picture as a PNG
        im_ = sc.render.image_settings; png_ = sc.render.filepath
        im_.media_type = "MULTI_LAYER_IMAGE"; im_.color_depth, im_.exr_codec = "16", "ZIP"; sc.render.filepath = f"{EXR}/f{n:03d}.exr"
        bpy.ops.render.render(write_still=True)
        im_.media_type = "IMAGE"; im_.file_format, im_.color_mode, im_.color_depth = "PNG", "RGBA", "8"; sc.render.filepath = png_
        bpy.data.images["Render Result"].save_render(png_, scene=sc)
        json.dump(sc.view_settings.exposure, open(f"{EXR}/f{n:03d}.json", "w"))
    else: bpy.ops.render.render(write_still=True)
    if bulbs:                                                  # which bulbs the lens can see, for their glow
        from bpy_extras.object_utils import world_to_camera_view
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); seen = []
        for o in bulbs:
            q = o.matrix_world.translation; v_ = world_to_camera_view(sc, co, q)
            if not (-.02 < v_.x < 1.02 and -.02 < v_.y < 1.02 and v_.z > .3): continue
            eye, way, far = co.location.copy(), (q - co.location).normalized(), (q - co.location).length - .05
            while far > 0:
                hit, loc, _, _, ob, _ = sc.ray_cast(dg, eye, way, distance=far)
                if not hit or ob.name.startswith(("pane", "bulb")): 
                    if not hit: break
                    far -= (loc - eye).length + .002; eye = loc + way * .002; continue
                break
            else: hit = False
            if not hit: seen.append((v_.x, 1 - v_.y, v_.z, list(o.data.color)))
        glows[n] = seen
        json.dump(glows, open(f"{OUT}/bulbs.json", "w"))
    if not BG:
        from bpy_extras.object_utils import world_to_camera_view
        bpy.context.view_layer.update(); OP = json.loads(sc["openings"]); q_ = {}
        for key, (a_, b_, c_) in OP.items():
            a_, b_, c_ = map(Vector, (a_, b_, c_))
            w3 = [world_to_camera_view(sc, co, v_) for v_ in (c_, c_ + b_ - a_, b_, a_)]
            if min(v_.z for v_ in w3) > .3: q_[key] = [(v_.x, 1 - v_.y) for v_ in w3] + [w3[0].z]
        opens[n] = q_; json.dump(opens, open(f"{OUT}/opens.json", "w"))
    if lamp_world is not None:                                 # where the streetlamp is, so its glow can follow it
        from bpy_extras.object_utils import world_to_camera_view
        bpy.context.view_layer.update()
        v_ = world_to_camera_view(sc, co, lamp_world)
        lamp_at[n] = (v_.x, 1 - v_.y, v_.z)
        json.dump(lamp_at, open(f"{OUT}/lamp.json", "w"))
    print("FRAME", n, [round(x, 2) for x in p], round(math.degrees(yaw), 1), flush=True)
