"""The front parlor (About), built from concepts/img/rooms/about_b.png. One file per thing in blender/about/.
  blender -b --disable-autoexec -P blender/about.py -- OUT.png WIDTH SAMPLES      (CROP="u0,v0,u1,v1" for a close look)"""
ROOM, ROOM_V0, ROOM_H = "about", 300.0, 1.32
exec(open("/Users/zak/src/site-redesign/blender/room_common.py").read())
_g = open(ROOT + "blender/gear.py").read()
GEAR = ROOT + "models/gear/"
exec(_g[_g.index("def load("):_g.index("# ---------------------------------------------------------------- drums")])
exec(open(ROOT + "blender/work/lib.py").read())                # mouldings, lofts, walnut, old paint
D = 4.95                                                       # the window wall
PARTS = ("soft", "shell", "window", "outside", "lamp", "armchair", "throw", "cat", "table", "cabinet", "turntable", "pennant", "guitar", "rug", "light")
for part in PARTS:
    random.seed(sum(map(ord, part)))
    path = ROOT + f"blender/about/{part}.py"
    exec(compile(open(path).read(), path, "exec"))
render(4.3, 3.5, 1.0)
