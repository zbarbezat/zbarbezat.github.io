# window AC units, utility pole and porch lantern; exec'd by statics.py (same camera helpers)
def ray(u, v, y): return at(u, v, y)
def mesh(name, verts, faces, m, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.materials.append(m)
    for p in me.polygons: p.use_smooth = smooth
    return link(bpy.data.objects.new(name, me))
def quad(q, u, v):                                             # bilinear point in [TL, TR, BR, BL]
    return q[0].lerp(q[1], u).lerp(q[3].lerp(q[2], u), v)

C = 36.0; D = .38
ac_body = mat('acb', (.52, .50, .44), .5, .2, grime=(.10, .085, .06), scale=5, bump=.08)
ac_slat = mat('acs', (.17, .175, .16), .45, .6, grime=(.06, .055, .045), scale=8, bump=.05)
ac_dark = mat('acd', (.012, .012, .012), .8)
# traced on the photo: origin, zoom, front face TL TR BR BL, back edge of the side face (top, bottom)
ACS = [((148,343), 3.2, [(140,40),(402,78),(394,262),(128,228)], [(80,70),(78,240)]),
       ((680,405), 3.2, [(175,46),(390,72),(388,222),(170,198)], [(116,62),(108,208)]),
       ((675,835), 3.2, [(170,80),(392,84),(388,243),(167,243)], [(104,80),(105,238)]),
       ((1585,510), 4.0, [(208,68),(376,88),(372,252),(206,232)], [(102,80),(106,238)]),
       ((1555,845), 4.0, [(200,55),(372,60),(370,243),(202,243)], [(102,48),(104,240)]),
       ((2253,915), 6.4, [(245,52),(370,56),(368,274),(242,274)], [(96,44),(96,270)])]
import json
_G = json.load(open("/Users/zak/src/site-redesign/street/grid.json"))
def _fit(key):
    tl, tr, br, bl = [Vector((*p, 0)) for p in _G[key]]
    pt = lambda u, v: tl.lerp(tr, u).lerp(bl.lerp(br, u), v)
    front = [pt(.18, .795), pt(.90, .80), pt(.90, 1.005), pt(.18, 1.0)]
    back = [pt(.08, .815), pt(.08, .995)]
    return ((0, 0), 1.0, [(p.x, p.y) for p in front], [(p.x, p.y) for p in back])
ACS = [_fit(k) for k in ("A1", "B1", "gB", "D1", "gD", "G1")]
for (ox, oy), s, front, back in ACS:
    px = [(ox + u / s, oy + v / s) for u, v in front]; bk = [(ox + u / s, oy + v / s) for u, v in back]
    yf = (C - D * 1.414) / (1 - (sum(p[0] for p in px) / 4 - 1280) / F)
    yb = C / (1 - (bk[0][0] - 1280) / F)
    f = [ray(u, v, yf) for u, v in px]; bt, bb = (ray(u, v, yb) for u, v in bk)
    n = (f[1] - f[0]).cross(f[3] - f[0]).normalized()
    if n.y > 0: n = -n                                        # toward the camera
    depth = -n * D
    V = f + [bt, f[1] + depth, f[2] + depth, bb]              # 0-3 front, 4 back TL, 5 back TR, 6 back BR, 7 back BL
    mesh('acbox', V, [(0,1,2,3), (0,3,7,4), (0,4,5,1), (3,2,6,7), (1,5,6,2)], ac_body)
    def plate(u0, u1, v0, v1, lift, m):
        mesh('p', [quad(f, u0, v0) + n * lift, quad(f, u1, v0) + n * lift, quad(f, u1, v1) + n * lift, quad(f, u0, v1) + n * lift], [(0,1,2,3)], m)
    plate(.12, .88, .18, .84, .004, ac_dark)
    for i in range(11):
        v = .19 + i * .059; plate(.13, .87, v, v + .036, .012 + .002 * (i % 2), ac_slat)
    for u0, u1, v0, v1 in ((0, 1, 0, .085), (0, 1, .915, 1), (0, .055, .085, .915), (.945, 1, .085, .915), (.49, .505, .1, .9)):
        plate(u0, u1, v0, v1, .022, ac_body)
    side = [f[0], bt, bb, f[3]]                                # accordion filler with its ribs
    sn = (side[1] - side[0]).cross(side[3] - side[0]).normalized()
    if sn.y > 0: sn = -sn
    for u in (.28, .52, .76):
        mesh('rib', [quad(side, u, .08) + sn * .012, quad(side, u + .06, .08) + sn * .012, quad(side, u + .06, .92) + sn * .012, quad(side, u, .92) + sn * .012], [(0,1,2,3)], ac_dark)

# utility pole: covers the photographed one
def wood():
    m = mat('wood', (.085, .058, .038), .85)
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (22, 22, .9); nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1; nz.inputs['Detail'].default_value = 9; nz.inputs['Roughness'].default_value = .72
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .38; e[0].color = (.018, .012, .008, 1); e[1].position = .66; e[1].color = (.17, .12, .075, 1)
    nt.links.new(nz.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], b.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .9; bp.inputs['Distance'].default_value = .04
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    return m
PY = 37.9
def span(u0, u1, v):
    return ray((u0 + u1) / 2, v, PY), (u1 - u0) * PY / F / 2
rings, seg = [], 48
pts = [(1158, 2159, 2203), (900, 2156, 2197), (700, 2151, 2191), (350, 2148, 2185), (0, 2144, 2177), (-40, 2143, 2176)]
for (va, a0, a1), (vb, b0, b1) in zip(pts, pts[1:]):
    for i in range(24):
        t = i / 24; rings.append(span(a0 + (b0 - a0) * t, a1 + (b1 - a1) * t, va + (vb - va) * t))
V = []
for c, r in rings:
    for i in range(seg):
        a = 2 * math.pi * i / seg; rr = r * (1.03 + .10 * noise.noise(Vector((math.cos(a) * 3, math.sin(a) * 3, c.z * .5))))
        V.append(c + Vector((rr * math.cos(a), rr * math.sin(a), 0)))
mesh('pole', V, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(rings) - 1) for i in range(seg)], wood(), True)
iron = mat('iron', (.06, .06, .058), .5, .9, grime=(.05, .03, .02), scale=6)
def box(u0, v0, u1, v1, y, deep, m):
    q = [ray(u0, v0, y), ray(u1, v0, y), ray(u1, v1, y), ray(u0, v1, y)]; d = Vector((0, deep, 0))
    o = mesh('bx', q + [p + d for p in q], [(0,1,2,3), (0,4,5,1), (1,5,6,2), (2,6,7,3), (3,7,4,0)], m)
    bv = o.modifiers.new('b', 'BEVEL'); bv.width = .025; bv.segments = 2
for v, u0, u1 in ((618, 2150, 2193), (668, 2151, 2194), (290, 2147, 2184), (262, 2147, 2184), (345, 2148, 2185), (50, 2144, 2179)):
    box(u0, v, u1, v + 3.5, PY - .24, .2, iron)
meter = mat('meter', (.24, .23, .20), .5, .5, grime=(.09, .07, .05), scale=4)
box(2184, 609, 2221, 680, PY - .45, .3, meter); box(2209, 622, 2217, 632, PY - .47, .05, iron)
tube([ray(2196, 610, PY - .3), ray(2192, 520, PY - .25), ray(2188, 440, PY - .2)], .012, meter)
tube([ray(u, v, PY - .2) for u, v in ((2146, 62), (2135, 72), (2136, 108))], .028, iron)
box(2126, 76, 2145, 107, PY - .2, .22, meter)

# porch lantern by the front door
LYN = 33.4
def hexring(u, v, half_px, y=LYN):
    c = ray(u, v, y); r = half_px * y / F
    return [c + Vector((r * math.cos(a), r * math.sin(a) * .7, 0)) for a in (math.radians(60 * i) for i in range(6))]
black = mat('blk', (.025, .02, .014), .42, .85, grime=(.09, .06, .025), scale=30)
def loft(name, rings, m):
    V = [p for r in rings for p in r]; n = len(rings)
    return mesh(name, V, [(j * 6 + i, j * 6 + (i + 1) % 6, (j + 1) * 6 + (i + 1) % 6, (j + 1) * 6 + i) for j in range(n - 1) for i in range(6)], m)
glow = mat('lg', (1, .8, .5), .2, emit=(1, .66, .28), strength=4.5)
top, bot = hexring(1122, 716, 13.5), hexring(1121.5, 743, 10.5)
loft('lglass', [bot, top], glow)
for a, b in zip(bot, top): tube([a, b], .013, black)
for r in (top, bot):
    for i in range(6): tube([r[i], r[(i + 1) % 6]], .016, black)
loft('lroof', [hexring(1122, 717, 17), hexring(1122, 710, 11), hexring(1122, 704, 6), hexring(1122, 702, .5)], black)
loft('lbase', [hexring(1121.5, 747, 2), hexring(1121.5, 744, 11.5), hexring(1121.5, 742, 11)], black)
tube([ray(1122, 702, LYN), ray(1122, 697, LYN)], .022, black)
bulb = mat('bulb', (1, .9, .7), .3, emit=(1, .85, .55), strength=40)
tube([ray(1122, 724, LYN - .12), ray(1122, 735, LYN - .12)], .035, bulb)
