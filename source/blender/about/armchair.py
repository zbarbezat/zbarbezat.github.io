"""An old club chair in olive corduroy: rolled arms, a deep loose cushion, turned feet."""
OLIVE = fabric("olive_cord", "#44350c", stripe=55, sheen=1.0)
OLIVE_P = fabric("olive_plain", "#382a09", scale=4.0)
CHAIR = frame((xx(615, 4.2), 4.2, 0), rz=math.radians(15))
def L_(x, y, z): return CHAIR @ V((x, y, z))
# base and skirt
pillow(CHAIR @ Matrix.Translation((0, .03, .13)), .9, .76, .175, .07, OLIVE, amp=.01, seed=3)
piping([L_(x, y + .03, .135) for x, y in rrect(.912, .772, .07, 8)] + [L_(.456 - .07, .03 + .386, .135)], OLIVE_P)
# seat cushion, proud of the arms' fronts
pillow(CHAIR @ Matrix.Translation((0, -.07, .3)), .6, .66, .13, .085, OLIVE, crown=.028, amp=.022, seed=8)
for z in (.318, .414):
    piping([L_(x, y - .07, z) for x, y in rrect(.608, .668, .085, 9)], OLIVE_P, .005)
# arms: a panel with a fat roll on top that flares over the front
def arm(side):
    x = side * .385
    def section(y, rr, zc, k=1.0):
        pts = []
        for i in range(32):
            a = 2 * math.pi * i / 32
            cx, cz = math.cos(a), math.sin(a)
            if cz >= -.2:                                   # the roll
                p = (x + side * .022 + cx * rr * 1.08 * k, zc + cz * rr * k)
            else:                                           # down the panel to the base
                p = (x + max(-.07, min(.07, cx * .11)) * k, max(.2, zc + cz * (zc - .2) / .98 * (1.0 if k == 1 else k)))
            pts.append(L_(p[0], y, p[1]))
        return pts
    ys = [(-.405, .5), (-.395, .86), (-.37, 1.0), (-.2, .98), (.05, .95), (.25, .93), (.36, .9)]
    o = loft([section(y, .098, .535, k) for y, k in ys], OLIVE, smooth=60)
    wrinkle(o, .014, 13, side * 5)
    # the sewn welt around the scroll, and the pleats gathering into its centre
    face = section(-.396, .098, .535, .9)
    piping(face + face[:1], OLIVE_P, .0032)
    for k in range(9):                                      # gathered pleats instead of a drawn scroll
        a = math.pi * (.1 + .2 * k + .5) if side < 0 else math.pi * (.5 - .2 * k)
        piping([L_(x + side * .022 + math.cos(a) * r, -.402 - (.006 if r < .04 else 0), .535 + math.sin(a) * r) for r in (.082, .055, .03, .012)], OLIVE_P, .0016)
arm(-1); arm(1)
# the back: a tall stuffed slab, leaning, rounded across the top
def back():
    rings = []
    for z, w, th, y in ((.28, .7, .16, .3), (.42, .7, .2, .3), (.62, .72, .22, .315), (.8, .73, .21, .345), (.89, .71, .18, .365), (.94, .66, .13, .375), (.962, .52, .06, .378)):
        rings.append([L_(x_, y + y_, z + .014 * max(0, 1 - (2 * x_ / w) ** 2)) for x_, y_ in rrect(w, th, th * .46, 9)])
    o = loft(rings, OLIVE, smooth=70)
    wrinkle(o, .019, 10, 2)
back()
piping([L_(x_, .262 + (z - .28) * .07, z) for x_, z in ((-.34, .42), (-.355, .62), (-.355, .82), (-.325, .885), (-.24, .922), (0, .936), (.24, .922), (.325, .885), (.355, .82), (.355, .62), (.34, .42))], OLIVE_P, .005)
# turned feet
FOOT = timber("chair_foot", "#3a1a0a", .3, "z", 3.0)
for sx, sy in ((-.39, -.3), (.39, -.3), (-.39, .36), (.39, .36)):
    lathe(Matrix.Translation(L_(sx, sy, 0)), [(.022, 0), (.028, .012), (.022, .024), (.036, .05), (.042, .08), (.036, .1), (.03, .112), (.044, .118), (.044, .135)], FOOT, 32)
