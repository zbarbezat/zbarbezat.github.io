"""Load the Camry: metres, Z up, nose toward -Y, tyres on z=0, centred. Exec'd by the render scripts."""
import bpy, math, mathutils
from mathutils import Vector, Matrix

def load_camry():
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath="/Users/zak/src/site-redesign/models/camry/scene.gltf")
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == 'MESH']
    fix = Matrix.Rotation(math.radians(-90), 4, 'X') @ Matrix.Scale(.01, 4)     # ~4.8 m long
    worlds = {o: o.matrix_world.copy() for o in meshes}
    for o in meshes:
        o.parent = None; o.data = o.data.copy(); o.data.transform(fix @ worlds[o]); o.matrix_world = Matrix.Identity(4)
    for o in new:
        if o.type != 'MESH': bpy.data.objects.remove(o)
    return meshes

def bounds(o):
    xs = [v.co for v in o.data.vertices]
    return Vector([min(c[i] for c in xs) for i in range(3)]), Vector([max(c[i] for c in xs) for i in range(3)])
