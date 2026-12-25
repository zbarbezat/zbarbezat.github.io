"""Blender trash cans and cobra-head streetlamp, seen by the same camera as the car.  Output: statics.png (2560x1440, transparent)"""
import bpy, bmesh, math, random
from mathutils import Vector, noise
F, HOR, H = 2844.0, 1050.0, 1.4
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; random.seed(4)

def at(u, v, y): return Vector(((u - 1280) * y / F, y, H + (HOR - v) * y / F))
def link(o): sc.collection.objects.link(o); return o
def mat(name, base, rough, metal=0.0, grime=None, scale=6, bump=.15, emit=None, strength=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = strength
    if grime:
        tc = nt.nodes.new('ShaderNodeTexCoord'); n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = scale; n1.inputs['Detail'].default_value = 10
        n1.inputs['Roughness'].default_value = .7; nt.links.new(tc.outputs['Object'], n1.inputs['Vector'])
        r = nt.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .46; r.color_ramp.elements[0].color = (*base, 1)
        r.color_ramp.elements[1].position = .66; r.color_ramp.elements[1].color = (*grime, 1)
        nt.links.new(n1.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
        rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['From Min'].default_value = .3; rr.inputs['From Max'].default_value = .75
        rr.inputs['To Min'].default_value = rough * .75; rr.inputs['To Max'].default_value = min(1, rough * 1.5)
        nt.links.new(n1.outputs['Fac'], rr.inputs['Value']); nt.links.new(rr.outputs['Result'], b.inputs['Roughness'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02
        nt.links.new(n1.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m

def lathe(name, profile, m, ribs=0, depth=0.0, dents=(), seg=192):
    """revolve [(radius, z, ribbed)] about Z; dents = (angle, z, size, amount)"""
    V, faces = [], []
    for r, z, rib in profile:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            rr = r * (1 + (depth * (abs(math.sin(a * ribs / 2)) ** .5 - .5) if rib else 0))
            p = Vector((rr * math.cos(a), rr * math.sin(a), z))
            for da, dz, size, amt in dents:
                d = (p - Vector((r * math.cos(da), r * math.sin(da), dz))).length
                if d < size:
                    k = (1 - d / size) ** 1.5 * amt; p.x -= math.cos(a) * k; p.y -= math.sin(a) * k
            V.append(p)
    for j in range(len(profile) - 1):
        for i in range(seg):
            a, b = j * seg + i, j * seg + (i + 1) % seg; faces.append((a, b, b + seg, a + seg))
    faces.append(tuple(range((len(profile) - 1) * seg, len(profile) * seg)))
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], faces); me.materials.append(m)
    return link(bpy.data.objects.new(name, me))

def tube(pts, radius, m):
    cu = bpy.data.curves.new('t', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = radius; cu.bevel_resolution = 6; cu.use_fill_caps = True
    s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts) - 1)
    for bp, p in zip(s.bezier_points, pts): bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cu.materials.append(m); return link(bpy.data.objects.new('t', cu))

def can(u, v, width_px, height_px, metal, turn):
    y = F * H / (v - HOR); R = width_px * y / F / 2 / 1.06; T = height_px * y / F
    if metal:
        m = mat('galv', (.34, .35, .35), .40, .85, grime=(.085, .07, .055), scale=4.5, bump=.3)
        body = [(R * .80, 0, False), (R * .86, T * .012, False), (R * .86, T * .06, False), (R * .83, T * .075, True), (R * .97, T * .70, True),
                (R * .99, T * .715, False), (R * 1.01, T * .73, False), (R * .985, T * .745, False), (R * .99, T * .775, False), (R * 1.015, T * .79, False),
                (R * 1.0, T * .83, False)]
        ribs, depth = 34, .045
    else:
        m = mat('plast', (.016, .017, .02), .5, grime=(.05, .045, .04), scale=3, bump=.1)
        body = [(R * .78, 0, False), (R * .83, T * .02, False), (R * .84, T * .06, True), (R * .96, T * .76, True), (R * .99, T * .775, False), (R * 1.0, T * .83, False)]
        ribs, depth = 16, .025
    dents = [(-math.pi / 2 + .25, T * .48, R * .9, R * .16), (-math.pi / 2 - .7, T * .25, R * .5, R * .08)] if metal else []
    lid = [(R * 1.05, T * .825, False), (R * 1.065, T * .845, False), (R * 1.05, T * .862, False), (R * .96, T * .875, False), (R * .80, T * .903, False),
           (R * .77, T * .895, False), (R * .50, T * .928, False), (R * .47, T * .922, False), (R * .16, T * .94, False)]
    parts = [lathe('body', body, m, ribs, depth, dents), lathe('lid', lid, m),
             tube([Vector((-R * .26, 0, T * .938)), Vector((-R * .17, 0, T * .995)), Vector((R * .17, 0, T * .995)), Vector((R * .26, 0, T * .938))], R * .045, m)]
    for sx in (-1, 1):                                                     # side handles
        parts.append(tube([Vector((sx * R * .98, 0, T * .74)), Vector((sx * R * 1.13, 0, T * .715)), Vector((sx * R * .97, 0, T * .66))], R * .03, m))
    piv = link(bpy.data.objects.new('can', None)); piv.location = ((u - 1280) * y / F, y, 0)
    for o in parts: o.parent = piv
    parts[1].rotation_euler = (math.radians(1.5), math.radians(-2.5), 0)   # lid not quite seated
    piv.rotation_euler.z = turn

can(748, 1179, 94, 153, True, .15)
can(836, 1178, 98, 154, False, -.4)
can(1934, 1121, 72, 127, True, 1.9)

# cobra-head lamp on the pole
LY = 37.9
steel = mat('steel', (.14, .135, .125), .45, .8, grime=(.06, .045, .03), scale=2.5, bump=.1)
tube([at(u, v, LY) for u, v in ((2176, 326), (2196, 300), (2232, 262), (2270, 237), (2308, 224))], 3.2 * LY / F, steel)
tube([at(2176, 308, LY), at(2176, 344, LY)], 5 * LY / F, steel)
sx = LY / F
head = lathe('head', [(.01, -44 * sx, False), (10 * sx, -40 * sx, False), (15 * sx, -26 * sx, False), (19 * sx, -2 * sx, False), (19.5 * sx, 14 * sx, False),
                      (17 * sx, 30 * sx, False), (10 * sx, 41 * sx, False), (.01, 45 * sx, False)], steel, seg=64)
head.location = at(2346, 214, LY); head.rotation_euler = (0, math.radians(90 - 14), 0)
for p in head.data.polygons: p.use_smooth = True
glass = mat('lens', (1, .7, .35), .25, emit=(1, .60, .22), strength=30)
lens = lathe('lens', [(.01, -9 * sx, False), (9 * sx, -7 * sx, False), (12 * sx, -2 * sx, False), (12.5 * sx, 0, False)], glass, seg=48)
lens.location = at(2353, 224, LY); lens.scale = (1.9, 1.0, 1.0); lens.rotation_euler = (0, math.radians(-14), 0)

exec(open('/Users/zak/src/site-redesign/street/fixtures.py').read())
me = bpy.data.meshes.new('g'); me.from_pydata([(-40, 5, 0), (40, 5, 0), (40, 60, 0), (-40, 60, 0)], [], [(0, 1, 2, 3)])
g = link(bpy.data.objects.new('g', me)); g.is_shadow_catcher = True; me.materials.append(mat('gr', (.12, .1, .09), .8))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
nt = w.node_tree; tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(tc.outputs['Generated'], sep.inputs[0]); mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -1
nt.links.new(sep.outputs['Z'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], rp.inputs['Fac'])
e = rp.color_ramp.elements; e[0].position = .35; e[0].color = (.07, .055, .045, 1); e[1].position = .52; e[1].color = (.20, .14, .11, 1)
rp.color_ramp.elements.new(.66).color = (.20, .21, .26, 1); rp.color_ramp.elements.new(1.0).color = (.16, .19, .30, 1)
bg = nt.nodes['Background']; nt.links.new(rp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.5
def area(loc, energy, color, size):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = energy; l.color = color; l.size = size
    o = link(bpy.data.objects.new('a', l)); o.location = loc; return o
area((-1.5, 26, 4.2), 130, (1, .66, .34), .6)        # spill from the porch lantern
area((14, 36, 11.0), 1100, (1, .50, .17), .7)       # the streetlamp itself

cam = bpy.data.cameras.new('c'); cam.sensor_width = 36; cam.lens = F * 36 / 2560; cam.shift_y = (HOR - 720) / 2560
co = link(bpy.data.objects.new('c', cam)); sc.camera = co; co.location = (0, 0, H); co.rotation_euler = (math.pi / 2, 0, 0)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 160; sc.cycles.use_denoising = True; sc.cycles.filter_width = 1.8
pref = bpy.context.preferences.addons['cycles'].preferences; pref.compute_device_type = 'METAL'; pref.get_devices()
for d in pref.devices: d.use = True
sc.cycles.device = 'GPU'; sc.render.resolution_x = 2560; sc.render.resolution_y = 1440; sc.render.film_transparent = True
sc.render.image_settings.color_mode = 'RGBA'; sc.view_settings.view_transform = 'AgX'
import os, sys
if os.environ.get('SAVE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVE']); sys.exit(0)
sc.render.filepath = '/Users/zak/src/site-redesign/street/statics.png'; bpy.ops.render.render(write_still=True)
