"""a late-autumn ginkgo that sways in a seamless loop.  blender -b -P tree.py -- [frame,..]  ->  tree/f###.png + meta.json"""
import bpy, math, random, json, os, sys
from mathutils import Vector, Matrix, Quaternion
F, HOR, H = 2844.0, 1050.0, 1.4
N, FPS, RES = 48, 12, 1920
OUT = "/Users/zak/src/site-redesign/street/tree"; os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; rnd = random.Random(11)
def link(o): sc.collection.objects.link(o); return o
def mat(name, base, rough):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough; return m
bark = mat('bark', (.045, .036, .029), .9)
LEAF = [mat('l%d' % i, c, .65) for i, c in enumerate([(.30, .19, .022), (.24, .17, .028), (.14, .13, .03), (.20, .11, .018)])]
BASE = Vector(((1855 - 1280) * 33.2 / F, 33.2, 0))

def pivot(at, parent=None, parent_at=Vector()):
    e = link(bpy.data.objects.new('p', None)); e.location = at - parent_at; e.parent = parent; return e
def limb(pts, r0, r1, parent, origin):
    cu = bpy.data.curves.new('w', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 1; cu.bevel_resolution = 3; cu.use_fill_caps = True
    s = cu.splines.new('POLY'); s.points.add(len(pts) - 1)
    for i, (sp, p) in enumerate(zip(s.points, pts)):
        sp.co = (*(p - origin), 1); sp.radius = r0 + (r1 - r0) * i / (len(pts) - 1)
    cu.materials.append(bark); o = link(bpy.data.objects.new('w', cu)); o.parent = parent
def wander(start, direction, length, n, lift, jit):
    pts, d, p = [start], direction.normalized(), start
    for i in range(n):
        d = (d + Vector((rnd.uniform(-jit, jit), rnd.uniform(-jit, jit), rnd.uniform(-jit, jit) + lift))).normalized()
        p = p + d * (length / n); pts.append(p)
    return pts

def fan():                                  # ginkgo leaf: petiole at origin, blade spread along +Y
    out = [(0, 0)]
    for k in range(9):
        a = math.radians(-64 + 16 * k); r = 1.0 if k != 4 else .66
        r *= 1 + .05 * math.sin(k * 2.7); out.append((r * math.sin(a), r * math.cos(a)))
    return out
FAN = fan()
class Leaves:
    def __init__(self): self.V, self.F, self.M = [], [], []
    def cluster(self, p, n):
        for _ in range(n):
            size = rnd.uniform(.075, .12)
            droop = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1.3, .4))).normalized()
            side = droop.orthogonal().normalized(); side.rotate(Quaternion(droop, rnd.uniform(0, 6.28)))
            stem = p + droop * rnd.uniform(.02, .07); i0 = len(self.V)
            for x, y in FAN: self.V.append(stem + side * (x * size) + droop * (y * size))
            self.F.append(tuple(range(i0, i0 + len(FAN)))); self.M.append(rnd.choices(range(4), (5, 4, 2, 1))[0])
    def make(self, parent, origin):
        me = bpy.data.meshes.new('lv'); me.from_pydata([v - origin for v in self.V], [], self.F)
        for m in LEAF: me.materials.append(m)
        for p, i in zip(me.polygons, self.M): p.material_index = i
        o = link(bpy.data.objects.new('lv', me)); o.parent = parent

root = pivot(BASE)
trunk = wander(BASE, Vector((0, 0, 1)), 8.4, 14, .25, .035)
limb(trunk, .135, .018, root, BASE)
def trunk_at(z):
    for a, b in zip(trunk, trunk[1:]):
        if a.z <= z <= b.z: return a.lerp(b, (z - a.z) / (b.z - a.z))
    return trunk[-1]
movers = [(root, Vector((0, 1, 0)), .25, 0.0, 1)]
NB = 23
for i in range(NB):
    t = i / (NB - 1); z = 2.5 + t * 5.4; base = trunk_at(z)
    az = i * 2.39996 + rnd.uniform(-.3, .3); el = math.radians(rnd.uniform(22, 48) + 20 * t)
    d = Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el)))
    length = (2.95 - 1.9 * t) * rnd.uniform(.85, 1.15)
    pts = wander(base, d, length, 7, .09, .13)
    bp = pivot(base, root, BASE); limb(pts, .05 * (1 - .5 * t), .006, bp, base)
    axis = d.cross(Vector((0, 0, 1))).normalized()
    movers.append((bp, axis, rnd.uniform(.8, 1.6), rnd.uniform(0, 6.28), 1))
    groups = [Leaves() for _ in range(3)]
    for j in range(2, len(pts)):
        for _ in range(2 if j < len(pts) - 1 else 3):
            td = (pts[j] - pts[j - 1]).normalized() + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.4, .9)))
            tw = wander(pts[j], td, rnd.uniform(.25, .75) * (1 - .4 * t), 4, .05, .2)
            limb(tw, .011, .003, bp, base)
            g = rnd.choice(groups)
            for q in tw[1:]:
                if rnd.random() < .85: g.cluster(q, rnd.randint(2, 5))
    for g in groups:
        lp = pivot(base, bp, base); g.make(lp, base)
        movers.append((lp, Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))).normalized(), rnd.uniform(.25, .6), rnd.uniform(0, 6.28), 3))
for o, *_ in movers: o.rotation_mode = 'AXIS_ANGLE'
def pose(f):
    w = 2 * math.pi * f / N
    for o, axis, deg, phase, cycles in movers:
        gust = 1 + .35 * math.sin(w + 1.1)
        o.rotation_axis_angle = (math.radians(2.3 * deg * gust * (math.sin(cycles * w + phase) + .3 * math.sin(2 * cycles * w + 2 * phase))), *axis)

me = bpy.data.meshes.new('g'); me.from_pydata([(-40, 5, 0), (40, 5, 0), (40, 37, 0), (-40, 37, 0)], [], [(0, 1, 2, 3)])
g = link(bpy.data.objects.new('g', me)); g.is_shadow_catcher = True; me.materials.append(mat('gr', (.12, .1, .09), .8))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes['Background']; bg.inputs['Color'].default_value = (.17, .17, .23, 1); bg.inputs['Strength'].default_value = 1.6
l = bpy.data.lights.new('na', 'AREA'); l.energy = 1100; l.color = (1, .52, .18); l.size = .7
o = link(bpy.data.objects.new('na', l)); o.location = (13.5, 35, 10.5); o.rotation_euler = Vector((-6, -1.5, -5)).to_track_quat('-Z', 'Y').to_euler()

cam = bpy.data.cameras.new('c'); cam.sensor_width = 36; cam.lens = F * 36 / 2560; cam.shift_y = (HOR - 720) / 2560
co = link(bpy.data.objects.new('c', cam)); sc.camera = co; co.location = (0, 0, H); co.rotation_euler = (math.pi / 2, 0, 0)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True
pref = bpy.context.preferences.addons['cycles'].preferences; pref.compute_device_type = 'METAL'; pref.get_devices()
for d in pref.devices: d.use = True
sc.cycles.device = 'GPU'; r = sc.render; r.use_persistent_data = True; r.resolution_x = RES; r.resolution_y = RES * 9 // 16
r.film_transparent = True; r.image_settings.color_mode = 'RGBA'; sc.view_settings.view_transform = 'AgX'
BOX = (1520, 250, 2180, 1200)               # crop, in 2560x1440 photo pixels
r.use_border = True; r.use_crop_to_border = True
r.border_min_x, r.border_max_x = BOX[0] / 2560, BOX[2] / 2560; r.border_min_y, r.border_max_y = 1 - BOX[3] / 1440, 1 - BOX[1] / 1440
frames = [int(v) for v in sys.argv[sys.argv.index("--") + 1].split(",")] if "--" in sys.argv else range(N)
for f in frames:
    pose(f); r.filepath = f"{OUT}/f{f:03d}.png"; bpy.ops.render.render(write_still=True)
json.dump({"n": N, "fps": FPS, "res": [RES, RES * 9 // 16], "x": int(r.border_min_x * RES) / RES, "y": int((1 - r.border_max_y) * r.resolution_y) / r.resolution_y}, open(OUT + "/meta.json", "w"))
