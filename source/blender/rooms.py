# usage: blender -b -P rooms.py -- OUT.png WIDTH SAMPLES ROOM(office|basement|mail|bedroom)
import os, sys
_here = os.path.dirname(os.path.abspath(__file__))
_src = open(os.path.join(_here, 'street.py')).read()
exec(_src[:_src.index("\nTIME = ARGS[3]")])          # args + material/geometry/model helpers
ROOM = ARGS[3]
random.seed(5)

# ---------------- helpers ----------------
def box(size, loc, mat, bevel=.025, rot=None, name='box'):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.name = name; o.scale = size
    # rotated boxes keep their own origin, so rot turns them in place
    bpy.ops.object.transform_apply(location=rot is None, rotation=False, scale=True)
    if rot: o.rotation_euler = rot
    return finish(o, mat, bevel)

def load(mid, loc, rot=0, height=None, width=None, scale=None, only=None):
    p = os.path.join(AS, 'models', mid, mid + '.blend')
    before = set(bpy.data.images.keys())
    with bpy.data.libraries.load(p, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if not n.startswith('wdg') and (only is None or n in only)]
    objs = [o for o in dst.objects if o is not None]
    for im in bpy.data.images:
        if im.name not in before and im.filepath.startswith('//'):
            im.filepath = os.path.join(AS, 'models', mid, im.filepath[2:])
    em = bpy.data.objects.new(mid, None); sc.collection.objects.link(em)
    for o in objs: sc.collection.objects.link(o)
    for o in objs:
        if o.parent is None or o.parent not in objs:
            mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; o.parent = em
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == 'MESH' for c in o.bound_box]
    lo = Vector([min(v[i] for v in pts) for i in range(3)]); hi = Vector([max(v[i] for v in pts) for i in range(3)])
    s = scale or (height / (hi.z - lo.z) if height else (width / max(hi.x - lo.x, hi.y - lo.y) if width else 1))
    off = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))     # pivot: bottom centre
    pivot = bpy.data.objects.new(mid + '_p', None); sc.collection.objects.link(pivot)
    em.parent = pivot; em.location = -off
    pivot.location = loc; pivot.rotation_euler = (0, 0, rot); pivot.scale = (s, s, s)
    return pivot

def mat(name, hexcol, rough=.6, metal=0.0, emit=None, strength=0, spec=.4):
    if name not in MATS:
        MATS[name] = principled(name, srgb(hexcol), rough=rough, metal=metal,
                                emit=(srgb(emit) if emit else None), strength=strength, spec=spec)
    return MATS[name]

def cloth(name, hexcol, scale=220, strength=.35, rough=.95):
    m = mat(name, hexcol, rough=rough, spec=.15); add_bump(m, scale, strength)
    try: m.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value = .3
    except Exception: pass
    return m

def tube(pts, r, m, name='tube'):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 4
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o); cu.materials.append(m); return o

def rod(a, b, r, m, verts=16):
    a = Vector(a); b = Vector(b); v = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=v.length, location=(a + b) / 2)
    o = bpy.context.active_object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = v.to_track_quat('Z', 'Y')
    bpy.ops.object.shade_auto_smooth(); o.data.materials.append(m); return o

def text(s, loc, size, m, rot=(math.pi / 2, 0, 0), align='CENTER'):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'
    o = bpy.data.objects.new('t', cu); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; cu.materials.append(m); return o

def soft(size, loc, m, puff=.02, noise=.35, rot=(0, 0, 0), round_=.45):
    """pillow / mattress / duvet: subdivided, rounded, slightly wrinkled box"""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object; o.scale = size; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.rotation_euler = rot
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = min(size) * round_; bv.segments = 4
    sd = o.modifiers.new('sd', 'SUBSURF'); sd.subdivision_type = 'SIMPLE'; sd.levels = sd.render_levels = 4
    if puff:
        d = o.modifiers.new('d', 'DISPLACE'); t = bpy.data.textures.new('n', 'CLOUDS'); t.noise_scale = noise
        d.texture = t; d.strength = puff; d.mid_level = .5
    bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o

def area(loc, rot, energy, color, size, sy=None):
    a = bpy.data.lights.new('a', 'AREA'); a.energy = energy; a.color = color; a.size = size
    if sy: a.shape = 'RECTANGLE'; a.size_y = sy
    o = bpy.data.objects.new('a', a); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    return o

def point(loc, energy, color, soft_=.08):
    a = bpy.data.lights.new('p', 'POINT'); a.energy = energy; a.color = color; a.shadow_soft_size = soft_
    o = bpy.data.objects.new('p', a); sc.collection.objects.link(o); o.location = loc; return o

def world(hdri=None, strength=1.0, color=(0, 0, 0), rot=0):
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    n = w.node_tree.nodes; l = w.node_tree.links; bg = n['Background']
    bg.inputs['Strength'].default_value = strength
    if hdri:
        e = n.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(AS, 'hdri', hdri))
        mp = n.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, math.radians(rot)); tc = n.new('ShaderNodeTexCoord')
        l.new(tc.outputs['Generated'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], e.inputs['Vector']); l.new(e.outputs['Color'], bg.inputs['Color'])
    else:
        bg.inputs['Color'].default_value = (*color, 1)

def shell(x0, x1, y0, y1, h, back, left, right, floor, ceil, hole=None):
    """room open to nothing: camera sits inside. hole=(cx, cz, w, hh) window in the back wall"""
    T = .24; W_ = x1 - x0; D_ = y1 - y0; cx = (x0 + x1) / 2; cy = (y0 + y1) / 2
    box((W_ + 2 * T, D_ + 2 * T, T), (cx, cy, -T / 2), floor, 0)
    box((W_ + 2 * T, D_ + 2 * T, T), (cx, cy, h + T / 2), ceil, 0)
    box((T, D_, h), (x0 - T / 2, cy, h / 2), left, 0); box((T, D_, h), (x1 + T / 2, cy, h / 2), right, 0)
    box((W_, T, h), (cx, y0 - T / 2, h / 2), left, 0)                      # behind camera
    yb = y1 + T / 2
    if not hole: box((W_, T, h), (cx, yb, h / 2), back, 0); return
    hx, hz, hw, hh = hole
    l_, r_, b_, t_ = hx - hw / 2, hx + hw / 2, hz - hh / 2, hz + hh / 2
    box((l_ - x0, T, h), ((x0 + l_) / 2, yb, h / 2), back, 0); box((x1 - r_, T, h), ((r_ + x1) / 2, yb, h / 2), back, 0)
    box((hw, T, b_), (hx, yb, b_ / 2), back, 0); box((hw, T, h - t_), (hx, yb, (t_ + h) / 2), back, 0)

def window_frame(hx, hz, hw, hh, y, m, cols=2, rows=2):
    for (sx, sz, px, pz) in [(hw + .14, .08, 0, hh / 2), (hw + .14, .08, 0, -hh / 2), (.08, hh, hw / 2, 0), (.08, hh, -hw / 2, 0)]:
        box((sx, .12, sz), (hx + px, y, hz + pz), m, .008)
    for c in range(1, cols): box((.035, .05, hh), (hx - hw / 2 + c * hw / cols, y + .06, hz), m, .004)
    for r in range(1, rows): box((hw, .05, .035), (hx, y + .06, hz - hh / 2 + r * hh / rows), m, .004)
    box((hw + .3, .22, .06), (hx, y - .06, hz - hh / 2 - .05), m, .01)

def rooftops(y, z0):
    """distant rowhouse roofline seen through a window"""
    br = tex_mat('red_brick', .42, tint='#8a7a78'); lit = mat('farlit', '#ffd59a', emit='#ffb45e', strength=4)
    dk = mat('farglass', '#0c121c', rough=.1)
    for k in range(-7, 8):
        x = k * 2.6; top = z0 + random.uniform(-.7, .5)
        box((2.5, 2, top + 8), (x, y + 1, (top - 8) / 2), br, .02)
        box((2.6, 2.1, .18), (x, y + 1, top + .09), mat('farcor', '#5a5148', rough=.8), .02)
        if random.random() < .5: box((.3, .3, .7), (x + .7, y + .4, top + .5), br, .02)
        for dz in (.8, 2.2, 3.6):
            for dx in (-.6, .6): box((.55, .05, .85), (x + dx, y - .02, top - dz), lit if random.random() < .3 else dk, 0)

def camera(loc, tgt, lens, fstop, focus_at):
    cam = bpy.data.cameras.new('cam'); cam.lens = lens; cam.sensor_width = 36
    co = bpy.data.objects.new('cam', cam); sc.collection.objects.link(co); sc.camera = co; co.location = loc
    co.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    cam.dof.use_dof = True; cam.dof.focus_distance = (Vector(focus_at) - Vector(loc)).length; cam.dof.aperture_fstop = fstop

wood_trim = wood_mat('trimwood', '#2a180d', '#44291a', .35)
black = mat('blk', '#0c0c0e', rough=.45)
chrome = mat('chr', '#d5d8dc', rough=.18, metal=1)
brass = mat('brs', '#b8914a', rough=.3, metal=1)
paper = mat('paper', '#e9e2d0', rough=.9)
EXPO = 0

# =============== OFFICE (top floor) ===============
def office():
    global EXPO
    wall = tex_mat('painted_plaster_wall', .5, tint='#5d6e68', bump=.5)
    fl = tex_mat('wood_floor', .45, tint='#a5825c', rough_k=.8)
    ceil = tex_mat('painted_plaster_wall', .4, tint='#cfc7b4')
    W_ = (.55, 1.62, 1.7, 1.55)
    shell(-2.4, 2.4, -3.4, 1.6, 3.0, wall, wall, wall, fl, ceil, hole=W_)
    window_frame(*W_, 1.64, wood_trim, 2, 2)
    box((5, .03, .12), (0, 1.59, .06), wood_trim, .004)
    rooftops(9, 1.0)
    world('qwantani_dusk_2_puresky_2k.hdr', 1.1, rot=60)
    # desk under the window
    load('metal_office_desk', (.35, 1.0, 0), 0, height=.76)
    lp = load('classic_laptop', (.3, .88, .76), 0, height=.33)
    # second screen with a prompt
    box((.78, .035, .47), (1.0, 1.2, 1.12), black, .008)
    box((.74, .004, .43), (1.0, 1.18, 1.12), mat('scr', '#07140f', rough=.15, emit='#0d2a22', strength=1), 0)
    g = mat('term', '#9dffc4', emit='#7dffb4', strength=3)
    text("> _", (.70, 1.175, 1.26), .075, g, align='LEFT')
    for i, w_ in enumerate([.42, .3, .5, .22, .36]):
        box((w_, .002, .012), (.70 + w_ / 2, 1.176, 1.17 - i * .045), mat('code', '#5fae8a', emit='#4f9c7a', strength=1.3), 0)
    rod((1.0, 1.22, .76), (1.0, 1.22, .95), .025, black); box((.26, .18, .015), (1.0, 1.2, .77), black, .004)
    # keyboard
    box((.44, .16, .02), (.95, .78, .775), black, .006)
    for r in range(4):
        for c in range(13): box((.026, .026, .012), (.77 + c * .031, .73 + r * .034, .79), mat('key', '#1b1b1f', rough=.35), .003)
    lm = mat('lampm', '#1f3a33', rough=.3, metal=.7)
    cyl(.085, .025, (-.35, 1.18, .775), lm, bevel=.006)
    rod((-.35, 1.18, .78), (-.48, 1.2, 1.14), .009, lm); rod((-.48, 1.2, 1.14), (-.25, 1.05, 1.34), .009, lm)
    for p_ in [(-.48, 1.2, 1.14)]: sph(.018, p_, brass, seg=16)
    cyl(.095, .12, (-.2, 1.0, 1.3), lm, rot=(math.radians(28), math.radians(-22), 0), rt=.035, bevel=.004)
    sph(.028, (-.18, .98, 1.25), mat('lbulb', '#fff0d0', emit='#ffb45e', strength=20), seg=16)
    point((-.16, .95, 1.2), 26, (1, .7, .4), .04)
    load('office_notepads', (-.15, .72, .765), math.radians(8), width=.55)
    load('stationery_supplies', (-.45, .85, .76), 0, height=.19)
    cyl(.045, .11, (.68, .7, .82), mat('mug', '#c2562f', rough=.25), bevel=.006)
    load('mid_century_lounge_chair', (-.75, .0, 0), math.radians(150), height=1.0)
    load('wooden_bookshelf_worn', (-1.75, 1.3, 0), 0, height=2.1)
    spines = ['#7d3328', '#2f4a5c', '#c9b98f', '#3f5a41', '#22252c', '#b06a32', '#8a8578']
    for zz in (.09, .59, 1.09, 1.6):
        x = -2.3
        while x < -1.25:
            bw = random.uniform(.028, .065); bh = random.uniform(.24, .36); c = random.choice(spines)
            if random.random() < .86: box((bw * .92, .24, bh), (x, 1.14, zz + bh / 2), mat('sp' + c, c, rough=.6), .004)
            x += bw
    load('potted_plant_01', (1.95, 1.05, 0), 0, height=1.35)
    load('hanging_picture_frame_01', (1.93, 1.57, 1.45), 0, height=.62)
    area((.55, 1.9, 1.75), (math.radians(-90), 0, 0), 55, (.45, .6, 1.0), 1.6, 1.4)     # dusk spill
    area((-2.0, -2.0, 2.4), (math.radians(55), 0, math.radians(-40)), 14, (1, .8, .6), 1.2)
    camera((.95, -2.55, 1.55), (-.05, .9, 1.1), 33, 1.8, (.6, .95, 1.0))
    point((-.6, -.6, 2.6), 30, (1, .82, .62), .4)
    EXPO = .65

# =============== BASEMENT SHOW ===============
def drum(loc, r, depth, shell_m, rot=(0, 0, 0)):
    from mathutils import Euler
    R = Euler(rot).to_matrix()
    cyl(r, depth, loc, shell_m, rot=rot, verts=48, bevel=.004)
    for s in (-1, 1):
        c = Vector(loc) + R @ Vector((0, 0, s * depth / 2))
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=.016, location=c, rotation=rot)
        o = bpy.context.active_object; bpy.ops.object.shade_smooth(); o.data.materials.append(chrome)
        cyl(r * .97, .012, c + R @ Vector((0, 0, s * .004)), mat('head', '#cfc9ba', rough=.55), rot=rot, verts=48)
    for k in range(8):
        a = k / 8 * math.tau
        p = Vector(loc) + R @ Vector((math.cos(a) * (r + .012), math.sin(a) * (r + .012), 0))
        rod(p - R @ Vector((0, 0, depth * .35)), p + R @ Vector((0, 0, depth * .35)), .009, chrome, 8)

def cymbal(loc, r, tilt=(0, 0)):
    cyl(r, .022, loc, mat('cym', '#b08a3c', rough=.32, metal=1), rot=(tilt[0], tilt[1], 0), rt=r * .16, verts=64)
    rod((loc[0], loc[1], 0.02), (loc[0], loc[1], loc[2]), .012, chrome, 10)
    for k in range(3):
        a = k / 3 * math.tau + .5
        rod((loc[0], loc[1], .3), (loc[0] + math.cos(a) * .28, loc[1] + math.sin(a) * .28, .01), .01, chrome, 8)

def amp(loc, w_, h_, d_, rot=0, head=False):
    from mathutils import Euler
    R = Euler((0, 0, rot)).to_matrix(); L = Vector(loc)
    tol = cloth('tolex', '#141416', 300, .5, .6); gr = cloth('grille', '#6d6656', 420, .9, .9)
    def b(sz, off, m, bev=.02): box(sz, L + R @ Vector(off), m, bev, rot=(0, 0, rot))
    b((w_, d_, h_), (0, 0, h_ / 2), tol, .035)
    b((w_ - .1, .02, h_ - .24), (0, -d_ / 2 - .006, h_ / 2 - .05), gr, .008)
    pipe = mat('piping', '#d8d2c0', rough=.5)
    for zz in (h_ / 2 - .05 - (h_ - .24) / 2, h_ / 2 - .05 + (h_ - .24) / 2): b((w_ - .1, .012, .012), (0, -d_ / 2 - .018, zz), pipe, .003)
    for xx in (-(w_ - .1) / 2, (w_ - .1) / 2): b((.012, .012, h_ - .24), (xx, -d_ / 2 - .018, h_ / 2 - .05), pipe, .003)
    for xx in (-w_ / 2 + .02, w_ / 2 - .02):
        for zz in (.02, h_ - .02): sph(.032, L + R @ Vector((xx, -d_ / 2 + .02, zz)), chrome, seg=16)
    b((.16, .008, .035), (0, -d_ / 2 - .02, h_ / 2 + .06), chrome, .006)
    b((w_ - .1, .02, .1), (0, -d_ / 2 - .006, h_ - .09), mat('panel', '#b9bcc0', rough=.3, metal=1), .004)
    for k in range(6):
        p = L + R @ Vector((-w_ / 2 + .12 + k * (w_ - .24) / 5, -d_ / 2 - .03, h_ - .09))
        cyl(.022, .03, p, black, rot=(math.pi / 2, 0, rot), bevel=.004)
    sph(.011, L + R @ Vector((w_ / 2 - .08, -d_ / 2 - .02, h_ - .17)), mat('led', '#ff4a30', emit='#ff3a20', strength=12))

def jazzmaster(loc, rot=0, lean=0):
    g = bpy.data.objects.new('gtr', None); sc.collection.objects.link(g)
    ash = wood_mat('ash2', '#b98a4e', '#d9b477', .22)
    body = [(0, 0), (20, -3), (32, -15), (38, -34), (35, -50), (28, -58), (24, -66), (30, -78), (32, -92), (24, -100), (12, -103), (6, -100), (-6, -100), (-14, -108), (-23, -113), (-32, -105), (-34, -88), (-30, -72), (-29, -58), (-40, -44), (-43, -24), (-35, -8), (-18, -1)]
    pg = [(-1, -10), (18, -14), (29, -32), (26, -48), (19, -58), (24, -70), (28, -86), (20, -95), (8, -97), (-8, -97), (-16, -102), (-24, -96), (-26, -82), (-22, -70), (-24, -58), (-33, -46), (-35, -26), (-26, -13)]
    S = .0033; zt = 113 * S + .0
    parts = []
    def smooth(pts, n=5):
        out = []
        L = len(pts)
        for i in range(L):
            p0, p1, p2, p3 = [Vector((*pts[(i + k - 1) % L], 0)) for k in range(4)]
            for j in range(n):
                t = j / n
                v = .5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
                out.append((v.x, v.y))
        return out
    parts.append(poly_extrude([(-x * S, y * S + zt) for x, y in smooth(body)], .045, (0, 0, 0), ash, rot=(0, 0, 0), bevel=.006))
    parts.append(poly_extrude([(-x * S * .82, (y + 50) * S * .82 - 50 * S + zt) for x, y in smooth(pg)], .004, (0, -.026, 0), mat('pg', '#ece5d0', rough=.3), rot=(0, 0, 0), bevel=0))
    top = zt
    parts.append(box((.052, .024, .50), (0, -.012, top + .22), wood_mat('nk', '#8a5a30', '#a87442', .3), .008))
    parts.append(box((.046, .006, .50), (0, -.027, top + .22), mat('board', '#2a160e', rough=.35), .001))
    parts.append(box((.095, .022, .19), (.018, -.012, top + .55), ash, .02))
    for k in range(16): parts.append(box((.046, .003, .003), (0, -.031, top + .02 + k * .028), chrome, 0))
    for k in range(6):
        parts.append(cyl(.008, .03, (.068, -.012, top + .485 + k * .028), chrome, rot=(0, math.pi / 2, 0)))
    for zz in (top - .09, top - .19):
        parts.append(box((.1, .012, .036), (0, -.034, zz), mat('pk', '#eee6cf', rough=.35), .006))
    parts.append(box((.07, .014, .028), (0, -.033, top - .25), chrome, .004))
    parts.append(box((.085, .008, .09), (0, -.03, top - .31), chrome, .004))
    for k in range(6):
        x = -.015 + k * .006
        parts.append(rod((x, -.043, top - .3), (x * 1.0, -.034, top + .47), .0007, chrome, 6))
    for (kx, kz) in [(-.085, top - .27), (-.075, top - .31)]:
        parts.append(cyl(.014, .02, (kx, -.035, kz), mat('knob', '#1a1a1c', rough=.3), rot=(math.pi / 2, 0, 0)))
    bpy.context.view_layer.update()
    for o in parts:
        mw = o.matrix_world.copy(); o.parent = g; o.matrix_world = mw
    g.location = loc; g.rotation_euler = (lean, 0, rot); g.scale = (1.18, 1.18, 1.18)

exec(open(os.path.join(_here, 'jazz.py')).read())

def bulbs(a, b, n, sag, energy):
    a = Vector(a); b = Vector(b)
    pts = [a.lerp(b, i / n) - Vector((0, 0, sag * math.sin(math.pi * i / n))) for i in range(n + 1)]
    tube(pts, .004, black)
    bm = mat('bulb', '#fff0c8', emit='#ffc068', strength=14)
    for i, p in enumerate(pts[1:-1]):
        sph(.022, p - Vector((0, 0, .04)), bm, seg=12)
        if i % 3 == 1: point(p - Vector((0, 0, .09)), energy, (1, .65, .32), .03)

def paint_mat(name, c1, c2, scale=2.2):
    m = principled(name, srgb(c1), rough=.75)
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 9; nz.inputs['Roughness'].default_value = .65
    rp = n.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements; e[0].position = .38; e[0].color = (*srgb(c2), 1); e[1].position = .62; e[1].color = (*srgb(c1), 1)
    fine = n.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value = 38; fine.inputs['Detail'].default_value = 5
    bump = n.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = .5; bump.inputs['Distance'].default_value = .02
    l.new(tc.outputs['Object'], nz.inputs['Vector']); l.new(tc.outputs['Object'], fine.inputs['Vector'])
    l.new(nz.outputs['Fac'], rp.inputs['Fac']); l.new(rp.outputs['Color'], b.inputs['Base Color'])
    l.new(fine.outputs['Fac'], bump.inputs['Height']); l.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m

def graffiti(y):
    """abstract paint: loose loops and swipes, no lettering"""
    cols = ['#d8d4c8', '#2f6db5', '#c8542c', '#111014', '#3f9a78', '#b23a78', '#d9a62e']
    ms = [mat('spray%d' % i, c, rough=.55) for i, c in enumerate(cols)]
    for k in range(46):
        x = random.uniform(-2.9, 2.9); z = random.uniform(.45, 1.75); m = ms[k % len(ms)]
        a = random.uniform(0, 6.3); rx = random.uniform(.08, .34); rz = random.uniform(.05, .22); turns = random.uniform(.5, 1.7)
        pts = []
        for i in range(22):
            s = i / 21; th = a + s * turns * math.tau
            pts.append(Vector((x + rx * math.cos(th) * (1 - .4 * s) + (s - .5) * .25, y - .001 * (k % 5), z + rz * math.sin(th * random.choice((1, 1, 1.04))))))
        o = tube(pts, random.uniform(.006, .02), m)
        o.scale.y = .08; o.location.y = y * .92

XMAS = None
def xmas(a, b, sag, n):
    global XMAS
    if XMAS is None:
        XMAS = [(mat('x%d' % i, c, emit=c, strength=7), srgb(c)) for i, c in enumerate(['#ff3040', '#30d060', '#3c78ff', '#ffa624', '#ff5ac0', '#fff0d0'])]
    a = Vector(a); b = Vector(b); wob = random.uniform(0, 6)
    pts = [a.lerp(b, i / n) - Vector((0, .025 * math.sin(i * 1.3 + wob), sag * math.sin(math.pi * i / n) + .018 * math.sin(i * 2.1 + wob))) for i in range(n + 1)]
    tube(pts, .0032, mat('wire', '#10140f', rough=.5))
    for i, p in enumerate(pts[1:-1]):
        m, col = XMAS[random.randrange(6)]
        q = p + Vector((random.uniform(-.012, .012), random.uniform(-.012, .012), -.022))
        sph(.011, q, m, scale=(1, 1, 1.7), seg=8)
        if i % 7 == 3: point(q - Vector((0, 0, .05)), 1.6, col, .02)

def basement():
    global EXPO
    br = paint_mat('wall_paint', '#8f9a92', '#4a4f4c')
    brp = paint_mat('wall_side', '#a9a290', '#655c4e')
    fl = tex_mat('concrete_floor_worn_001', .4, tint='#9a948c', rough_k=.75)
    ceil = tex_mat('wood_planks_dirt', .5, tint='#6a5848')
    H = 2.08
    WIN = (-1.55, 1.66, .8, .34)
    shell(-3.0, 3.0, -6.2, 1.8, H, br, brp, br, fl, ceil, hole=WIN)
    window_frame(*WIN, 1.82, mat('wf', '#8d8778', rough=.7), 3, 1)
    world(color=(.02, .035, .08), strength=1)
    point((-1.5, 2.4, 1.8), 30, (.35, .5, 1), .1)                     # streetlight through areaway
    # joists, pipes, lally column
    for k in range(9): box((6.0, .09, .17), (0, -3.2 + k * .62, H - .085), tex_mat('wood_planks_dirt', .8, tint='#8a6a50'), .008)
    pm = mat('pipe', '#7a7670', rough=.45, metal=.9); cu = mat('copper', '#b06a42', rough=.35, metal=1)
    rod((-3, 1.66, 1.93), (3, 1.66, 1.93), .045, pm); rod((-3, 1.73, 1.84), (3, 1.73, 1.84), .02, cu)
    tube([(2.6, 1.66, 1.93), (2.75, 1.68, 1.75), (2.75, 1.7, .02)], .045, pm)
    cyl(.06, H, (2.05, .1, H / 2), mat('lally', '#7e2e24', rough=.5, metal=.3))
    # rug
    box((3.4, 2.3, .012), (0, .35, .008), tex_mat('dirty_carpet', .55, tint='#8c4438'), .004)
    # drum kit, back centre
    sh = mat('drumshell', '#7c1f1c', rough=.15, metal=.35)
    drum((.15, .95, .33), .30, .40, sh, rot=(math.pi / 2, 0, 0))
    drum((-.05, .92, .77), .15, .2, sh, rot=(math.radians(18), math.radians(-8), 0))
    drum((.38, .95, .77), .16, .22, sh, rot=(math.radians(18), math.radians(8), 0))
    drum((-.5, .65, .62), .19, .15, chrome, rot=(math.radians(6), 0, 0))
    drum((.82, .75, .45), .23, .38, sh)
    for x, y in [(-.5, .65), (.82, .75)]:
        for k in range(3):
            a = k / 3 * math.tau + .3
            rod((x, y, .42 if x < 0 else .3), (x + math.cos(a) * .22, y + math.sin(a) * .22, .01), .011, chrome, 8)
    cymbal((-.72, 1.0, 1.08), .2, (math.radians(12), math.radians(8)))
    cymbal((.85, 1.2, 1.22), .25, (math.radians(14), math.radians(-12)))
    # amps + guitar
    amp((-1.5, .95, 0), .75, .62, .34, math.radians(20))
    amp((-2.12, .72, 0), .62, .5, .3, math.radians(42))
    amp((1.55, 1.15, 0), .72, .78, .36, math.radians(-16))
    amp((1.55, 1.15, .78), .7, .28, .3, math.radians(-16))
    guitar_stand((-.34, -.66, 0), math.radians(12))
    jazzmaster((-.34, -.66, .158), math.radians(12), math.radians(-7))
    area((-1.15, -1.85, 1.55), (math.radians(78), 0, math.radians(-34)), 11, (1, .84, .66), .55)     # key on the guitar
    area((.45, -1.05, 1.25), (math.radians(85), 0, math.radians(68)), 4, (.6, .72, 1.0), .3)          # cool edge
    # mic
    rod((1.05, -.15, .02), (1.05, -.15, 1.28), .011, chrome, 10); rod((1.05, -.15, 1.28), (.83, -.3, 1.38), .008, black, 8)
    cyl(.028, .11, (.81, -.31, 1.385), black, rot=(math.radians(70), 0, math.radians(-55)))
    sph(.037, (.765, -.34, 1.398), mat('mesh', '#8b8e92', rough=.45, metal=1))
    for k in range(3):
        a = k / 3 * math.tau
        rod((1.05, -.15, .28), (1.05 + math.cos(a) * .27, -.15 + math.sin(a) * .27, .01), .01, chrome, 8)
    # PA on stand
    rod((2.35, -.1, 0), (2.35, -.1, 1.25), .022, black)
    box((.38, .32, .6), (2.35, -.1, 1.52), cloth('pa', '#151517', 300, .4, .55), .05, rot=(0, 0, math.radians(-32)))
    # cables
    bk = mat('cable', '#0a0a0b', rough=.35)
    for path in [[(-.21, -.7, .2), (-.12, -.76, .02), (.05, -.3, .02), (-.35, -.95, .02), (-1.6, -.6, .02), (-2.1, .5, .02)],
                 [(1.05, -.15, .03), (1.2, -.6, .02), (1.6, -.3, .02), (1.3, .5, .02), (1.6, .95, .03)],
                 [(2.35, -.1, .03), (1.9, -.7, .02), (.7, -1.1, .02), (-.5, -1.0, .02), (-2.9, -.9, .02)]]:
        tube(path, .011, bk)
    for x, y, c in [(.02, -.42, '#3c6b4a'), (.34, -.45, '#c2642a'), (.66, -.5, '#2f4f8f')]:
        box((.11, .15, .05), (x, y, .033), mat('ped' + c, c, rough=.3, metal=.5), .012)
        for dx in (-.025, .025): cyl(.012, .022, (x + dx, y + .035, .065), black)
        cyl(.017, .02, (x, y - .04, .063), chrome)
    # flyers + banner
    cols = ['#9d947f', '#8f7f45', '#7d8488', '#85503f', '#a29a86', '#63735f']
    words = ['ALL AGES', '$10 OR\nWHAT YOU CAN', 'FRIDAY', 'NO BOOZE\nUPSTAIRS', 'DOORS 8', 'BYOB']
    for k, (x, z) in enumerate([(.95, 1.45), (1.42, 1.38), (-.55, 1.42), (-.1, 1.55)]):
        ry = random.uniform(-.09, .09)
        box((.3, .004, .4), (x, 1.794, z), mat('fl%d' % k, cols[k], rough=.85), 0, rot=(0, ry, 0))
    load('boombox', (-2.55, 1.45, .66), math.radians(30), height=.3)
    for z in (0, .26): load('plastic_crate_01', (-2.55, 1.45, z), math.radians(20), height=.27)
    load('vintage_suitcase', (2.4, 1.35, 0), math.radians(-12), height=.5)
    load('steel_frame_shelves_01', (-2.7, -.35, 0), math.radians(90), height=1.9)
    load('wooden_stool_01', (-.3, 1.35, 0), 0, height=.5)
    load('ladder_sectioned_01', (2.82, .7, 0), math.radians(-90), height=1.9)
    load('spray_paint_bottles', (-2.45, 1.3, .66), 0, height=.22)
    random.seed(7)
    for y0, y1 in [(1.6, 1.55), (1.0, 1.35), (.95, .35), (.1, .65), (-.45, -.1), (-.9, -.35), (-1.3, -1.0)]:
        xmas((-2.95, y0, H - .19), (random.uniform(-.6, .7), (y0 + y1) / 2, H - .18), random.uniform(.05, .17), 30)
        xmas((random.uniform(-.7, .6), (y0 + y1) / 2, H - .18), (2.95, y1, H - .19), random.uniform(.05, .17), 30)
    for a_, b_ in [((-1.6, 1.3, H - .18), (.9, -.6, H - .18)), ((2.2, 1.7, H - .18), (.2, .1, H - .18)), ((-2.9, -.4, H - .18), (-1.2, 1.74, H - .2))]:
        xmas(a_, b_, .12, 34)
    xmas((-2.93, -1.0, 1.85), (-2.93, 1.7, 1.7), .22, 30)
    # red cloth hung on the right wall
    red_ = cloth('curtain', '#7a1418', 260, .35, .9)
    tube_pts = 26
    for k in range(tube_pts):
        yy = -.9 + k * .1
        rod((2.93 - .035 * (k % 2), yy, .15), (2.93 - .035 * (k % 2), yy, H - .2), .058, red_, 12)
    # stage washes
    def spot(loc, at, energy, color, ang):
        a = bpy.data.lights.new('s', 'SPOT'); a.energy = energy; a.color = color; a.spot_size = math.radians(ang); a.spot_blend = .8; a.shadow_soft_size = .08
        o = bpy.data.objects.new('s', a); sc.collection.objects.link(o); o.location = loc
        o.rotation_euler = (Vector(at) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    spot((-2.6, -1.0, 2.1), (.3, .9, .5), 90, (1, .12, .2), 62)
    spot((2.7, -.8, 2.1), (-.6, .9, .5), 90, (.14, .3, 1), 62)
    spot((.2, -.9, 2.15), (0, .7, .4), 60, (1, .78, .55), 60)
    camera((.3, -4.9, 1.3), (-.08, .7, .9), 40, 2.4, (-.34, -.68, .66))
    EXPO = .45

# =============== MAIL ROOM ===============
def mail():
    global EXPO
    wall = tex_mat('painted_plaster_wall', .5, tint='#8f8466', bump=.6)
    fl = tex_mat('concrete_floor_worn_001', .5, tint='#b4a48e', rough_k=.55)
    ceil = tex_mat('painted_plaster_wall', .4, tint='#cfc5ae')
    WIN = (1.55, 1.75, .8, 1.5)
    shell(-2.2, 2.3, -3.2, .9, 3.0, wall, wall, wall, fl, ceil, hole=WIN)
    window_frame(*WIN, .93, wood_trim, 2, 3)
    world('qwantani_dawn_puresky_2k.hdr', .42, rot=200)
    # wainscot
    box((3.3, .05, 1.0), (-.55, .875, .5), wood_trim, .005)
    for k in range(9): box((.26, .03, .72), (-2.0 + k * .36, .84, .5), wood_mat('pnl', '#33200f', '#50331d', .3), .012)
    box((3.34, .09, .06), (-.55, .85, 1.02), wood_trim, .012)
    # bank of brass mailboxes
    box((2.14, .09, 1.14), (-.45, .84, 1.66), wood_trim, .014)
    br_old = mat('brassold', '#9c7a3e', rough=.38, metal=1); add_bump(br_old, 90, .08)
    br_hi = mat('brasshi', '#c3a05a', rough=.24, metal=1)
    n = 101
    for r in range(3):
        for c in range(6):
            x = -.45 - .85 + c * .34; z = 2.0 - r * .34
            open_ = (r == 1 and c == 3)
            box((.31, .035, .31), (x, .79, z), br_old if (r + c) % 3 else br_hi, .012)
            if open_:
                box((.25, .006, .2), (x, .769, z - .025), mat('dark', '#0d0a07', rough=.9), 0)
                box((.2, .012, .11), (x + .01, .772, z - .07), paper, .002, rot=(0, .14, 0))
            else:
                box((.25, .012, .2), (x, .768, z - .025), br_old, .006)
                for k in range(3): box((.14, .004, .011), (x, .76, z + .025 - k * .022), mat('slotd', '#120d06', rough=.8), 0)
                cyl(.019, .02, (x, .755, z - .075), br_hi, rot=(math.pi / 2, 0, 0), bevel=.003)
            box((.1, .006, .042), (x, .767, z + .112), paper, 0)
            text(str(n), (x, .762, z + .112), .032, mat('num', '#19140c', rough=.6))
            n += 1
    # a letter caught mid-fall
    L = Vector((.12, .25, .98))
    box((.24, .006, .16), L, paper, .001, rot=(math.radians(-42), math.radians(33), math.radians(25)))
    load('side_table_tall_01', (-1.6, .45, 0), 0, height=.8)
    load('postcard_set_01', (-1.6, .45, .815), 0, width=.3).rotation_euler = (math.radians(90), 0, math.radians(15))
    load('cardboard_box_01', (.72, .48, 0), math.radians(24), height=.36)
    load('cardboard_box_01', (.66, .46, .36), math.radians(-8), height=.24)
    load('wall_clock', (-.45, .83, 2.5), 0, height=.36)
    for x in (-1.78, .88):
        load('industrial_wall_lamp', (x, .8, 1.72), 0, height=.38)
        point((x, .62, 1.76), 16, (1, .7, .4), .04)
    load('potted_plant_02', (1.8, .35, 0), 0, height=.85)
    so = bpy.data.lights.new('sun', 'SUN'); so.energy = 5; so.color = (1, .78, .55); so.angle = math.radians(1)
    o = bpy.data.objects.new('sun', so); sc.collection.objects.link(o)
    o.rotation_euler = Vector((-.85, -.55, -.5)).to_track_quat('-Z', 'Y').to_euler()     # through the window, raking left
    area((1.55, 1.25, 1.75), (math.radians(-90), 0, 0), 30, (1, .86, .7), .8, 1.5)
    camera((.8, -2.45, 1.5), (-.15, .8, 1.22), 34, 2.0, (-.1, .75, 1.55))
    area((-.9, -1.7, 2.5), (math.radians(52), 0, math.radians(-18)), 32, (1, .84, .64), 1.6)
    EXPO = .7

# =============== BEDROOM ===============
def bedroom():
    global EXPO
    wall = tex_mat('painted_plaster_wall', .5, tint='#a8826e', bump=.5)
    fl = tex_mat('wood_floor', .45, tint='#b08a62', rough_k=.8)
    ceil = tex_mat('painted_plaster_wall', .4, tint='#d6ccb8')
    WIN = (.75, 1.65, 1.15, 1.6)
    shell(-2.3, 2.3, -3.4, 1.5, 2.9, wall, wall, wall, fl, ceil, hole=WIN)
    window_frame(*WIN, 1.55, mat('wfw', '#e8e0ce', rough=.45), 2, 3)
    rooftops(9, .8)
    world('qwantani_dusk_2_puresky_2k.hdr', .9, rot=110)
    # curtains
    lin = cloth('linen', '#d9ccae', 260, .4)
    for side in (-1, 1):
        for k in range(5):
            x = .75 + side * (.66 + k * .065)
            tube([(x, 1.42 - (k % 2) * .05, 2.6), (x + side * .01, 1.40 - (k % 2) * .06, 1.3), (x + side * .03, 1.42 - (k % 2) * .05, .04)], .042, lin)
    rod((-.15, 1.42, 2.6), (1.7, 1.42, 2.6), .016, brass)
    # bed along the left, head to the back wall
    bed = load('old_bed_frame', (-.95, .42, 0), 0, height=1.15)
    sheet = cloth('sheet', '#e8e2d4'); duvet = cloth('duvet', '#2f4668', 240, .4)
    soft((.9, 1.86, .2), (-.95, .42, .5), sheet, puff=.012, round_=.35)
    soft((1.02, 1.3, .12), (-.93, .1, .63), duvet, puff=.085, noise=.28, round_=.4)
    soft((.98, .2, .1), (-.95, .76, .66), sheet, puff=.03, noise=.18)
    soft((.62, .36, .17), (-.95, 1.08, .69), sheet, puff=.035, noise=.3, rot=(math.radians(20), 0, 0), round_=.48)
    soft((1.0, .34, .06), (-.93, -.38, .695), cloth('knit', '#b4622f', 90, .9), puff=.04, noise=.2)
    load('ClassicNightstand_01', (-.18, 1.2, 0), 0, height=.66)
    load('Lantern_01', (-.28, 1.2, .66), 0, height=.34)
    point((-.28, 1.14, .88), 26, (1, .66, .34), .04)
    load('standing_picture_frame_01', (-.04, 1.18, .66), math.radians(-20), height=.22)
    load('Ukulele_01', (-1.75, 1.45, 1.35), 0, height=.6)
    load('hanging_picture_frame_01', (-1.05, 1.47, 1.55), 0, height=.6)
    load('painted_wooden_shelves', (1.95, 1.2, 0), 0, height=1.15)
    load('potted_plant_02', (1.95, 1.02, 1.15), 0, height=.45)
    load('potted_plant_01', (1.7, .25, 0), 0, height=1.25)
    load('wooden_stool_01', (.55, .7, 0), 0, height=.45)
    for k, c in enumerate(['#3f5a41', '#c9b98f', '#7d3328']):
        box((.22 - k * .015, .16, .03), (.55, .7, .465 + k * .031), mat('bb' + c, c, rough=.6), .005, rot=(0, 0, .2 * k - .1))
    box((2.3, 1.7, .014), (.15, -.15, .009), tex_mat('dirty_carpet', .7, tint='#9a6a52'), .005)
    so = bpy.data.lights.new('sun', 'SUN'); so.energy = 3.5; so.color = (1, .6, .36); so.angle = math.radians(1.2)
    o = bpy.data.objects.new('sun', so); sc.collection.objects.link(o)
    o.rotation_euler = Vector((-.45, -.8, -.4)).to_track_quat('-Z', 'Y').to_euler()
    area((.75, 1.85, 1.7), (math.radians(-90), 0, 0), 45, (.6, .66, 1.0), 1.1, 1.5)
    camera((.85, -2.3, 1.45), (-.35, .8, .85), 33, 1.8, (-.6, .8, .8))
    point((-.5, -1.4, 2.4), 28, (1, .8, .62), .5)
    EXPO = .55

{'office': office, 'basement': basement, 'mail': mail, 'bedroom': bedroom}[ROOM]()

# ---------------- render ----------------
sc.render.engine = 'CYCLES'
cy = sc.cycles; cy.samples = SAMPLES; cy.use_denoising = True; cy.max_bounces = 8; cy.sample_clamp_indirect = 8
pref = bpy.context.preferences.addons['cycles'].preferences
pref.compute_device_type = 'METAL'; pref.get_devices()
for d in pref.devices: d.use = True
cy.device = 'GPU'
sc.render.resolution_x = RES; sc.render.resolution_y = int(RES * 9 / 16)
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = EXPO
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print('DONE', OUT)
