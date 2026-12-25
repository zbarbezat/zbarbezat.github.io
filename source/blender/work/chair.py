"""The Aeron (model by pistolgripmedia), repainted graphite, with a woven pellicle of our own."""
chair = load("aeron"); co_ = list(chair.values())
FRAME = M("frame_black", "#151517", .42, bump=.35, bscale=700, grain=.06)
PAD = M("arm_pad", "#19191c", .36, bump=.6, bscale=500)
for k, o in chair.items():
    paint(o, PAD if "Graphite" not in o.data.materials[0].name else FRAME)
def pellicle(name, along, across, ribs, warp):
    """ribs run one way (world axis), fine warp threads the other; gaps are half see-through"""
    n = Nodes(name)
    sep = n.nt.nodes.new("ShaderNodeSeparateXYZ"); n.L(n.pos, sep.inputs[0])
    wob = n.math("MULTIPLY", n.ramp(n.noise(14, 2), 0, 1, -.5, .5), .006)
    def wave(src, freq):
        return n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FRACT", n.math("MULTIPLY", n.math("ADD", src, wob), freq)), .5))   # 0..0.5 triangle
    s = {"x": sep.outputs["X"], "y": sep.outputs["Y"], "z": sep.outputs["Z"]}
    rib = n.ramp(wave(s[along], ribs), .16, .3, 1, 0)
    thr = n.ramp(wave(s[across], warp), .2, .32, 1, 0)
    solid = n.math("MAXIMUM", rib, n.math("MULTIPLY", thr, .75))
    n.set("Base Color", n.mix(rib, lin("#0c0b0a"), lin("#2a2621")))
    n.set("Roughness", .42); n.set("Specular IOR Level", .25)
    n.set("Alpha", n.ramp(solid, 0, 1, .28, 1))
    n.set("Normal", n.bump(n.math("ADD", rib, n.math("MULTIPLY", thr, .35)), .8, .0016))
    return n.m
paint(chair["Object_16"], pellicle("pell_back", "x", "z", 150, 60))
paint(chair["Object_14"], pellicle("pell_seat", "y", "x", 120, 55))
mn, mx = bounds(co_); seat = chair["Object_14"]; a_, b2_ = bounds([seat]); pivot = (a_ + b2_) / 2
s = 1.1 / (mx.z - mn.z)
place(co_, Matrix.Translation((xx(1292, 3.45), 3.45, .014)) @ Matrix.Rotation(math.radians(196), 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation((-pivot.x, -pivot.y, -mn.z)))
