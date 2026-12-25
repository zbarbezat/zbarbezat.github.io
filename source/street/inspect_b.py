import bpy, sys, math, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open("/Users/zak/src/site-redesign/street/carlib_b.py").read())
bpy.ops.import_scene.gltf(filepath="/Users/zak/src/site-redesign/models/camry_b/scene.gltf")
from mathutils import Vector
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
for o in meshes:
    m = o.matrix_world.copy(); o.parent = None; o.data = o.data.copy(); o.data.transform(m); o.matrix_world = mathutils.Matrix.Identity(4)
for o in meshes: print("OBJ", o.name, [x.name for x in o.data.materials], len(o.data.polygons))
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
    sc.render.filepath = "/Users/zak/src/site-redesign/shots/carb_" + name + ".png"; bpy.ops.render.render(write_still=True)
