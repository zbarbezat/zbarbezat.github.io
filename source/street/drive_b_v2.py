"""Render the Camry driving past, matched to plate.jpg.  blender -b --disable-autoexec -P drive.py -- OUTDIR WIDTH SAMPLES [s,s,..]"""
import bpy, math, sys, json, os
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
exec(open("/Users/zak/src/site-redesign/street/carlib_b.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
OUT, RES, SPP = args[0], int(args[1]), int(args[2])
os.makedirs(OUT, exist_ok=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
F, HOR, H = 2844.0, 1050.0, 1.4                      # focal length (px of the 2560 photo), horizon row, camera height
TH = math.atan((4166 - 1280) / F)                    # street direction, from the kerb/cornice vanishing point
U = Vector((math.sin(TH), math.cos(TH), 0)); N = Vector((math.cos(TH), -math.sin(TH), 0))
LANE = Vector((0, F * H / (1215 - HOR), 0)) + N * 4.6   # kerb point under the image centre, then out into the road
FPS, SPEED, S0, S1 = 24, 8.0, 29.0, -14.5

meshes = load_camry()
def mat(name, color, rough=.5, metal=0.0, emit=None, strength=0.0, coat=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = strength
    return m

def dirty(m, base, dust):
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeNewGeometry')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 5; nz.inputs['Detail'].default_value = 8
    tco = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tco.outputs['Object'], nz.inputs['Vector']); nt.links.new(tco.outputs['Object'], sep.inputs[0])
    low = nt.nodes.new('ShaderNodeMapRange'); low.inputs['From Min'].default_value = 1.0; low.inputs['From Max'].default_value = .25
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(sep.outputs['Z'], low.inputs['Value']); nt.links.new(low.outputs['Result'], mul.inputs[0]); nt.links.new(nz.outputs['Fac'], mul.inputs[1])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['A'].default_value = (*base, 1); mix.inputs['B'].default_value = (*dust, 1)
    nt.links.new(mul.outputs[0], mix.inputs['Factor']); nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = .22; rr.inputs['To Max'].default_value = .7
    nt.links.new(mul.outputs[0], rr.inputs['Value']); nt.links.new(rr.outputs['Result'], b.inputs['Roughness'])

for o in meshes:
    base = o.data.materials[0].name.split('.')[0]
    m = o.data.materials[0]; nt = m.node_tree; b = nt.nodes.get('Principled BSDF')
    if base == 'skin0' and not m.get('done'):                      # repaint: tint the body texture a tired maroon
        m['done'] = 1
        sock = b.inputs['Base Color']; mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
        mix.inputs['Factor'].default_value = 1; mix.inputs['B'].default_value = (.20, .035, .04, 1)
        if sock.is_linked: nt.links.new(sock.links[0].from_socket, mix.inputs['A'])
        else: mix.inputs['A'].default_value = sock.default_value
        nt.links.new(mix.outputs['Result'], sock)
        b.inputs['Metallic'].default_value = .35; b.inputs['Roughness'].default_value = .3; b.inputs['Coat Weight'].default_value = .6
    if base == 'licenseplates':                                    # the Pennsylvania plate, two rows down the sheet
        for d in o.data.uv_layers.active.data: d.uv.y -= .25
rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig)
# wheels: gather tyre + rim geometry and regroup it by corner so each can spin about its own hub
wheel_objs = [o for o in meshes if (o.data.materials[0].name.split('.')[0] in ('tire', 'material') or (o.data.materials[0].name.startswith('details') and len(o.data.polygons) < 40))]
bpy.ops.object.select_all(action='DESELECT')
for o in wheel_objs: o.select_set(True)
bpy.context.view_layer.objects.active = wheel_objs[0]; bpy.ops.object.join()
joined = wheel_objs[0]
body = [o for o in meshes if o not in wheel_objs]
import bmesh
wheels = []
for sx in (-1, 1):
    for sy in (-1, 1):
        o = joined.copy(); o.data = joined.data.copy(); sc.collection.objects.link(o)
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if not (f.calc_center_median().x * sx > 0 and f.calc_center_median().y * sy > 0)], context='FACES')
        bm.to_mesh(o.data); bm.free()
        lo, hi = bounds_used = (Vector([min(o.data.vertices[i].co[k] for p in o.data.polygons for i in p.vertices) for k in range(3)]),
                                Vector([max(o.data.vertices[i].co[k] for p in o.data.polygons for i in p.vertices) for k in range(3)]))
        hub = (lo + hi) / 2; o.data.transform(Matrix.Translation(-hub)); o.location = hub; o.rotation_mode = 'XYZ'; o.parent = rig; wheels.append((o, (hi.z - lo.z) / 2))
bpy.data.objects.remove(joined)
scuff = bpy.data.materials.new('scuff'); scuff.use_nodes = True
scuff.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.012, .01, .009, 1); scuff.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .8
for o, r in wheels:                                   # brake dust on one wedge of each hubcap, so rotation can be followed
    o.data.materials.append(scuff); k = len(o.data.materials) - 1; hit = 0
    for p in o.data.polygons:
        c = p.center; rad = math.hypot(c.y, c.z)
        if o.data.materials[p.material_index].name.startswith(('material', 'details')) and .03 < rad < r * .66 and 0 < math.atan2(c.z, c.y) < 1.25:
            p.material_index = k; hit += 1
    print("SCUFF", hit, "of", len(o.data.polygons))
for o in body: o.parent = rig

def add(obj): sc.collection.objects.link(obj); obj.parent = rig; return obj
def ball(loc, scale, m):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=1); me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free()
    me.materials.append(m); o = add(bpy.data.objects.new('b', me)); o.location = loc; o.scale = scale; return o
skin = mat('driver', (.03, .02, .017), .7)
ball((.4, .12, 1.11), (.095, .11, .125), skin); ball((.4, .2, .84), (.23, .15, .24), mat('coat', (.012, .014, .02), .8))   # driver silhouette
lamp = mat('head', (1, .9, .7), .3, emit=(1, .82, .55), strength=16)
for x in (-.62, .62):
    ball((x, -2.27, .70), (.11, .03, .055), lamp)
    s = bpy.data.lights.new('hl', 'SPOT'); s.energy = 60; s.color = (1, .85, .62); s.spot_size = 1.2
    so = add(bpy.data.objects.new('hl', s)); so.location = (x, -2.45, .66); so.rotation_euler = (math.radians(-84), 0, 0)

# ground catches only the shadow
me = bpy.data.meshes.new('g'); me.from_pydata([(-60, -10, 0), (60, -10, 0), (60, 80, 0), (-60, 80, 0)], [], [(0, 1, 2, 3)])
ground = bpy.data.objects.new('g', me); sc.collection.objects.link(ground); ground.is_shadow_catcher = True
me.materials.append(mat('asphalt', (.04, .04, .045), .55))

w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True                 # dusk sky above, dim brick bounce below
nt = w.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], sep.inputs[0]); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1
nt.links.new(sep.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], rp.inputs['Fac'])
e = rp.color_ramp.elements; e[0].position = .35; e[0].color = (.015, .012, .012, 1); e[1].position = .52; e[1].color = (.09, .055, .045, 1)
rp.color_ramp.elements.new(.66).color = (.08, .13, .27, 1); rp.color_ramp.elements.new(1.0).color = (.11, .19, .42, 1)
bg = nt.nodes['Background']; nt.links.new(rp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.6
def sodium(loc, energy, size=.35):
    l = bpy.data.lights.new('na', 'AREA'); l.energy = energy; l.color = (1, .48, .14); l.size = size
    o = bpy.data.objects.new('na', l); sc.collection.objects.link(o); o.location = loc
sodium((14, 36, 11.5), 3800)                          # the lamp on the pole in the photo
sodium((9, 15, 7), 750, .5)                           # the next one, out of frame, that warms the road on the right

cam = bpy.data.cameras.new('c'); cam.sensor_width = 36; cam.lens = F * 36 / 2560; cam.shift_y = (HOR - 720) / 2560
co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0, 0, H); co.rotation_euler = (math.pi / 2, 0, 0)

sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.samples = SPP; cy.use_denoising = True
pref = bpy.context.preferences.addons['cycles'].preferences; pref.compute_device_type = 'METAL'; pref.get_devices()
for d in pref.devices: d.use = True
cy.device = 'GPU'; sc.render.use_persistent_data = True
sc.render.resolution_x = RES; sc.render.resolution_y = RES * 9 // 16; sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'AgX'
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4

# animate
n = int((S0 - S1) / SPEED * FPS) + 1
rig.rotation_euler.z = -TH
for i in range(-1, n + 1):
    s = S0 - SPEED * i / FPS
    rig.location = LANE + U * s; rig.keyframe_insert('location', frame=i + 1)
    for o, r in wheels:
        o.rotation_euler.x = math.radians(17) * i; o.keyframe_insert('rotation_euler', frame=i + 1)
frames = range(n)
if len(args) > 3: frames = [round((S0 - float(v)) / SPEED * FPS) for v in args[3].split(',')]
meta = []
for i in frames:
    sc.frame_set(i + 1); bpy.context.view_layer.update()
    M = rig.matrix_world
    pts = [world_to_camera_view(sc, co, M @ Vector((x, y, z))) for x in (-1.3, 1.3) for y in (-2.9, 2.8) for z in (0, 1.5)]
    x0, x1 = max(0, min(p.x for p in pts) - .01), min(1, max(p.x for p in pts) + .01)
    y0, y1 = max(0, min(p.y for p in pts) - .015), min(1, max(p.y for p in pts) + .01)
    if x1 - x0 < .005 or y1 - y0 < .005: continue
    r = sc.render; r.use_border = True; r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, y0, y1
    r.filepath = os.path.join(OUT, "f%03d.png" % i); bpy.ops.render.render(write_still=True)
    front = world_to_camera_view(sc, co, M @ Vector((0, -4.6, 0))); nose = world_to_camera_view(sc, co, M @ Vector((-.6, -2.3, .7)))
    meta.append({"i": i, "x": int(x0 * RES) / RES, "y": int((1 - y1) * r.resolution_y) / r.resolution_y,
                 "pool": [front.x, 1 - front.y], "lamp": [nose.x, 1 - nose.y], "d": front.z})
json.dump({"fps": FPS, "res": [RES, RES * 9 // 16], "frames": meta}, open(os.path.join(OUT, "meta.json"), "w"))
