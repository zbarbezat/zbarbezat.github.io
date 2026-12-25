import bpy, sys, math, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open("/Users/zak/src/site-redesign/street/carlib.py").read())
meshes = load_camry()
pts = [Vector(c) for o in meshes for c in bounds(o)]
lo = [min(p[i] for p in pts) for i in range(3)]; hi = [max(p[i] for p in pts) for i in range(3)]
print("BOUNDS", lo, hi)
sc = bpy.context.scene
c = mathutils.Vector([(a + b) / 2 for a, b in zip(lo, hi)]); size = max(h - l for h, l in zip(hi, lo))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .65, .7, 1)
cam = bpy.data.cameras.new("c"); cam.type = 'ORTHO'; cam.ortho_scale = size * 1.1
co = bpy.data.objects.new("c", cam); sc.collection.objects.link(co); sc.camera = co
sun = bpy.data.lights.new("s", 'SUN'); sun.energy = 3; so = bpy.data.objects.new("s", sun); sc.collection.objects.link(so); so.rotation_euler = (.7, .3, .5)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 16; sc.render.resolution_x = 900; sc.render.resolution_y = 450
for name, d in [("x", (1, 0, 0)), ("q", (.7, -.7, .35))]:
    d = mathutils.Vector(d).normalized()
    co.location = c + d * size * 3; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = "/Users/zak/src/site-redesign/shots/car_" + name + ".png"; bpy.ops.render.render(write_still=True)
