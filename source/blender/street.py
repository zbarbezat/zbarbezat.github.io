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


# ---- fast primitives: build meshes directly (bpy.ops per object made scene setup take ~9 minutes)
def _obj(bm, name, loc, smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); o.location = loc; sc.collection.objects.link(o); return o

def box(size, loc, mat, bevel=.025, rot=None, name='box'):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if rot is None:                      # vertices in world space, so box-projected textures stay continuous
        bmesh.ops.translate(bm, vec=loc, verts=bm.verts)
        o = _obj(bm, name, (0, 0, 0))
    else:
        o = _obj(bm, name, loc); o.rotation_euler = rot
    return finish(o, mat, bevel)

def cyl(r, h, loc, mat, rot=None, verts=32, rt=None, bevel=0):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=(rt if rt is not None else r), depth=h)
    o = _obj(bm, 'cyl', loc, smooth=True)
    if rot: o.rotation_euler = rot
    return finish(o, mat, bevel)

def sph(r, loc, mat, scale=(1, 1, 1), seg=32):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    o = _obj(bm, 'sph', loc, smooth=True); o.scale = scale; o.data.materials.append(mat); return o

TIME = ARGS[3] if len(ARGS) > 3 else 'dusk'
CFG = {
 'dawn': dict(hdri='qwantani_dawn_puresky_2k.hdr', env=1.0, sun=4.0, suncol=(1, .72, .6), rotx=82, lit=.25, lamp=1, expo=-.2),
 'day': dict(hdri='kloofendal_48d_partly_cloudy_puresky_2k.hdr', env=1.0, sun=9.0, suncol=(1, .96, .9), rotx=38, lit=.04, lamp=0, expo=-.4),
 'dusk': dict(hdri='qwantani_dusk_2_puresky_2k.hdr', env=1.0, sun=6.0, suncol=(1, .76, .52), rotx=76, lit=.3, lamp=1, expo=-.3),
 'night': dict(hdri='qwantani_night_puresky_2k.hdr', env=.07, sun=0.0, suncol=(.55, .65, 1), rotx=60, lit=.5, lamp=1, expo=.5),
}[TIME]
SKYROT = -20; SUNAZ = 20; LENS = 32; CAMLOC = (14.5, -11.5, 1.65); TGT = (-10, 0, 5.2); FOCUS = 24; FSTOP = 4.0; EXPO = CFG['expo']

# ---------- street scene based on the Christian St photo ----------
random.seed(11)
def _interior(name, c1, c2, strength):
    m = principled(name, srgb('#0a0a0a'), rough=.06, emit=srgb(c1), strength=strength)
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    geo = n.new('ShaderNodeNewGeometry'); nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.1; nz.inputs['Detail'].default_value = 1
    rp = n.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements
    e[0].position = .35; e[0].color = (*srgb(c2), 1); e[1].position = .68; e[1].color = (*srgb(c1), 1)
    l.new(geo.outputs['Position'], nz.inputs['Vector']); l.new(nz.outputs['Fac'], rp.inputs['Fac']); l.new(rp.outputs['Color'], b.inputs['Emission Color'])
    return m
_LIT = [_interior('litA', '#ffc47a', '#3a1c0c', 2.4), _interior('litB', '#ffd9a6', '#5a3418', 1.7), _interior('litC', '#e89a52', '#24100a', 2.0),
        _interior('litD', '#b9c9dc', '#161c28', 1.1), _interior('litE', '#ffb060', '#4a2408', 1.3)]
_nlit = [0]
def lit_glass():
    _nlit[0] += 1; return _LIT[(_nlit[0] * 7) % 5]
blind = principled('blind', srgb('#b9a98a'), rough=.9, emit=srgb('#8a6436'), strength=.5)
dark_glass = principled('glassDark', srgb('#0d1622'), rough=.02, metal=.0, spec=1.0)
dark_glass.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.5
curtain = principled('curtainW', srgb('#d8ccb0'), rough=1, emit=srgb('#c9b890'), strength=.25)
white = tex_mat('painted_plaster_wall', .5, tint='#f1ece0', bump=.3)
stone = tex_mat('concrete_pavement', .3, tint='#e8e3d6')
red1 = tex_mat('red_brick', .42, bump=1.3); red2 = tex_mat('red_brick_03', .4, bump=1.3)
tan1 = tex_mat('brick_wall_001', .4, tint='#d9b98c', bump=1.1)
cream_cor = tex_mat('painted_plaster_wall', .3, tint='#e3d8b9', bump=.5)
iron = M('iron', '#15161a', rough=.45, metal=.7)
doors = [M('dg', '#1f4a2e', rough=.3), M('dk', '#121316', rough=.3), M('db', '#4a2416', rough=.3), M('dg', '#1f4a2e', rough=.3)]
bark = tex_mat('concrete_pavement', .5, tint='#4a3a2c', bump=2.0)
asph = tex_mat('asphalt_01', .16, tint='#8a8a92', box_blend=.3)
lane = principled('lane', srgb('#d9a928'), rough=.6)

NH, HW, HD = 30, 4.3, 12      # houses, house width, depth
FHt = 3.1
XS = -112
def house(i):
    x = XS + (i + .5) * HW
    tanh = i >= 26
    wall = tan1 if tanh else (red1 if i % 2 == 0 else red2)
    H = FHt * 3 + (.4 if tanh else 0) + (.3 if i == 3 else 0)
    box((HW, HD, H), (x, HD / 2, H / 2), wall, .02)
    # party-wall seam
    box((.05, .12, H), (x - HW / 2, -.02, H / 2), M('seam', '#3a2a22', rough=1), 0)
    # base course
    box((HW, .12, 1.1), (x, -.05, .55 + .0), stone if not tanh else tan1, .02)
    # cornice
    cz = H
    box((HW + .02, .55, .5), (x, -.25, cz - .25), cream_cor, .02)
    box((HW + .02, .75, .22), (x, -.3, cz + .1), cream_cor, .02)
    for k in range(9): box((.2, .35, .34), (x - HW / 2 + .25 + k * (HW - .5) / 8, -.52, cz - .3), cream_cor, .02)
    box((HW + .02, .9, .12), (x, -.32, cz + .26), cream_cor, .015)
    box((HW + .1, HD + .2, .16), (x, HD / 2, cz + .38), roof_m_ := tex_mat('bitumen', .3), 0) if False else None
    # windows
    winx = [-1.05, 1.05]
    for f in range(3):
        for wxo in winx:
            wz = 1.85 + f * FHt + (0.0 if f else .0)
            if f == 0: continue
            wx = x + wxo
            ww, wh = .95, 1.85
            lit = random.random() < CFG['lit']; _v = random.random()
            box((ww, .06, wh), (wx, -.02, wz), lit_glass() if lit else dark_glass, 0)
            pass
            frame = M('winFrame', '#2a1a14', rough=.5)
            for (sx, sz, px, pz) in [(ww + .12, .08, 0, wh / 2), (ww + .12, .08, 0, -wh / 2), (.08, wh, ww / 2, 0), (.08, wh, -ww / 2, 0), (ww, .05, 0, .05), (.05, wh, 0, 0)]:
                box((sx, .1, sz), (wx + px, -.05, wz + pz), frame, .008)
            if lit and _v < .55:
                _bh = wh * (.14 + _v * .5)
                box((ww - .08, .012, _bh), (wx, -.058, wz + wh / 2 - _bh / 2 - .04), blind, 0)
                if _v < .2: box((ww * .22, .012, wh - .1), (wx - ww * .36, -.056, wz), blind, 0)
            if not lit and _v < .4: box((ww - .1, .02, wh * .45), (wx, .04, wz + wh / 2 - wh * .3 + .0), principled('curt', srgb('#cbbf9f'), rough=1, emit=srgb('#8f7f58'), strength=.15), 0)
            box((ww + .45, .2, .22), (wx, -.1, wz + wh / 2 + .2), white, .02)           # lintel
            box((ww + .4, .3, .12), (wx, -.15, wz - wh / 2 - .12), white, .02)         # sill
    # ground floor: window + door
    for side in (0, 1):
        if side == 0:
            wx = x - 1.05; wz = 1.9
            box((.95, .06, 1.7), (wx, -.02, wz), dark_glass, 0)
            for (sx, sz, px, pz) in [(1.07, .08, 0, .85), (1.07, .08, 0, -.85), (.08, 1.7, .48, 0), (.08, 1.7, -.48, 0), (.95, .05, 0, .05)]:
                box((sx, .1, sz), (wx + px, -.05, wz + pz), M('winFrame', '#2a1a14', rough=.5), .008)
            box((1.4, .2, .22), (wx, -.1, wz + 1.05), white, .02); box((1.35, .3, .12), (wx, -.15, wz - .98), white, .02)
        else:
            dx = x + 1.0; dm = doors[(i * 3 + 1) % 4]
            box((1.15, .14, 2.5), (dx, -.04, 1.4), dm, .02)
            for (px, pz) in [(-.26, .5), (.26, .5), (-.26, 1.42), (.26, 1.42)]:
                for (sx, sz, ox, oz) in [(.4, .05, 0, .38), (.4, .05, 0, -.38), (.05, .76, .18, 0), (.05, .76, -.18, 0)]:
                    box((sx, .045, sz), (dx + px + ox, -.125, pz + oz + .12), dm, .016)
                box((.22, .03, .52), (dx + px, -.118, pz + .12), dm, .02)
            box((.34, .02, .06), (dx, -.135, 1.04), M('brass', '#d4a44a', rough=.25, metal=1), .008)
            sph(.045, (dx, -.15, 1.86), M('brass', '#d4a44a', rough=.25, metal=1))
            for _k in (-.19, .19): box((.03, .03, .5), (dx + _k, -.14, 2.35), white, .004)
            box((1.6, .16, .2), (dx, -.1, 2.78), white, .02); box((.14, .16, 2.7), (dx - .75, -.1, 1.4), white, .02); box((.14, .16, 2.7), (dx + .75, -.1, 1.4), white, .02)
            box((1.5, .06, .5), (dx, -.1, 2.35), principled('fan', srgb('#0d1622'), rough=.03, emit=srgb('#c8975a'), strength=.12), 0)
            sph(.05, (dx + .35, -.14, 1.2), M('brass', '#d4a44a', rough=.25, metal=1))
            box((.18, .22, .3), (dx + 1.0, -.2, 2.4), iron, .02); sph(.09, (dx + 1.0, -.2, 2.3), principled('wl', srgb('#fff0cc'), emit=srgb('#ffcc80'), strength=6 * CFG['lamp']))
            for s in range(3): box((1.7 - s * .0, .45, .18), (dx, -.4 - s * .42 + .0, .09 + (2 - s) * 0 + s * 0 + (0)), stone, .02) if False else None
            for s in range(3): box((1.7, .5, .2), (dx, -.45 - (2 - s) * .5, .1 + s * 0 + (0 if False else 0) + (0)) , stone, .02) if False else None
            for s in range(3): box((1.7, .5, .22 * (s + 1)), (dx, -.35 - (2 - s) * .5, .11 * (s + 1)), stone, .02)
            for sx in (-.8, .8):
                for k in range(4): cyl(.012, .9, (dx + sx, -.55 - k * .36, .9 + .12), iron)
                box((.03, 1.6, .03), (dx + sx, -1.0, 1.15), iron, 0, rot=(math.radians(-8), 0, 0))
for i in range(NH): house(i)

# basement window in the stone base of house 26 (the way into the music room)
_bx = XS + 26.5 * HW - 1.05
box((1.0, .08, .5), (_bx, -.13, .56), principled('bsmt', srgb('#ffb070') if CFG['lamp'] else srgb('#101822'), rough=.1, emit=srgb('#ff8a4a'), strength=3.0 * CFG['lamp']), 0)
for _sx, _sz, _px, _pz in [(1.14, .08, 0, .27), (1.14, .08, 0, -.27), (.08, .5, .53, 0), (.08, .5, -.53, 0), (.04, .5, -.17, 0), (.04, .5, .17, 0)]:
    box((_sx, .08, _sz), (_bx + _px, -.17, .56 + _pz), M('winFrame', '#2a1a14', rough=.5), .008)
# ground
box((200, 7.5, .3), (0, .25, -.15), tex_mat('concrete_pavement', .22, tint='#cfc8ba'), 0)          # sidewalk + base
box((200, 3.4, .22), (0, -1.7, .0), tex_mat('concrete_pavement', .22, tint='#d6cfc0'), 0)          # sidewalk
box((200, .2, .3), (0, -3.5, -.04), stone, .02)                                                    # curb
box((200, 22, .1), (0, -14.6, -.18), asph, 0)                                                      # street
box((200, .12, .02), (0, -14, -.12), lane, 0); box((200, .12, .02), (0, -14.4, -.12), lane, 0)
for k in range(-40, 40): box((.05, 3.4, .01), (k * 1.6, -1.7, .12), M('joint', '#76716a', rough=1), 0)

for k in range(-8, 6):
    fx = k * 6.5; fh = 12 + (k % 3) * 1.2
    box((6.4, 12, fh), (fx, -48, fh / 2), red2 if k % 2 else tan1, 0)
    for f in range(3):
        for wx in (-1.3, 1.3): box((1.1, .1, 2), (fx + wx, -41.95, 3.2 + f * 3.1), lit_glass() if random.random() < .3 else dark_glass, 0)
box((200, 30, .3), (0, -75, -.15), asph, 0)
def _wet(m, lo, hi, scale):
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    geo = n.new('ShaderNodeNewGeometry'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale * 2.2, scale)
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1; nz.inputs['Detail'].default_value = 5
    mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .44; mr.inputs['From Max'].default_value = .58
    mr.inputs['To Min'].default_value = lo; mr.inputs['To Max'].default_value = hi
    l.new(geo.outputs['Position'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], nz.inputs['Vector']); l.new(nz.outputs['Fac'], mr.inputs['Value'])
    l.new(mr.outputs['Result'], b.inputs['Roughness'])
    b.inputs['Specular IOR Level'].default_value = .7
_wet(asph, .04, .75, .22)
iron_w = M('manhole', '#2a2724', rough=.35, metal=.9)
for _mx, _my in [(3.0, -7.4), (-14.0, -9.0), (-33.0, -6.5)]:
    cyl(.46, .025, (_mx, _my, -.122), iron_w, verts=48, bevel=.006)
    cyl(.34, .03, (_mx, _my, -.118), M('manhole2', '#3a352f', rough=.55, metal=.8), verts=48)
for _k in range(9): box((.05, .34, .02), (6.0 + _k * .1, -3.8, -.12), iron_w, .004)
for _k in range(-60, 30): box((.02, .22, .31), (_k * 2.4, -3.5, -.04), M('joint', '#76716a', rough=1), 0)

# downpipes, trash cans, a cross street closing the far end
for _i in range(1, NH, 3):
    _x = XS + _i * HW + .12; cyl(.055, FHt * 3, (_x, -.12, FHt * 1.5), M('dpipe', '#3b3733', rough=.4, metal=.8), verts=12)
for _i in (24, 21, 17, 12):
    _x = XS + (_i + .5) * HW - 1.7
    cyl(.27, .8, (_x, -.45, .52), M('bin', '#24262a', rough=.45, metal=.6), rt=.31, verts=24, bevel=.02)
    cyl(.33, .07, (_x, -.45, .95), M('bin', '#24262a', rough=.45, metal=.6), verts=24, bevel=.02)
for _k in range(-3, 14):
    _y = 4 - _k * 5.4; _h2 = 9.8 + (_k * 7 % 5) * .55
    _w = [red2, red1, tan1][_k % 3]
    box((8, 5.35, _h2), (XS - 9, _y, _h2 / 2), _w, .03)
    box((8.6, 5.4, .4), (XS - 9, _y, _h2 + .1), cream_cor, .03)
    for _f in range(3):
        for _dy in (-1.2, 1.2):
            box((.1, 1.0, 1.7), (XS - 4.96, _y + _dy, 1.9 + _f * FHt), lit_glass() if (_k * 5 + _f * 3 + int(_dy > 0)) % 7 < 2 * CFG['lamp'] else dark_glass, 0)
            box((.22, 1.3, .18), (XS - 4.95, _y + _dy, 2.85 + _f * FHt), white, .02)
            box((.3, 1.2, .1), (XS - 4.92, _y + _dy, .98 + _f * FHt), white, .02)

# bare street tree (recursive)
def branch(p, d, l, r, depth):
    e = p + d * l
    cyl_between(p, e, r, bark)
    if depth == 0: return
    n = 2 if depth > 3 else 3
    for _ in range(n):
        a = random.uniform(.35, .7); ax = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-.2, 1))).normalized()
        nd = (d + ax * a).normalized(); nd.z += .08; nd.normalize()
        branch(e, nd, l * random.uniform(.68, .82), r * .66, depth - 1)
def cyl_between(p, q, r, mat):
    v = q - p; L = v.length
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=7, radius1=r, radius2=r * .66, depth=L)
    o = _obj(bm, 'br', (p + q) / 2); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = v.to_track_quat('Z', 'Y'); o.data.materials.append(mat)
branch(Vector((-1.0, -3.1, 0)), Vector((.05, .03, 1)), 3.0, .17, 8)

# lamp post
def lamp(x):
    cyl_between(Vector((x, -3.2, 0)), Vector((x, -3.2, 7.4)), .09, M('lampm', '#9ea2a6', rough=.4, metal=.8))
    for k in range(10):
        a = k / 9 * 1.25; cyl_between(Vector((x + math.sin(a) * 1.6 * .0, -3.2 - (1 - math.cos(a)) * 2.0, 7.4 + math.sin(a) * 1.7)), Vector((x, -3.2 - (1 - math.cos(a + .14)) * 2.0, 7.4 + math.sin(a + .14) * 1.7)), .07, M('lampm', '#9ea2a6', rough=.4, metal=.8))
    box((.9, .38, .16), (x, -5.4, 9.0), M('lampm', '#9ea2a6', rough=.4, metal=.8), .06)
    box((.7, .3, .03), (x, -5.4, 8.9), principled('lampb', srgb('#fff2cc'), emit=srgb('#ffd18a'), strength=25 * CFG['lamp']), 0)
lamp(-3.5)
branch(Vector((-34.0, -3.1, 0)), Vector((.03, .02, 1)), 2.6, .15, 7)
branch(Vector((-70.0, -3.1, 0)), Vector((-.03, .02, 1)), 2.6, .15, 7)

# ---------- lighting ----------
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
wn = w.node_tree.nodes; wl = w.node_tree.links
env = wn.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(os.path.join(AS, 'hdri', CFG['hdri']))
mp2 = wn.new('ShaderNodeMapping'); mp2.inputs['Rotation'].default_value = (0, 0, math.radians(SKYROT)); tc2 = wn.new('ShaderNodeTexCoord')
wl.new(tc2.outputs['Generated'], mp2.inputs['Vector']); wl.new(mp2.outputs['Vector'], env.inputs['Vector'])
wl.new(env.outputs['Color'], wn['Background'].inputs['Color']); wn['Background'].inputs['Strength'].default_value = CFG['env']
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = CFG['sun'] if CFG['sun'] > 0 else .22; sun.angle = math.radians(1.8); sun.color = CFG['suncol']
so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(CFG['rotx']), math.radians(0), math.radians(SUNAZ))
cl = bpy.data.lights.new('lampL', 'POINT'); cl.energy = 2500 * CFG['lamp']; cl.color = (1, .8, .55); cl.shadow_soft_size = .3
clo = bpy.data.objects.new('lampL', cl); sc.collection.objects.link(clo); clo.location = (-3.5, -5.4, 8.7)

# ---------- camera ----------
cam = bpy.data.cameras.new('cam'); cam.lens = LENS; cam.clip_end = 600; cam.sensor_width = 36
co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co
co.location = CAMLOC
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt); tgt.location = TGT
tr = co.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
cam.dof.use_dof = True; cam.dof.focus_distance = FOCUS; cam.dof.aperture_fstop = FSTOP

sc.render.engine = 'CYCLES'
cy = sc.cycles; cy.samples = SAMPLES; cy.use_denoising = True; cy.max_bounces = 8; cy.sample_clamp_indirect = 8; cy.adaptive_threshold = .008
try:
    pref = bpy.context.preferences.addons['cycles'].preferences
    pref.compute_device_type = 'METAL'; pref.get_devices()
    for d in pref.devices: d.use = True
    cy.device = 'GPU'
except Exception as e: print('GPU setup failed', e)
sc.render.resolution_x = RES; sc.render.resolution_y = int(RES * 9 / 16); sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = EXPO
import json
from bpy_extras.object_utils import world_to_camera_view
bpy.context.view_layer.update()
pj = {}
for hi in (26, 27, 28, 29):
    hx = XS + (hi + .5) * HW
    for name, (dx, z) in {'f1L': (-1.05, 1.85 + FHt), 'f1R': (1.05, 1.85 + FHt), 'f2L': (-1.05, 1.85 + 2 * FHt), 'f2R': (1.05, 1.85 + 2 * FHt), 'gL': (-1.05, 1.9)}.items():
        c = world_to_camera_view(sc, co, Vector((hx + dx, -.05, z)))
        pj['%d_%s' % (hi, name)] = [round(c.x, 4), round(1 - c.y, 4), round(c.z, 2)]
json.dump(pj, open(os.path.join(os.path.dirname(OUT), 'proj.json'), 'w'), indent=1)
bpy.context.view_layer.update()
def _pt(p):
    c = world_to_camera_view(sc, co, Vector(p)); return [round(c.x, 4), round(1 - c.y, 4)]
_h = XS + 26.5 * HW
def _quad(cx, y, cz, w, h): return [_pt((cx + sx * w / 2, y, cz + sz * h / 2)) for sx, sz in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
if not os.environ.get('CROP'):
    json.dump({'music': _pt((_bx, -.17, .56)), 'contact': _pt((_h + 1.0, -.1, 1.45)), 'work': _pt((_h - 1.05, -.05, 1.85 + 2 * FHt)), 'about': _pt((_h + 1.05, -.05, 1.85 + FHt))},
              open(os.path.join(os.path.dirname(OUT), 'targets.json'), 'w'))
    json.dump({'music': _quad(_bx, -.17, .56, .98, .46), 'contact': _quad(_h + 1.0, -.12, 1.4, 1.1, 2.45), 'work': _quad(_h - 1.05, -.06, 1.85 + 2 * FHt, .9, 1.8), 'about': _quad(_h + 1.05, -.06, 1.85 + FHt, .9, 1.8)},
              open(os.path.join(os.path.dirname(OUT), 'quads.json'), 'w'))
if os.environ.get('PATCH'):
    pts = [world_to_camera_view(sc, co, Vector((_bx + dx, -.15, .56 + dz))) for dx in (-.9, .9) for dz in (-.55, .55)]
    sc.render.use_border = True; sc.render.use_crop_to_border = False
    sc.render.border_min_x = min(p.x for p in pts); sc.render.border_max_x = max(p.x for p in pts)
    sc.render.border_min_y = max(0, min(p.y for p in pts)); sc.render.border_max_y = max(p.y for p in pts)
    sc.render.film_transparent = False; sc.render.image_settings.color_mode = 'RGBA'
if os.environ.get('CROP'):
    _T = json.load(open(os.path.join(os.path.dirname(OUT), 'targets.json')))[os.environ['CROP']]
    _hw, _hh = .07, .07
    sc.render.use_border = True; sc.render.use_crop_to_border = True
    sc.render.border_min_x = _T[0] - _hw; sc.render.border_max_x = _T[0] + _hw
    sc.render.border_min_y = 1 - _T[1] - _hh; sc.render.border_max_y = 1 - _T[1] + _hh
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('DONE', OUT)
