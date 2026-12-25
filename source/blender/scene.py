import bpy, bmesh, math, sys, random
from mathutils import Vector, Euler

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
OUT = ARGS[0] if ARGS else '/tmp/out.png'
RES = int(ARGS[1]) if len(ARGS) > 1 else 1600
SAMPLES = int(ARGS[2]) if len(ARGS) > 2 else 48
random.seed(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ---------- materials ----------
def principled(name, color, rough=.8, metal=0.0, emit=None, strength=0, spec=.4):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    b = n['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    try: b.inputs['Specular IOR Level'].default_value = spec
    except Exception: pass
    if emit is not None:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = strength
    return m

def srgb(h):
    h = h.lstrip('#'); r, g, b = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: ((c + .055) / 1.055) ** 2.4 if c > .04045 else c / 12.92
    return (f(r), f(g), f(b))

MATS = {}
def M(key, hexcol=None, **kw):
    if key not in MATS:
        MATS[key] = principled(key, srgb(hexcol), **kw)
    return MATS[key]

def add_bump(m, scale=40, strength=.15, kind='noise'):
    n = m.node_tree.nodes; l = m.node_tree.links
    b = n['Principled BSDF']
    t = n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = scale; t.inputs['Detail'].default_value = 8
    bm = n.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = strength
    l.new(t.outputs['Fac'], bm.inputs['Height']); l.new(bm.outputs['Normal'], b.inputs['Normal'])

def brick_mat(name, c1, c2, mortar='#c9c2b0', scale=3.2):
    m = principled(name, srgb(c1), rough=.9)
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping')
    br = n.new('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value = (*srgb(c1), 1); br.inputs['Color2'].default_value = (*srgb(c2), 1)
    br.inputs['Mortar'].default_value = (*srgb(mortar), 1)
    br.inputs['Scale'].default_value = scale; br.inputs['Mortar Size'].default_value = .018
    br.inputs['Brick Width'].default_value = .5; br.inputs['Row Height'].default_value = .125
    br.inputs['Bias'].default_value = 0
    mp.inputs['Rotation'].default_value = (math.pi/2, 0, 0)
    l.new(tc.outputs['Object'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], br.inputs['Vector'])
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3; nz.inputs['Detail'].default_value = 6
    mix = n.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = .35
    l.new(br.outputs['Color'], mix.inputs['A']); l.new(nz.outputs['Color'], mix.inputs['B'])
    sep = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'], sep.inputs['Vector'])
    mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0; mr.inputs['From Max'].default_value = 2.4; mr.inputs['To Min'].default_value = .45; mr.inputs['To Max'].default_value = 1.0
    l.new(sep.outputs['Z'], mr.inputs['Value'])
    dirt = n.new('ShaderNodeMix'); dirt.data_type = 'RGBA'; dirt.blend_type = 'MULTIPLY'; dirt.inputs['Factor'].default_value = 1
    nz2 = n.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 1.4; nz2.inputs['Detail'].default_value = 10
    l.new(mix.outputs['Result'], dirt.inputs['A']); l.new(mr.outputs['Result'], dirt.inputs['B'])
    l.new(dirt.outputs['Result'], b.inputs['Base Color'])
    bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .6; bump.inputs['Distance'].default_value = .02
    inv = n.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1
    l.new(br.outputs['Fac'], inv.inputs[1]); l.new(inv.outputs['Value'], bump.inputs['Height'])
    l.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m

def wood_mat(name, c1, c2, rough=.45):
    m = principled(name, srgb(c1), rough=rough)
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); w = n.new('ShaderNodeTexWave')
    w.wave_type = 'BANDS'; w.inputs['Scale'].default_value = 7; w.inputs['Distortion'].default_value = 6; w.inputs['Detail'].default_value = 3
    ramp = n.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*srgb(c1), 1); ramp.color_ramp.elements[1].color = (*srgb(c2), 1)
    l.new(tc.outputs['Object'], w.inputs['Vector']); l.new(w.outputs['Fac'], ramp.inputs['Fac']); l.new(ramp.outputs['Color'], b.inputs['Base Color'])
    return m

# ---------- geometry helpers ----------
def finish(o, mat, bevel=.025, shade=False):
    o.data.materials.append(mat)
    if bevel:
        bv = o.modifiers.new('b', 'BEVEL'); bv.width = bevel; bv.segments = 2; bv.limit_method = 'ANGLE'
    if not shade: pass
    return o

def box(size, loc, mat, bevel=.025, rot=None, name='box'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if rot: o.rotation_euler = rot
    return finish(o, mat, bevel)

def cyl(r, h, loc, mat, rot=None, verts=32, rt=None, bevel=0):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=(rt if rt is not None else r), depth=h, location=loc)
    o = bpy.context.active_object
    if rot: o.rotation_euler = rot
    bpy.ops.object.shade_smooth()
    return finish(o, mat, bevel)

def sph(r, loc, mat, scale=(1, 1, 1), seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.active_object; o.scale = scale
    bpy.ops.object.shade_smooth(); o.data.materials.append(mat); return o

def poly_extrude(pts, depth, loc, mat, rot=(math.pi / 2, 0, 0), bevel=.012):
    me = bpy.data.meshes.new('p'); o = bpy.data.objects.new('p', me); sc.collection.objects.link(o)
    bm = bmesh.new(); vs = [bm.verts.new((x, 0, z)) for x, z in pts]; bm.faces.new(vs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    sol = o.modifiers.new('s', 'SOLIDIFY'); sol.thickness = depth; sol.offset = 0
    o.location = loc; o.data.materials.append(mat)
    if bevel:
        bv = o.modifiers.new('b', 'BEVEL'); bv.width = bevel; bv.segments = 2
    for p in o.data.polygons: p.use_smooth = True
    return o


import os
AS = "/Users/zak/src/site-redesign/blender/assets"
def tex_mat(tid, scale=.5, tint=None, rough_k=1.0, bump=1.0, box_blend=.15):
    m = bpy.data.materials.new('T_' + tid); m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    l.new(tc.outputs['Object'], mp.inputs['Vector'])
    def img(kind, cs):
        p = os.path.join(AS, 'tex', tid, kind + '.jpg')
        node = n.new('ShaderNodeTexImage'); node.image = bpy.data.images.load(p); node.image.colorspace_settings.name = cs
        node.projection = 'BOX'; node.projection_blend = box_blend; node.interpolation = 'Smart'
        l.new(mp.outputs['Vector'], node.inputs['Vector']); return node
    d = img('diff', 'sRGB'); r = img('rough', 'Non-Color'); nm = img('nor', 'Non-Color')
    col = d.outputs['Color']
    if tint is not None:
        mx = n.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs['Factor'].default_value = 1
        mx.inputs['B'].default_value = (*srgb(tint), 1); l.new(col, mx.inputs['A']); col = mx.outputs['Result']
    l.new(col, b.inputs['Base Color'])
    rm = n.new('ShaderNodeMath'); rm.operation = 'MULTIPLY'; rm.inputs[1].default_value = rough_k
    l.new(r.outputs['Color'], rm.inputs[0]); l.new(rm.outputs['Value'], b.inputs['Roughness'])
    nmn = n.new('ShaderNodeNormalMap'); nmn.inputs['Strength'].default_value = bump
    l.new(nm.outputs['Color'], nmn.inputs['Color']); l.new(nmn.outputs['Normal'], b.inputs['Normal'])
    return m

def load_model(mid, loc, rotz=0, height=None, width=None):
    p = os.path.join(AS, 'models', mid, mid + '.blend')
    before = set(bpy.data.images.keys())
    with bpy.data.libraries.load(p, link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = [o for o in dst.objects if o is not None]
    for im in bpy.data.images:
        if im.name not in before and im.filepath.startswith('//'):
            im.filepath = os.path.join(AS, 'models', mid, im.filepath[2:]); 
    em = bpy.data.objects.new(mid, None); sc.collection.objects.link(em)
    for o in objs:
        sc.collection.objects.link(o)
        if o.parent is None: o.parent = em
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == 'MESH' for c in o.bound_box]
    if pts:
        zmin = min(v.z for v in pts); zmax = max(v.z for v in pts); xs = [v.x for v in pts]; ys = [v.y for v in pts]
        h = zmax - zmin; w_ = max(max(xs) - min(xs), max(ys) - min(ys))
        s = (height / h) if height else (width / w_)
        em.scale = (s, s, s); em.rotation_euler = (0, 0, rotz); em.location = (loc[0], loc[1], loc[2] - zmin * s)
    return em

# ---------- scene ----------
FH, W, D = 2.4, 6.0, 3.4
YS = D/5.0
def Y(v): return v*YS
cream = M('cream', '#efe7d2', rough=.9); add_bump(cream, 60, .06)
trim = M('trim', '#f4efe2', rough=.7)
cornice_m = tex_mat('painted_plaster_wall', .3, tint='#e9dfc6')
conc = tex_mat('concrete_pavement', .3)
slab_m = tex_mat('concrete_pavement', .22, tint='#d8d2c4')
asph = tex_mat('asphalt_01', .25)
glass = principled('glass', srgb('#2d4a86'), rough=.04, metal=.1, emit=srgb('#476fc0'), strength=.35, spec=.9)
glass_lit = principled('glass_lit', srgb('#ffe3a0'), rough=.3, emit=srgb('#ffcf6b'), strength=3.5)
brick_a = tex_mat('red_brick', .45, bump=1.2)
brick_b = tex_mat('red_brick_03', .4, bump=1.2)
brick_c = tex_mat('brick_wall_001', .4, tint='#b8a79a', bump=1.0)
stucco = tex_mat('painted_plaster_wall', .35, tint='#d9c9a2')
door_green = M('doorG', '#2a5a45', rough=.5); door_brown = M('doorB', '#7a3d25', rough=.45)
wood_d = wood_mat('woodD', '#4a2e1e', '#6b4429'); wood_l = wood_mat('woodL', '#a87b4f', '#c49a68', .5)
iron = M('iron', '#1d1d22', rough=.5, metal=.8)
leaf = M('leaf', '#3f6b2f', rough=.6); add_bump(leaf, 60, .8)
bark = M('bark', '#6a5845', rough=.95); add_bump(bark, 20, .5)
rooms = {3: '#f2dd9a', 2: '#e2b898', 1: '#b9cdb0', 0: '#d9bdb8'}
room_m = {k: tex_mat('painted_plaster_wall', .35, tint=v, rough_k=1.0, bump=.6) for k, v in rooms.items()}
floor_m = tex_mat('wood_floor', .3, tint='#e0c8a0')
roof_m = tex_mat('bitumen', .3)

# slab + street
box((26, 11, .5), (0, 0, -.25), slab_m, .1, name='slab')
box((26, 2.6, .1), (0, -3.9, .04), conc, .03, name='sidewalk')
for sx in range(-12, 13, 2):
    box((.04, 2.6, .02), (sx + .0, -3.9, .1), M('joint', '#7d7a70', rough=1), 0)
box((26, 3.2, .06), (0, -7.6, .01), asph, .02, name='street')

# floors / cutaway house
for i in range(4):
    z0 = i * FH
    sb = 0 if i == 0 else .9
    box((W, D - sb, .22), (0, sb / 2, z0 + .11), cream, .03, name='slab%d' % i)
    box((W, .22, FH), (0, D / 2 - .11, z0 + FH / 2), brick_a, .03, name='back%d' % i)
    box((W - .5, .02, FH - .3), (0, D / 2 - .24, z0 + FH / 2 + .05), room_m[i], 0)
    for sx in (-1, 1):
        box((.22, D, FH), (sx * (W / 2 - .11), 0, z0 + FH / 2), brick_a, .03, name='side%d' % i)
        box((.02, D - .4, FH - .3), (sx * (W / 2 - .24), 0, z0 + FH / 2 + .05), room_m[i], 0)
    box((W - .5, D - .3, .02), (0, 0, z0 + .23), floor_m, 0)           # floor finish
    box((W - .5, .06, .12), (0, D / 2 - .3, z0 + .28), trim, .01)           # skirting

# roof + cornice
zt = 4 * FH
box((W + .5, D + .4, .3), (0, 0, zt + .15), cornice_m, .06, name='roof')
box((W + .9, D + .8, .16), (0, 0, zt + .38), cornice_m, .05); box((W + .5, D + .4, .02), (0, 0, zt + .47), roof_m, 0)
for k in range(15):
    box((.2, .18, .18), (-W / 2 - .3 + k * (W + .6) / 14, -D / 2 - .2, zt - .05), cornice_m, .03)

# ---- floor 3: work
z = 3 * FH
box((2.4, .9, .1), (-1.2, Y(1.5), z + .95), wood_d, .03); [box((.1, .8, .1), (x, 1.15 if False else 1.5, z + .55), wood_d, .02) for x in (-2.3, -.1)]
cyl(.11, .2, (-.15, Y(1.4), z + 1.1), trim, verts=24)
cyl(.012, .8, (-1.3, .6, z + 2.0), iron); cone_m = principled('shade', srgb('#fff3c0'), emit=srgb('#ffe3a0'), strength=2)
cyl(.4, .3, (-1.3, .6, z + 1.65), cone_m, rt=.12)
box((1.3, .06, 1.3), (1.5, D / 2 - .3, z + 1.4), trim, .03); box((1.14, .04, 1.14), (1.5, D / 2 - .33, z + 1.4), glass, 0)
box((.04, .06, 1.14), (1.5, D / 2 - .37, z + 1.4), trim, 0); box((1.14, .06, .04), (1.5, D / 2 - .37, z + 1.4), trim, 0)
for (x, zz, c) in [(-2.5, 1.9, '#e4bfa3'), (-2.2, 1.55, '#b9cfe9'), (-2.45, 1.45, '#f1e28a')]:
    box((.28, .01, .28), (x, D / 2 - .26, z + zz), M('post' + c, c, rough=.9), 0)
box((1.8, .02, 1.2), (-1.3, .3, z + .245), M('rug3', '#7f8fb8', rough=1), 0)

# ---- floor 2: music
z = 2 * FH
amp = M('amp', '#25252e', rough=.85); grille = M('grille', '#d8cda0', rough=1); add_bump(grille, 140, .6)
box((1.5, .7, 1.0), (-1.9, Y(1.7), z + .75), amp, .05); box((1.3, .02, .55), (-1.9, Y(1.34), z + .7), grille, 0)
for k in range(4): cyl(.05, .04, (-2.4 + k * .32, Y(1.34), z + 1.05), M('chrome', '#cfcfd4', rough=.2, metal=1), rot=(math.pi / 2, 0, 0))
box((.9, .6, .14), (.4, Y(1.6), z + .31), M('pedal', '#d9733f', rough=.4), .05)
for k in range(3): cyl(.055, .05, (.1 + k * .3, Y(1.55), z + .4), M('chrome', '#cfcfd4', rough=.2, metal=1))
# Jazzmaster hung on the back wall
gwood = wood_mat('ash', '#caa26a', '#e2c28b', .3)
body = [(0, 0), (20, -3), (32, -15), (38, -34), (35, -50), (28, -58), (24, -66), (30, -78), (32, -92), (24, -100), (12, -103), (6, -100), (-6, -100), (-14, -108), (-23, -113), (-32, -105), (-34, -88), (-30, -72), (-29, -58), (-40, -44), (-43, -24), (-35, -8), (-18, -1)]
S = .0125
gx, gy, gz = 1.5, D / 2 - .42, z + .6
pts = [(-x * S, -y * S) for x, y in body]
g1 = poly_extrude(pts, .09, (gx, gy, gz), gwood, rot=(0, 0, 0))
pg = [(-1, -10), (18, -14), (29, -32), (26, -48), (19, -58), (24, -70), (28, -86), (20, -95), (8, -97), (-8, -97), (-16, -102), (-24, -96), (-26, -82), (-22, -70), (-24, -58), (-33, -46), (-35, -26), (-26, -13)]
poly_extrude([(-x * S, -y * S) for x, y in pg], .01, (gx, gy - .09, gz), M('pg', '#f1ead6', rough=.4), rot=(0, 0, 0), bevel=0)
box((.085, .03, .95), (gx, gy, gz + 1.7), M('neck', '#5a3a2a', rough=.5), .01)
box((.17, .03, .33), (gx, gy, gz + 2.3), gwood, .03)
for (a, bb) in [(-12, -90), (-12, -68)]:
    box((.33, .02, .115), (gx - 1 * S * (a + 13), gy - .115, gz + (-bb - 4.5) * S), M('pk', '#f1ead6', rough=.5), .01)
box((.28, .02, .2), (gx + .0, gy - .105, gz + .35), M('trem', '#cfd3d8', rough=.2, metal=1), .01)
# string lights
for k in range(7):
    x = -2.7 + k * .9; zz = z + 2.0 + .1 * math.sin(k * 1.3)
    sph(.06, (x, Y(2.0), zz), principled('bulb', srgb('#fff1b8'), emit=srgb('#ffdc82'), strength=8))
box((1.7, .02, 1.2), (-.3, .3, z + .245), M('rug2', '#a54f3a', rough=1), 0)

# ---- floor 1: writing
z = 1 * FH
for zz in (1.0, 1.75): box((1.9, .6, .08), (-1.9, Y(2.0), z + zz), wood_d, .02)
bk = ['#a65a45', '#4f6f5a', '#e8dcb2', '#7f6a8a', '#c9a24a']
for k, c in enumerate(bk):
    h = .3 + .08 * (k % 3); box((.17, .42, h), (-2.6 + k * .22, Y(2.0), z + 1.04 + h / 2), M('bk' + c, c, rough=.8), .012)
for k, c in enumerate(bk[::-1]):
    h = .32 + .07 * (k % 2); box((.17, .42, h), (-2.6 + k * .22, Y(2.0), z + 1.79 + h / 2), M('bk' + c, c, rough=.8), .012)
box((2.1, .95, .1), (1.3, Y(1.5), z + .95), wood_d, .03); [box((.1, .8, .1), (x, Y(1.5), z + .5), wood_d, .02) for x in (.3, 2.3)]
box((.8, .55, .02), (1.1, Y(1.45), z + 1.03), M('paper', '#fffaf0', rough=.9), 0, rot=(0, 0, .2))
box((1.0, .05, .75), (1.8, D / 2 - .3, z + 1.9), trim, .02); box((.86, .02, .6), (1.8, D / 2 - .34, z + 1.9), M('art', '#e8dcb2', rough=1), 0)
cyl(.22, .32, (2.5, Y(1.4), z + 1.3), M('pot', '#a65a45', rough=.8), rt=.16)
for (a, b2, c2, r) in [(0, 0, .45, .2), (.16, .08, .6, .18), (-.16, -.06, .55, .17)]:
    sph(r, (2.5 + a, 1.4 + b2, z + 1.3 + c2), leaf, scale=(1, 1, 1.3))
box((1.9, .02, 1.3), (-.3, .3, z + .245), M('rug1', '#5f7a66', rough=1), 0)

# ---- floor 0: contact
z = 0
dm = M('doorIn', '#8a4a2f', rough=.45)
box((1.4, .1, 1.9), (0, D / 2 - .32, z + 1.22), dm, .04)
cyl(.7, .1, (0, D / 2 - .32, z + 2.17), dm, rot=(math.pi / 2, 0, 0), verts=40)
for (px, pz) in [(-.28, 1.0), (.28, 1.0), (-.28, 1.65), (.28, 1.65)]:
    box((.42, .04, .5), (px, D / 2 - .38, z + pz), M('panel', '#6e3a24', rough=.5), .015)
sph(.05, (.5, D / 2 - .4, z + 1.1), M('brass', '#d4a44a', rough=.25, metal=1))
box((1.2, .6, .02), (0, .8, z + .245), M('mat', '#5a4a3a', rough=1), 0)
box((1.1, .05, .75), (-2.0, D / 2 - .3, z + 1.5), trim, .02); box((.95, .02, .6), (-2.0, D / 2 - .34, z + 1.5), M('env', '#f4efe2', rough=.9), 0)
cyl(.025, 1.35, (1.6, Y(1.6), z + .9), M('stem', '#4f8f3f', rough=.7))
cyl(.26, .05, (1.6, Y(1.6), z + 1.6), M('seed', '#4a2f1c', rough=.9), rot=(math.pi / 2, 0, 0))
for k in range(14):
    a = k / 14 * math.tau
    box((.12, .02, .36), (1.6 + math.cos(a) * .42, 1.58, z + 1.6 + math.sin(a) * .42), M('pet', '#e8b52e', rough=.7), .02, rot=(0, a - math.pi / 2, 0))
cyl(.3, .45, (1.6, Y(1.6), z + .5), M('pot', '#a65a45', rough=.8), rt=.24)

# ---- neighbours
def neighbour(x, h, bm, lit):
    box((4, D, h), (x, 0, h / 2), bm, .05)
    box((4.4, D + .4, .3), (x, 0, h + .15), cornice_m, .05); box((4.3, D + .3, .02), (x, 0, h + .31), roof_m, 0)
    for k in range(11): box((.2, .16, .16), (x - 2 + k * .4, -D / 2 - .15, h - .05), cornice_m, .03)
    rows = int((h - 1.6) // 2.3)
    for r in range(rows):
        for i, wx in enumerate((-.95, .95)):
            zz = 2.5 + r * 2.3
            L = (r * 2 + i) in lit
            box((.78, .06, 1.22), (x + wx, -D / 2 + .03, zz + .1), glass_lit if L else glass, 0)
            fx, fz = x + wx, zz + .1
            for (sx, sz, px, pz) in [(.95, .09, 0, .66), (.95, .09, 0, -.66), (.09, 1.4, .43, 0), (.09, 1.4, -.43, 0), (.05, 1.22, 0, 0), (.78, .05, 0, .02)]:
                box((sx, .1, sz), (fx + px, -D / 2 - .02, fz + pz), trim, .01)
            box((1.12, .12, .1), (fx, -D / 2 - .03, fz + .78), trim, .015)
            box((1.1, .24, .08), (x + wx, -D / 2 - .1, zz - .66), trim, .02)
    dc = [door_green, door_brown][int(abs(x)) % 2]
    box((1.0, .1, 1.9), (x, -D / 2 - .01, .95 + .05), dc, .03); box((1.2, .14, .1), (x, -D / 2 - .03, 2.0), trim, .02)
    for s in range(3): box((1.3 + .2 * s, .5, .15), (x, -D / 2 - .4 - s * .22 * 0, .075 + .15 * (2 - s) * 0 + .0), conc, .02) if False else None
neighbour(-5, 7.6, brick_a, [3]); neighbour(5, 6.8, brick_b, [1, 4]); neighbour(-9, 5.8, stucco, [0]); neighbour(9, 5.2, brick_c, [2])
# stoop
for s in range(3): box((1.4 - s * .1, .45, .16), (0, -D / 2 - .45 - s * .0, .08 + s * .0), conc, .02) if False else None
for s in range(3): box((1.5, .4, .15), (0, -D / 2 - .25 - (2 - s) * .4, .075 + s * 0), conc, .02)

# trees
def tree(x, y, s):
    cyl(.18 * s, 2.2 * s, (x, y, 1.1 * s), bark, rt=.12 * s)
    for (a, b, c, r) in [(0, 0, 2.7, 1.1), (.7, .2, 2.3, .8), (-.7, -.1, 2.4, .85), (.1, .5, 3.3, .75)]:
        o = sph(r * s, (x + a * s, y + b * s, c * s), leaf, seg=24)
        d = o.modifiers.new('d', 'DISPLACE'); t = bpy.data.textures.new('tn', 'CLOUDS'); t.noise_scale = .22; d.texture = t; d.strength = .35 * s
tree(-12.3, -4.2, 1.0); tree(12.3, -4.2, .9)


# ---------- extra scene dressing ----------
paint = lambda k, c, r=.35, m=0: M(k, c, rough=r, metal=m)
glass_d = principled('glassD', srgb('#16203a'), rough=.03, metal=.2, spec=1)
tyre = M('tyre', '#101012', rough=.8)
def car(x, y, color):
    cm = paint('car' + color, color, .25, .3)
    box((4.5, 1.9, .75), (x, y, .62), cm, .28)
    box((2.4, 1.7, .62), (x - .25, y, 1.2), cm, .26)
    box((2.3, 1.74, .42), (x - .25, y, 1.22), glass_d, .12)
    for dx in (-1.45, 1.45):
        for dy in (-.93, .93):
            cyl(.4, .3, (x + dx, y + dy, .4), tyre, rot=(math.pi / 2, 0, 0)); cyl(.22, .32, (x + dx, y + dy, .4), M('rim', '#b8bcc4', rough=.3, metal=1), rot=(math.pi / 2, 0, 0))
    for dy in (-.6, .6): box((.06, .3, .16), (x + 2.25, y + dy, .7), principled('hl', srgb('#fff4d0'), emit=srgb('#ffe8a8'), strength=20), 0)
    for dy in (-.6, .6): box((.06, .3, .14), (x - 2.25, y + dy, .72), principled('tl', srgb('#aa1c18'), emit=srgb('#ff2a20'), strength=6), 0)

load_model('classic_laptop', (-1.2, Y(1.35), 3 * FH + 1.0), math.radians(180), width=.9)
load_model('desk_lamp_arm_01', (.0, Y(1.5), 3 * FH + 1.0), math.radians(200), height=.75)
load_model('wooden_bookshelf_worn', (-2.2, Y(2.0), 1 * FH + .23), math.radians(180), height=2.0)
load_model('decorative_book_set_01', (1.0, Y(1.5), 1 * FH + 1.0), math.radians(160), width=.7)
load_model('planter_box_01', (2.3, Y(1.3), 0 + .23), 0, width=.9)
# street lamps
for lx in (-7.8, 7.8):
    cyl(.07, 5.2, (lx, -5.1, 2.6), iron); box((1.0, .1, .1), (lx + .5, -5.1, 5.2), iron, .02)
    sph(.18, (lx + 1.0, -5.1, 5.1), principled('lamp', srgb('#fff2cc'), emit=srgb('#ffd98a'), strength=60))
# hydrant
load_model('fire_hydrant', (-1.9, -5.0, 0), 0.3, height=.85)
# iron railing on the stoop
for sx in (-.85, .85):
    for k in range(5): cyl(.015, .8, (sx, -D / 2 - .25 - k * .17, .55 + (2 - k * .1) * 0), iron)
    box((.04, .9, .04), (sx, -D / 2 - .6, .95), iron, .01)
# front-room extras: chair at the desk, second shelf, hanging plant
z = 3 * FH
box((.55, .5, .08), (-1.6, Y(.7), z + .62), M('chair', '#2c3f6b', rough=.7), .03); box((.55, .08, .6), (-1.6, Y(.45), z + .92), M('chair', '#2c3f6b', rough=.7), .03)
for dx in (-.2, .2):
    for dy in (-.2, .2): cyl(.02, .4, (-1.6 + dx, Y(.7) + dy*YS, z + .4), iron)
box((.5, .2, .06), (-.55, Y(1.45), z + 1.02), M('kb', '#2a2a30', rough=.4), .015)
for k in range(5): box((.7, .2, .1), (-.9, Y(2.1) , z + 1.9 + k * .0), M('bk%d' % k, ['#a65a45', '#4f6f5a', '#e8dcb2', '#7f6a8a', '#c9a24a'][k], rough=.8), .01) if False else None
z = 2 * FH
for k in range(4): box((.04, .26, .26), (-.9 + k * .0, Y(1.6), z + .5), M('vin', '#111114', rough=.4), 0) if False else None
cyl(.015, 1.3, (-.5, Y(.9), z + .9), iron); cyl(.08, .04, (-.5, Y(.9), z + .26), iron)
z = 1 * FH
box((.6, .05, .9), (-2.3, Y(1.2), z + 1.45), M('curtain', '#c9b99a', rough=1), .02)

# ---------- lighting ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
wn = w.node_tree.nodes; wl = w.node_tree.links
env = wn.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(AS, 'hdri', 'kiara_9_dusk_2k.hdr'))
mp2 = wn.new('ShaderNodeMapping'); mp2.inputs['Rotation'].default_value = (0, 0, math.radians(-30)); tc2 = wn.new('ShaderNodeTexCoord')
wl.new(tc2.outputs['Generated'], mp2.inputs['Vector']); wl.new(mp2.outputs['Vector'], env.inputs['Vector'])
wl.new(env.outputs['Color'], wn['Background'].inputs['Color']); wn['Background'].inputs['Strength'].default_value = 1.1
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.2; sun.angle = math.radians(2.5); sun.color = (1, .82, .62)
so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(70), math.radians(6), math.radians(-52))
for i in range(4):
    a = bpy.data.lights.new('r%d' % i, 'AREA'); a.energy = 380 if i != 3 else 520; a.size = 3.4; a.size_y = 2.2; a.color = (1, .86, .66)
    ao = bpy.data.objects.new('r%d' % i, a); sc.collection.objects.link(ao); ao.location = (0, .2, i * FH + FH - .3)
    ao.rotation_euler = (math.radians(180), 0, 0)
fill = bpy.data.lights.new('fill', 'AREA'); fill.energy = 150; fill.size = 16; fill.color = (.8, .88, 1)
fo = bpy.data.objects.new('fill', fill); sc.collection.objects.link(fo); fo.location = (0, -20, 14); fo.rotation_euler = (math.radians(70), 0, 0)

# ---------- camera ----------
cam = bpy.data.cameras.new('cam'); cam.lens = 80; cam.clip_end = 400
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
co.location = (3.0, -64, 25)
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt); tgt.location = (0, -1.5, 5.2)
tr = co.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
cam.dof.use_dof = True; cam.dof.focus_object = tgt; cam.dof.aperture_fstop = 2.2

# ---------- render ----------
sc.render.engine = 'CYCLES'
cy = sc.cycles; cy.samples = SAMPLES; cy.use_denoising = True; cy.max_bounces = 6
try:
    pref = bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type = 'METAL'; pref.get_devices()
    for d in pref.devices: d.use = True
    cy.device = 'GPU'
except Exception as e:
    print('GPU setup failed', e)
sc.render.resolution_x = RES; sc.render.resolution_y = int(RES * .5625); sc.render.resolution_percentage = 100
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
try:
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - High Contrast'; sc.view_settings.exposure = -.2
except Exception as e:
    print('look failed', e)
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('DONE', OUT)
