"""Poly Haven tree_small_02 (CC0), tinted late autumn, swaying in a seamless loop.  blender -b -P tree.py -- [frame,..]  ->  tree/f###.png + meta.json"""
import bpy, math, random, json, os, sys
from mathutils import Vector, Matrix, Quaternion
F, HOR, H = 2844.0, 1050.0, 1.4
N, FPS, RES = 48, 12, 1920
OUT = "/Users/zak/src/site-redesign/street/tree2" + ("n_raw" if os.environ.get("NIGHT") else ""); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; rnd = random.Random(11)
def link(o): sc.collection.objects.link(o); return o
def mat(name, base, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough; return m
BASE = Vector(((1855 - 1280) * 33.2 / F, 33.2, 0))
TALL, TURN = float(os.environ.get('TALL', '7.4')), float(os.environ.get('TURN', '0'))
SRC = "/Users/zak/src/site-redesign/models/tree_small_02/tree_small_02_2k.blend"
with bpy.data.libraries.load(SRC) as (have, want): want.objects = ['tree_small_02_LOD0']
tree = link(want.objects[0])
co = [v.co for v in tree.data.vertices]
zlo = min(c.z for c in co); zhi = max(c.z for c in co)
foot = [c for c in co if c.z < zlo + .06]; hub = sum(foot, Vector()) / len(foot)
tree.data.transform(Matrix.Translation((-hub.x, -hub.y, -zlo)))
k = TALL / (zhi - zlo); tree.scale = (k, k, k); tree.rotation_euler = (0, 0, math.radians(TURN)); tree.location = BASE
def retint(nt):                                      # olive-gold: recolor the leaf colour map wherever it is used
    for n in list(nt.nodes):
        if n.type == 'GROUP': retint(n.node_tree)
        if n.type == 'TEX_IMAGE' and n.image and 'leaves_diff' in n.image.name:
            uses = [l.to_socket for l in n.outputs['Color'].links]
            hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value = .425; hs.inputs['Saturation'].default_value = .8; hs.inputs['Value'].default_value = 1.5
            nt.links.new(n.outputs['Color'], hs.inputs['Color'])
            for s in uses: nt.links.new(hs.outputs['Color'], s)
            print("RETINT", len(uses))
for slot in tree.material_slots:
    if 'leaves' in slot.material.name: retint(slot.material.node_tree)

# sway: offset = height^2 * slow bend + small flutter, both periodic in the phase value
ng = bpy.data.node_groups.new('sway', 'GeometryNodeTree')
ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
N_, L = ng.nodes.new, ng.links.new
gin, gout, setp = N_('NodeGroupInput'), N_('NodeGroupOutput'), N_('GeometryNodeSetPosition')
L(gin.outputs[0], setp.inputs['Geometry']); L(setp.outputs[0], gout.inputs[0])
pos = N_('GeometryNodeInputPosition'); sep = N_('ShaderNodeSeparateXYZ'); L(pos.outputs[0], sep.inputs[0])
def math_(op, a, b=None):
    n = N_('ShaderNodeMath'); n.operation = op
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L(v, n.inputs[i])
    return n.outputs[0]
phase = N_('ShaderNodeValue'); P = phase.outputs[0]
h = math_('DIVIDE', math_('MAXIMUM', math_('SUBTRACT', sep.outputs['Z'], (zhi - zlo) * .28), 0), (zhi - zlo) * .72)
def wave(cycles, kx, ky, kz):
    a = math_('MULTIPLY', P, cycles)
    for out, kk in (('X', kx), ('Y', ky), ('Z', kz)): a = math_('ADD', a, math_('MULTIPLY', sep.outputs[out], kk))
    return math_('SINE', a)
bend = math_('MULTIPLY', math_('MULTIPLY', h, h), .085)
flut = math_('MULTIPLY', h, .022)
com = N_('ShaderNodeCombineXYZ')
L(math_('ADD', math_('MULTIPLY', bend, wave(1, .35, .25, .2)), math_('MULTIPLY', flut, wave(3, 3.1, 2.3, 1.7))), com.inputs['X'])
L(math_('MULTIPLY', flut, wave(4, 2.2, 3.4, 2.9)), com.inputs['Y'])
L(math_('ADD', math_('MULTIPLY', bend, math_('MULTIPLY', wave(2, .9, .7, .3), .35)), math_('MULTIPLY', flut, wave(3, 2.7, 1.9, 3.3))), com.inputs['Z'])
L(com.outputs[0], setp.inputs['Offset'])
mod = tree.modifiers.new('sway', 'NODES'); mod.node_group = ng
def pose(f): phase.outputs[0].default_value = 2 * math.pi * f / N; ng.update_tag(); tree.update_tag()

me = bpy.data.meshes.new('g'); me.from_pydata([(-40, 5, 0), (40, 5, 0), (40, 37, 0), (-40, 37, 0)], [], [(0, 1, 2, 3)])
g = link(bpy.data.objects.new('g', me)); g.is_shadow_catcher = True; me.materials.append(mat('gr', (.12, .1, .09), .8))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes['Background']; bg.inputs['Color'].default_value = (.17 * .05, .17 * .085, .23 * .175, 1) if os.environ.get('NIGHT') else (.17, .17, .23, 1); bg.inputs['Strength'].default_value = 1.6
l = bpy.data.lights.new('na', 'AREA'); l.energy = 1100; l.color = (1, .52, .18); l.size = .7
o = link(bpy.data.objects.new('na', l)); o.location = (13.5, 35, 10.5); o.rotation_euler = Vector((-6, -1.5, -5)).to_track_quat('-Z', 'Y').to_euler()

cam = bpy.data.cameras.new('c'); cam.sensor_width = 36; cam.lens = F * 36 / 2560; cam.shift_y = (HOR - 720) / 2560
co = link(bpy.data.objects.new('c', cam)); sc.camera = co; co.location = (0, 0, H); co.rotation_euler = (math.pi / 2, 0, 0)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
pref = bpy.context.preferences.addons['cycles'].preferences; pref.compute_device_type = 'METAL'; pref.get_devices()
for d in pref.devices: d.use = True
sc.cycles.device = 'GPU'; r = sc.render; r.use_persistent_data = True; r.resolution_x = RES; r.resolution_y = RES * 9 // 16
r.film_transparent = True; r.image_settings.color_mode = 'RGBA'; sc.view_settings.view_transform = 'AgX'
BOX = (1440, 200, 2320, 1200)               # crop, in 2560x1440 photo pixels
r.use_border = True; r.use_crop_to_border = True
r.border_min_x, r.border_max_x = BOX[0] / 2560, BOX[2] / 2560; r.border_min_y, r.border_max_y = 1 - BOX[3] / 1440, 1 - BOX[1] / 1440
if os.environ.get('SAVE'): pose(0); bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVE']); sys.exit(0)
frames = [int(v) for v in sys.argv[sys.argv.index("--") + 1].split(",")] if "--" in sys.argv else range(N)
for f in frames:
    pose(f); r.filepath = f"{OUT}/f{f:03d}.png"; bpy.ops.render.render(write_still=True)
json.dump({"n": N, "fps": FPS, "res": [RES, RES * 9 // 16], "x": int(r.border_min_x * RES) / RES, "y": int((1 - r.border_max_y) * r.resolution_y) / r.resolution_y}, open(OUT + "/meta.json", "w"))
