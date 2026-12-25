"""a seated MPFB (MakeHuman) driver, baked to a static mesh in car coordinates (nose -Y, driver's side +X)"""
import addon_utils, importlib
from mathutils import Vector, Matrix
def make_driver(mat, head_at=(.43, .16, 1.17)):
    addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
    HS = importlib.import_module("bl_ext.user_default.mpfb.services.humanservice").HumanService
    h = HS.create_human(); HS.add_builtin_rig(h, "default"); arm = h.parent
    # materials from the rest pose (T-ish pose, 1.66 m, feet at z=0)
    zs = [v.co.z for v in h.data.vertices]; top = max(zs); k = h.scale.z
    h.data.materials.clear()
    for m in (mat('coat', (.02, .026, .045), .8), mat('skin', (.23, .12, .08), .55), mat('hair', (.012, .008, .006), .6)):
        h.data.materials.append(m)
    hand_x = max(abs(v.co.x) for v in h.data.vertices) - .17 / k
    for p in h.data.polygons:
        c = p.center; z = c.z * k; top_m = top * k
        idx = 0
        if abs(c.x) > hand_x or z > top_m - .24: idx = 1
        if z > top_m - .075 or (z > top_m - .19 and c.y * k > .0): idx = 2
        p.material_index = idx
    bpy.context.view_layer.update()
    def aim(name, end, direction):
        pb = arm.pose.bones[name]; e = arm.pose.bones[end]
        bpy.context.view_layer.update()
        a = e.head - pb.head if end != name else pb.tail - pb.head
        q = a.normalized().rotation_difference(Vector(direction).normalized())
        pb.matrix = Matrix.Translation(pb.head) @ q.to_matrix().to_4x4() @ Matrix.Translation(-pb.head) @ pb.matrix
        bpy.context.view_layer.update()
    aim('spine05', 'neck01', (0, .22, 1))                       # leaning back into the seat
    aim('neck01', 'head', (0, -.12, 1))
    for s, x in (('L', 1), ('R', -1)):
        aim('upperleg01.' + s, 'lowerleg01.' + s, (x * .12, -1, .12))
        aim('lowerleg01.' + s, 'foot.' + s, (0, -.55, -.85))
        aim('upperarm01.' + s, 'lowerarm01.' + s, (x * .12, -.55, -.78))
        aim('lowerarm01.' + s, 'wrist.' + s, (-x * .10, -.93, .36))
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(h.evaluated_get(dg))
    M = h.matrix_world.copy(); me.transform(M)
    head = arm.matrix_world @ ((arm.pose.bones['head'].head + arm.pose.bones['head'].tail) / 2)
    me.transform(Matrix.Translation(Vector(head_at) - head))
    for o in (h, arm): bpy.data.objects.remove(o)
    for p in me.polygons: p.use_smooth = True
    return bpy.data.objects.new('driver', me)
