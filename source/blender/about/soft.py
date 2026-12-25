"""Upholstery and cloth: fabrics, soft cushions, piping."""
def fabric(name, color, rough=.85, scale=3.2, bump=1.6, stripe=0.0, sheen=.6):
    """a scanned weave recoloured, with worn patches, corduroy ribs and the pale fuzz that catches side light"""
    m = scanned_(name, "denim_fabric_04", scale, color, rough, bump, .9)
    nt = m.node_tree; L = nt.links.new; b = nt.nodes["Principled BSDF"]
    n = Nodes.__new__(Nodes); n.nt, n.L, n.b = nt, L, b
    n.pos = nt.nodes.new("ShaderNodeNewGeometry").outputs["Position"]
    col = b.inputs["Base Color"].links[0].from_socket
    col = n.mix(n.math("MULTIPLY", n.ramp(n.noise(5, 6), .5, .72), .7), col, tuple(min(1, c * 1.9) for c in lin(color)))   # rubbed bare
    if stripe:
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(n.pos, sep.inputs[0])
        rib = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", n.math("ADD", sep.outputs["X"], n.math("MULTIPLY", n.noise(9, 2), .02)), stripe)), .5))
        col = n.mix(n.ramp(rib, .12, .34, 0, .55), col, tuple(c * .4 for c in lin(color)))
        under = b.inputs["Normal"].links[0].from_socket
        L(n.bump(rib, .8, .004, under), b.inputs["Normal"])
    L(col, b.inputs["Base Color"])
    b.inputs["Sheen Weight"].default_value = sheen; b.inputs["Sheen Roughness"].default_value = .35
    b.inputs["Sheen Tint"].default_value = (*tuple(min(1, c * 4) for c in lin(color)), 1)
    return m

def wrinkle(o, amp, scale=9.0, seed=0.0):
    """push a skin about with noise, along its own normals"""
    me = o.data; me.update()
    nrm = [v.normal.copy() for v in me.vertices]
    for v, nm in zip(me.vertices, nrm):
        v.co += nm * (amp * mnoise.noise(v.co * scale + Vector((seed, seed, seed))))
    return o

def pillow(T, w, d_, h, r, m, crown=0.0, amp=.006, seed=0.0, n=40):
    """a stuffed box: rounded in plan and in section, domed on top; (0,0,0) is the middle of its underside"""
    rings = []
    prof = [(.0, .9), (.06, .965), (.18, 1.0), (.5, 1.012), (.82, 1.0), (.94, .965), (1.0, .9)]
    def ring(z, k, lift):
        pts = []
        base = rrect(w * k if k < 1 else w + (k - 1) * .5, d_ * k if k < 1 else d_ + (k - 1) * .5, r * k, 9)
        for x, y in base:
            dome = lift * max(0, 1 - (2 * x / w) ** 2) * max(0, 1 - (2 * y / d_) ** 2)
            pts.append(T @ V((x, y, z + dome)))
        return pts
    for t, k in prof: rings.append(ring(t * h, k, crown * t))
    for k in (.72, .48, .24, .04): rings.append(ring(h, k, crown))
    o = loft(rings, m, smooth=70)
    wrinkle(o, amp, 11, seed)
    return o

def piping(pts, m, r=.0055):
    tube([Vector(p) for p in pts], r, m, 0, 3)
