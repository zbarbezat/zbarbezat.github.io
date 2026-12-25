"""The external monitor on its gas arm, and the editor drawn on both screens (real text, real geometry)."""
import re
MONO = bpy.data.fonts.load("/System/Library/Fonts/Menlo.ttc")
def glow(hx, s=1.0):
    name = "ui_%s_%g" % (hx[1:], s)
    if name in MATS: return MATS[name]
    m = M(name, "#000000", .4, spec=0)
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Emission Color"].default_value = (*lin(hx), 1); b.inputs["Emission Strength"].default_value = s
    return m
def _adv():
    cu = bpy.data.curves.new("m", "FONT"); cu.body, cu.size, cu.font = "M" * 41, 1.0, MONO
    o = link(bpy.data.objects.new("m", cu)); bpy.context.view_layer.update(); w = o.dimensions.x
    bpy.data.objects.remove(o); return w / 40.82                # 40 advances plus one glyph's ink
ADV = _adv()

class Screen:
    """draw on a flat screen: (x, y) in metres from its top-left corner"""
    def __init__(self, origin, right, down):
        self.o, self.r, self.d = origin, right, down
        self.n = right.cross(down).normalized()
        if self.n.y > 0: self.n = -self.n
    def p(self, x, y, lift): return self.o + self.r * x + self.d * y + self.n * lift
    def rect(self, x, y, w, h, hx, layer=1):
        obj("ui", [self.p(a, b, .0004 * layer) for a, b in ((x, y), (x + w, y), (x + w, y + h), (x, y + h))], [(0, 1, 2, 3)], glow(hx))
    def text(self, x, y, s, size, hx, layer=5, bright=1.15):
        cu = bpy.data.curves.new("c", "FONT"); cu.body, cu.size, cu.font = s, size, MONO
        cu.align_y = "CENTER"; cu.offset = size * .012; cu.materials.append(glow(hx, bright))
        o = link(bpy.data.objects.new("c", cu))
        rot = Matrix((self.r, -self.d, self.r.cross(-self.d))).transposed().to_4x4()
        o.matrix_world = Matrix.Translation(self.p(x, y, .0004 * layer)) @ rot
    def code(self, x, y, line, size, width):
        cw = size * ADV
        for m_ in re.finditer(r"//.*|#.*$|'[^']*'|\b\d[\d.]*\b|\w+|[^\w\s']+", line):
            tok, i = m_.group(0), m_.start()
            if tok.startswith(("//", "#")): ink = "#6a7680"
            elif tok.startswith("'"): ink = "#a6cf7e"
            elif tok in ("const", "let", "function", "return", "for", "of", "if", "else", "export", "import", "from", "new", "void", "float", "vec2", "vec3", "uniform"): ink = "#e08a86"
            elif tok[0].isdigit(): ink = "#e0b46a"
            elif re.match(r"\w+$", tok) and line[m_.end():].startswith("("): ink = "#7cc0f0"
            elif re.match(r"\w+$", tok): ink = "#c6cfd9"
            else: ink = "#8fa2b4"
            if x + (i + len(tok)) * cw < width: self.text(x + i * cw, y, tok, size, ink)

    def editor(self, w, h, tabs, tree, lines, rows, first=1, side=.19, at_line=8):
        u = h / 100                                             # one percent of the screen height
        self.rect(0, 0, w, h, "#15181d", 1)
        self.rect(0, 0, w, 5 * u, "#22272e", 2)                                       # title bar
        for i, c in enumerate(("#e0665c", "#dcae4a", "#66b257")): self.rect((1.5 + i * 2.6) * u, 1.8 * u, 1.5 * u, 1.5 * u, c, 3)
        self.text(w * .42, 2.5 * u, "site-redesign", 2.6 * u, "#8c97a2")
        self.rect(0, 5 * u, 5.5 * u, h - 8.6 * u, "#1b1f25", 2)                        # activity bar
        for i, y_ in enumerate((8, 16, 24, 32)):
            c = "#d5dde6" if i == 0 else "#66717c"
            self.rect(1.7 * u, y_ * u, 2.2 * u, 2.8 * u, c, 3); self.rect(2.2 * u, (y_ + .55) * u, 1.2 * u, 1.7 * u, "#1b1f25", 4)
        sw = w * side; sx = 5.5 * u
        self.rect(sx, 5 * u, sw, h - 8.6 * u, "#1a1e24", 2)
        self.text(sx + 1.5 * u, 7.6 * u, "EXPLORER", 2.2 * u, "#8c97a2")
        for i, (depth, name, kind) in enumerate(tree):
            y_ = (12 + i * 3.9) * u
            if kind == "open": self.rect(sx, y_ - 1.9 * u, sw, 3.8 * u, "#2b323b", 3)
            self.rect(sx + (1.5 + depth * 2.2) * u, y_ - .9 * u, 1.6 * u, 1.8 * u, {"dir": "#8a98a8", "js": "#d8b84e", "open": "#d8b84e", "py": "#5c93c9", "html": "#d07850", "img": "#8cae7c"}[kind], 4)
            self.text(sx + (4 + depth * 2.2) * u, y_, name, 2.5 * u, "#e4e9ee" if kind == "open" else "#a4aeb9")
        ex = sx + sw
        self.rect(ex, 5 * u, w - ex, 5 * u, "#1c2026", 2)                              # tabs
        tx_ = ex
        for i, name in enumerate(tabs):
            tw_ = (len(name) * 2.5 * ADV + 6) * u
            self.rect(tx_, 5 * u, tw_ - .3 * u, 5 * u, "#15181d" if i == 0 else "#22272e", 3)
            if i == 0: self.rect(tx_, 5 * u, tw_ - .3 * u, .5 * u, "#7cc0f0", 4)
            self.text(tx_ + 2 * u, 7.6 * u, name, 2.5 * u, "#e4e9ee" if i == 0 else "#7d8894")
            tx_ += tw_
        lh = (h - 14.5 * u) / rows; size = lh * .78
        gut = ex + 4 * size * ADV
        mm = w * .07
        for i, ln in enumerate(lines[:rows]):
            y_ = 11.5 * u + lh * (i + .5)
            if i == at_line: self.rect(ex, y_ - lh / 2, w - ex - mm, lh, "#222831", 3)
            self.text(ex + 1 * u, y_, "%3d" % (first + i), size, "#6a7682" if i != at_line else "#e4e9ee")
            self.code(gut + 1.5 * u, y_, ln, size, w - mm)
            if i == at_line: self.caret = (gut + 1.5 * u + len(ln) * size * ADV, y_, size)
        self.rect(w - mm, 10 * u, mm, h - 13.6 * u, "#181c22", 3)                       # minimap
        for i, ln in enumerate((lines * 2)[:int((h - 14 * u) / (1.05 * u))]):
            s = len(ln) - len(ln.lstrip())
            if ln.strip():
                self.rect(w - mm + (1 + s * .5) * u, (11 + i * 1.05) * u, min(mm - 2 * u, len(ln.strip()) * .26 * u), .55 * u, "#4f6478" if not ln.strip().startswith("//") else "#465058", 4)
        self.rect(w - .7 * u, 14 * u, .5 * u, 22 * u, "#5a6570", 6)
        self.rect(0, h - 3.6 * u, w, 3.6 * u, "#245a86", 2)                             # status bar
        self.text(2 * u, h - 1.8 * u, "redesign*   0 errors", 2.2 * u, "#eef4fa")
        self.text(w - 34 * u, h - 1.8 * u, "Ln %d  UTF-8" % (first + at_line), 2.2 * u, "#eef4fa")

def excerpt(path, start, n):
    """n lines of a real file of this site, from the first line containing `start`, indentation trimmed"""
    src = open(ROOT + path).read().split("\n")
    i = next(k for k, ln in enumerate(src) if start in ln)
    got = src[i:i + n]; pad = min(len(l) - len(l.lstrip()) for l in got if l.strip())
    return [l[pad:] for l in got], i + 1
FLICKER, FLICKER_AT = excerpt("concepts/room_model.js", "const flicker=ms=>", 18)
TREE = [(0, "concepts", "dir"), (1, "look.js", "js"), (1, "room_model.js", "open"), (1, "street_look.js", "js"), (1, "d26.html", "html"), (1, "build_d26.py", "py"),
        (0, "blender", "dir"), (1, "work", "dir"), (2, "desk.py", "py"), (2, "lamp.py", "py"), (2, "window.py", "py"), (2, "chair.py", "py"), (1, "room_post.py", "py"),
        (0, "street", "dir"), (1, "depth.png", "img"), (0, "index.html", "html")]

# ---------------------------------------------------------------- the monitor itself
md = 4.34
def plate(u0, u1, v0, v1, d, t, m, r):
    a, b = at(u0, v1, d), at(u1, v0, d)
    T = Matrix.Translation(((a.x + b.x) / 2, d + t, (a.z + b.z) / 2)) @ Matrix.Rotation(math.pi / 2, 4, "X")
    slab(T, b.x - a.x, b.z - a.z, t, r, m, .0022)
plate(1036, 1401, 302, 537, md, .016, BLKS, .008)
plate(1080, 1360, 340, 500, md + .016, .03, MATTE, .03)          # the housing behind
scr = Screen(at(1042.5, 308, md - .0012), V((1, 0, 0)), V((0, 0, -1)))
scr.editor(px(353, md), px(215, md), ["room_model.js", "look.js"], TREE, FLICKER, 18, FLICKER_AT, side=.17, at_line=10)
cx, cy, cs = scr.caret
def photo(p): return (1024 + p.x * F / p.y, V0 + (H - p.z) * F / p.y)
(u0, v0), (u1, v1) = photo(scr.p(cx, cy - cs * .55, 0)), photo(scr.p(cx + cs * .16, cy + cs * .55, 0))
print("CURSOR [%.4f,%.4f,%.4f,%.4f]" % (u0 / 2048, v0 / 1152, u1 / 2048, v1 / 1152))
scr.text(px(163, md), px(222, md), "UltraFine", px(6.5, md), "#5a5f66", bright=.5)
# arm: desk clamp, post, two flat gas-spring links with their knuckles
ad = 4.47
base = at(1365, 626, ad); base.z = TOP
lathe(Matrix.Translation(base), [(.062, 0), (.062, .012), (.056, .017), (0, .018)], MATTE, 48)
cyl(Matrix(), base + V((0, 0, .055)), .028, .08, BLKS, 32)
cyl(Matrix(), base + V((0, 0, .1)), .031, .014, MATTE, 32)
def link_(a, b, w=.042, t=.03):
    ax = b - a
    T = Matrix.Translation(a) @ ax.to_track_quat("X", "Z").to_matrix().to_4x4()
    for off, k in ((w * .2, 1.0), (-w * .28, .5)):
        ring = lambda x: [T @ V((x, y, z + off)) for y, z in rrect(t, w * .48 * k + .006, .006)]
        loft([ring(0), ring(ax.length)], BLKS if k == 1 else MATTE, smooth=50)
def knuckle(p, r=.027):
    cyl(Matrix(), p, r, .05, BLKS, 32, .004, "y"); cyl(Matrix(), p + V((0, -.027, 0)), r * .5, .006, MATTE, 24, .001, "y")
j0 = at(1365, 582, ad); j1 = at(1443, 522, ad - .02); j2 = at(1443, 490, ad - .02); j3 = at(1394, 452, md + .09)
link_(j0, j1); link_(j2, j3)
cyl(Matrix(), (j1 + j2) / 2, .021, (j2 - j1).length + .02, BLKS, 28)
for p in (j0, j1, j2): knuckle(p)
cyl(Matrix(), j3, .022, .06, MATTE, 24, .003, "y")
tube([at(1372, 590, ad + .02), at(1430, 545, ad + .03), at(1452, 500, ad + .03), at(1410, 455, md + .1)], .0035, MATTE, 8)
