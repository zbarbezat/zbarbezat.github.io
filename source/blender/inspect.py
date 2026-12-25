import bpy,os
from mathutils import Vector
AS="/Users/zak/src/site-redesign/blender/assets/models"
for m in sorted(os.listdir(AS)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with bpy.data.libraries.load(f"{AS}/{m}/{m}.blend") as (s,d): d.objects=list(s.objects)
    for o in d.objects: bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    ms=[o for o in d.objects if o.type=='MESH']
    pts=[o.matrix_world@Vector(c) for o in ms for c in o.bound_box]
    lo=[min(p[i] for p in pts) for i in range(3)]; hi=[max(p[i] for p in pts) for i in range(3)]
    print("M",m,"size",[round(hi[i]-lo[i],2) for i in range(3)],"min",[round(v,2) for v in lo],len(ms),[o.name for o in ms][:4])
