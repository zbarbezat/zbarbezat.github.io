"""The back room office, rebuilt from concepts/img/rooms/work_a.png.
One file per thing in blender/work/; they share this namespace and are run in order.
  blender -b --disable-autoexec -P blender/work.py -- OUT.png WIDTH SAMPLES      (CROP="u0,v0,u1,v1" for a close look)"""
ROOM, ROOM_V0, ROOM_H = "work", 110.0, 1.758
exec(open("/Users/zak/src/site-redesign/blender/room_common.py").read())
_g = open(ROOT + "blender/gear.py").read()
GEAR = ROOT + "models/gear/"
exec(_g[_g.index("def load("):_g.index("# ---------------------------------------------------------------- drums")])
PARTS = ("lib", "shell", "window", "outside", "desk", "lamp", "monitor", "laptop", "keyboard", "desktop", "chair", "board", "shelf", "radiator", "light")
for part in PARTS:
    random.seed(sum(map(ord, part)))                      # editing one part must not reshuffle the others
    path = ROOT + f"blender/work/{part}.py"
    exec(compile(open(path).read(), path, "exec"))
render(4.2, 4.0, .75)
