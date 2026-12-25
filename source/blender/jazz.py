# Jazzmaster traced from the reference photo (see trace_jm.py). exec'd inside rooms.py.
import json as _json

_OUT = _json.load(open(os.path.join(_here, 'jm_outline.json')))
_S = .000458                                   # metres per photo pixel (full guitar ~1.07 m)


def _P(px, py, y=0.0):
    return Vector(((px - 548) * _S, y, (2455 - py) * _S))


def _slab(pts, y0, y1, m, bevel, seg=3):
    """extrude a front-view outline (photo pixels) from depth y0 (front) to y1"""
    bm = bmesh.new()
    vs = [bm.verts.new(_P(px, py, y0)) for px, py in pts]
    f = bm.faces.new(vs)
    ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, y1 - y0, 0), verts=[v for v in ex['geom'] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('jm'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('jm', me); sc.collection.objects.link(o); me.materials.append(m)
    if bevel:
        bv = o.modifiers.new('b', 'BEVEL'); bv.width = bevel; bv.segments = seg; bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(50)
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        o.modifiers.new('w', 'WEIGHTED_NORMAL').keep_sharp = True
    return o


def _figured(name, base, light, dark, sx, sz, rough=.2, coat=1.0):
    m = principled(name, srgb(base), rough=rough)
    n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sx, sx, sz)
    nz = n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1; nz.inputs['Detail'].default_value = 6; nz.inputs['Distortion'].default_value = 1.1
    rp = n.new('ShaderNodeValToRGB'); e = rp.color_ramp.elements
    e[0].position = .38; e[0].color = (*srgb(dark), 1); e[1].position = .5; e[1].color = (*srgb(base), 1)
    rp.color_ramp.elements.new(.66).color = (*srgb(light), 1)
    l.new(tc.outputs['Object'], mp.inputs['Vector']); l.new(mp.outputs['Vector'], nz.inputs['Vector'])
    l.new(nz.outputs['Fac'], rp.inputs['Fac']); l.new(rp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .04
    return m


def jazzmaster(loc, rot=0, lean=0):
    before = set(sc.collection.objects)
    ash = _figured('jm_ash', '#c99a5e', '#dfbb84', '#8f602f', 26, 2.6)
    maple = _figured('jm_maple', '#d3a263', '#e4bd82', '#b07c42', 90, 4)
    board = _figured('jm_board', '#3a2014', '#4c2c1b', '#1f0f08', 120, 5, rough=.45, coat=0)
    tort = _figured('jm_tort', '#4a1c0c', '#8a3f16', '#140603', 38, 30, rough=.16)
    cream = mat('jm_cream', '#e9dfc4', rough=.3)
    chrome_ = mat('jm_chr', '#d8dade', rough=.16, metal=1)
    steel = mat('jm_str', '#c6c8cc', rough=.28, metal=1)
    blk = mat('jm_blk', '#0d0d0f', rough=.35)

    body = [p for p in _OUT['body'] if not (p[0] > 800 and 1835 < p[1] < 1978)]   # drop the trem-arm tip from the trace
    k = max(range(len(body)), key=lambda i: -abs(body[i][1] - 1835) - abs(body[i][0] - 830) if body[i][1] <= 1840 and body[i][0] > 790 else -1e9)
    nxt = body[(k + 1) % len(body)]
    waist = [[824, 1860], [813, 1900], [815, 1936], [829, 1968]]
    body[k + 1:k + 1] = waist if nxt[1] > body[k][1] else waist[::-1]
    _slab(body, -.022, .022, ash, .012, 5)

    guard = [(312, 1465), (345, 1457), (420, 1505), (470, 1510), (490, 1540), (492, 1588), (545, 1594), (606, 1590), (660, 1612), (720, 1605), (770, 1588), (792, 1583),
             (822, 1630), (832, 1690), (820, 1770), (795, 1850), (778, 1920), (787, 1975), (815, 2040), (850, 2110), (873, 2170), (866, 2205), (838, 2212), (790, 2188),
             (730, 2140), (690, 2100), (655, 2062), (615, 2042), (520, 2042), (455, 2036), (425, 2010), (416, 1975), (416, 1880), (404, 1828), (370, 1715), (340, 1620), (316, 1520)]
    _slab(guard, -.0252, -.0222, tort, .0009, 2)

    def disc(px, py, r, y, h, m, bev=.0008, seg=32):
        return cyl(r * _S, h, _P(px, py, y), m, rot=(math.pi / 2, 0, 0), verts=seg, bevel=bev)

    def plate(px0, py0, px1, py1, y0, y1, m, bev):
        return _slab([(px0, py0), (px1, py0), (px1, py1), (px0, py1)], y0, y1, m, bev, 3)

    for px, py in [(330, 1475), (462, 1522), (345, 1615), (398, 1800), (432, 2015), (640, 2030), (800, 1602), (822, 1745), (790, 1885), (848, 2190), (740, 2132), (800, 2060)]:
        disc(px, py, 7, -.0258, .0016, chrome_, .0004, 16)

    for cy in (1670, 1907):                                     # the two wide Jazzmaster pickups
        plate(440, cy - 46, 650, cy + 46, -.036, -.0250, cream, .0042)
        for ex in (492, 598):
            for dy in (-54, 54): disc(ex, cy + dy, 13, -.028, .006, cream)
        for i in range(6): disc(485 + i * 23.6, cy + 2, 7.5, -.0366, .0024, chrome_, .0005, 16)

    plate(448, 2096, 632, 2132, -.040, -.025, chrome_, .0032)   # bridge and saddles
    for i in range(6): plate(470 + i * 25, 2088, 488 + i * 25, 2138, -.045, -.039, chrome_, .0016)
    for px in (458, 622): disc(px, 2114, 8, -.042, .005, chrome_)

    tail = [(470, 2213), (505, 2204), (548, 2201), (590, 2204), (622, 2214), (640, 2240), (646, 2285), (636, 2304), (600, 2309), (548, 2310), (480, 2309), (446, 2302), (437, 2283), (447, 2240)]
    _slab(tail, -.0285, -.0222, chrome_, .0026, 3)
    plate(478, 2268, 610, 2284, -.0345, -.028, chrome_, .0018)
    for px, py in [(462, 2250), (625, 2250), (462, 2295), (625, 2295), (550, 2222)]: disc(px, py, 8, -.0295, .002, steel, .0004, 16)
    for i in range(6): disc(488 + i * 23, 2276, 5, -.036, .004, blk, 0, 12)

    tube([_P(598, 2236, -.032), _P(625, 2222, -.050), _P(700, 2158, -.055), _P(800, 2040, -.058), _P(852, 1935, -.060)], .0026, chrome_)   # vibrato arm
    rod(_P(850, 1938, -.060), _P(874, 1872, -.064), .0048, cream, 16); sph(.0048, _P(874, 1872, -.064), cream, seg=16)

    for px, py in [(735, 1935), (758, 2045)]:                   # volume / tone
        disc(px, py, 30, -.0262, .0024, chrome_)
        disc(px, py, 24, -.035, .016, cream, .0022, 40)
        disc(px, py, 11, -.0436, .0016, chrome_, .0004)
    disc(835, 2160, 17, -.027, .004, chrome_); disc(835, 2160, 9, -.0292, .001, blk, 0)
    disc(795, 1672, 24, -.0262, .002, chrome_); disc(795, 1672, 13, -.028, .003, chrome_)
    rod(_P(795, 1672, -.028), _P(801, 1660, -.043), .0022, chrome_, 12); sph(.0042, _P(801, 1660, -.043), cream, seg=12)
    plate(352, 1508, 394, 1526, -.028, -.025, chrome_, .001); plate(372, 1511, 384, 1523, -.032, -.027, blk, .0012)
    for cy in (1606, 1702):                                     # rhythm circuit wheels
        plate(382, cy - 25, 400, cy + 25, -.029, -.025, blk, .0022)
    for px, py in [(280, 1322), (550, 2455)]:
        rod(_P(px, py + 4, 0), _P(px, py - 16 if py < 2000 else py + 14, 0), .006, chrome_, 20)

    # neck
    _slab([(499, 528), (593, 528), (607, 1592), (484, 1592)], -.033, -.010, maple, .007, 4)
    _slab([(500, 530), (592, 530), (606.5, 1592), (598, 1597), (492, 1597), (484.5, 1592)], -.0385, -.0325, board, .0012, 2)

    def width(py):
        f = (py - 530) / (1592 - 530)
        return 500 - 15.5 * f, 592 + 14.5 * f

    ys = [530 + 1470 * (1 - 2 ** (-n / 12)) for n in range(0, 22)]
    for y_ in ys[1:]:
        a, b = width(y_); rod(_P(a, y_, -.0386), _P(b, y_, -.0386), .00085, chrome_, 8)
    plate(499, 522, 593, 533, -.0425, -.033, cream, .0012)      # nut
    for n in (3, 5, 7, 9, 15, 17, 19, 21):
        disc(546, (ys[n - 1] + ys[n]) / 2, 8, -.0386, .0006, cream, 0, 20)
    for px in (519, 573): disc(px, (ys[11] + ys[12]) / 2, 8, -.0386, .0006, cream, 0, 20)

    # headstock and tuners
    _slab(_OUT['head'], -.030, -.014, maple, .0022, 3)
    posts = [(575, 190), (560, 241), (546, 292), (532, 343), (518, 396), (505, 447)]
    for px, py in posts:
        disc(px, py, 12, -.032, .004, chrome_)
        rod(_P(px, py, -.030), _P(px, py, -.043), .0031, chrome_, 16)
        rod(_P(px, py, -.018), _P(px - 48, py - 16, -.018), .0032, chrome_, 12)
        sph(.0095, _P(px - 52, py - 17, -.018), chrome_, scale=(.85, .55, 1.0), seg=24)
    disc(578, 392, 9, -.034, .009, chrome_)                     # string tree

    for i in range(6):                                          # low E (left) to high e (right)
        post = posts[5 - i]
        r = .00062 - i * .00007
        pts = [_P(post[0], post[1], -.0425), _P(507 + i * 15.6, 528, -.0432), _P(480 + i * 25.6, 2110, -.0475), _P(488 + i * 23, 2274, -.036)]
        for a, b in zip(pts, pts[1:]): rod(a, b, r, steel, 6)

    bpy.context.view_layer.update()
    g = bpy.data.objects.new('jazzmaster', None); sc.collection.objects.link(g)
    for o in set(sc.collection.objects) - before - {g}:
        mw = o.matrix_world.copy(); o.parent = g; o.matrix_world = mw
    g.location = loc; g.rotation_euler = (lean, 0, rot)


def guitar_stand(loc, rot=0):
    from mathutils import Euler
    R = Euler((0, 0, rot)).to_matrix(); L = Vector(loc)
    m = mat('stand', '#101012', rough=.35, metal=.7); foam = mat('foam', '#0a0a0a', rough=.95)
    P = lambda x, y, z: L + R @ Vector((x, y, z))
    for sx in (-1, 1):
        rod(P(sx * .19, -.17, .012), P(0, .075, .36), .011, m); rod(P(0, .075, .36), P(sx * .02, .09, .74), .011, m)
        rod(P(sx * .115, .06, .142), P(sx * .115, -.055, .142), .011, foam); rod(P(sx * .115, -.055, .142), P(sx * .115, -.062, .19), .011, foam)
        rod(P(0, .075, .30), P(sx * .115, .06, .142), .009, m)
        sph(.016, P(sx * .19, -.17, .014), foam, seg=12)
    rod(P(0, .075, .36), P(0, .30, .012), .011, m); sph(.016, P(0, .30, .014), foam, seg=12)
    rod(P(-.05, .09, .74), P(.05, .09, .74), .012, foam)
