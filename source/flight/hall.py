# The front hall behind the Contact camera. Only the flight sees it; contact.py execs this when saving the blend.
_before = set(sc.collection.objects)
V = Vector
FLOORW = textured("hall_boards", "wood_planks_dirt", 1.3, lin("#5a3420"), rough=.38, bump=.3, stains=.3, value=1.4)
RUG = M("hall_rug", "#4a1c16", .95, grain=.35, gscale=45, bump=.8, bscale=500, spec=.1)
RUGB = M("hall_rug_edge", "#9a7c50", .95, grain=.3, gscale=60, bump=.8, bscale=500, spec=.1)
TRIM = M("hall_trim", "#7d705c", .45, grain=.07, gscale=6, bump=.3, bscale=130)
for i in range(24):                                                        # floor boards running back
    x = -1.3 + i * .117
    for y0, y1 in ((-4.6, -2.3 + (i % 3) * .5), (-2.3 + (i % 3) * .5, 1.42)):
        box(Matrix(), (x + .058, (y0 + y1) / 2, -.03), (.114, y1 - y0 - .004, .05), FLOORW, .003)
box(Matrix(), (-.06, -1.5, .001), (.74, 4.6, .012), RUGB, .004)
box(Matrix(), (-.06, -1.5, .004), (.64, 4.5, .012), RUG, .004)
for side, x, y_end in ((1, XL, -4.2), (-1, XR, -4.2)):
    wall_quad(V((x, y_end, 0)), V((x, 1.3, 0)), V((x, 1.3, 2.46)), V((x, y_end, 2.46)), PLASTER, seed=11 + side) if side > 0 else \
    wall_quad(V((x, 1.3, 0)), V((x, y_end, 0)), V((x, y_end, 2.46)), V((x, 1.3, 2.46)), PLASTER, seed=11 + side)
wainscot((XL, -4.2, 0), (XL, 1.35, 0), (1, 0, 0))
wainscot((XR, 1.35, 0), (XR, -.95, 0), (-1, 0, 0))
box(Matrix(), (0, -1.9, 2.5), (2.7, 6.2, .1), PLASTER, 0)                  # ceiling
# the vestibule doorway, finished all the way round
for x0, x1 in ((xx(40, 2.0), xx(206, 2.0)), (xx(1916, 2.0), xx(2180, 2.0))):
    box(Matrix(), ((x0 + x1) / 2, 2.045, 1.98), (x1 - x0, .09, .9), JAMB, .006)
    box(Matrix(), ((x0 + x1) / 2, 2.045, .09), (x1 - x0, .09, .18), JAMB, .006)
box(Matrix(), ((XL + XR) / 2, 2.045, 2.33), (XR - XL, .09, .24), JAMB, .006)
for x0, x1 in ((XL, xx(40, 2.0)), (xx(2180, 2.0), XR)):
    box(Matrix(), ((x0 + x1) / 2, 2.05, 1.23), (x1 - x0 + .01, .07, 2.46), TRIM, .004)
# stairs going up toward the back
RUN, RISE, sx0 = .26, .19, .42
for i in range(12):
    y = -1.05 - i * RUN
    box(Matrix(), ((sx0 + XR) / 2, y - RUN / 2, i * RISE / 2), (XR - sx0, RUN, max(.01, i * RISE)), TRIM, .004)
    box(Matrix(), ((sx0 + XR) / 2, y - RUN / 2 + .012, (i + 1) * RISE - .02), (XR - sx0 + .03, RUN + .03, .04), FLOORW, .008)
    box(Matrix(), ((sx0 + XR) / 2, y - .004, (i + .5) * RISE - .02), (XR - sx0, .008, RISE - .03), TRIM, .002)
    for k in (.25, .75):
        yy_ = y - RUN * k; z = (i + 1) * RISE
        cyl(Matrix(), (sx0 + .035, yy_, z + .39 + (.5 - k) * RISE / 2), .012, .78 + (.5 - k) * RISE, TRIM, 10)
box(Matrix(), (sx0 + .035, -.99, .56), (.085, .085, 1.12), JAMB, .012)
box(Matrix(), (sx0 + .035, -.99, 1.14), (.11, .11, .05), JAMB, .02)
tube([(sx0 + .035, -.99, 1.04), (sx0 + .035, -1.05 - 11 * RUN, 1.04 + 10.5 * RISE)], .028, JAMB, 0)
# the back of the hall: a doorway onto a warm kitchen
for x0, x1, z0, z1 in ((XL, -.78, 0, 2.46), (.12, XR, 0, 2.46), (-.78, .12, 2.05, 2.46)):
    box(Matrix(), ((x0 + x1) / 2, -4.25, (z0 + z1) / 2), (x1 - x0, .1, z1 - z0), PLASTER, 0)
for x in (-.81, .15): box(Matrix(), (x, -4.18, 1.04), (.09, .04, 2.1), TRIM, .008)
box(Matrix(), (-.33, -4.18, 2.1), (1.09, .045, .1), TRIM, .008)
box(Matrix(), (-.33, -5.1, 1.2), (1.8, .06, 2.6), M("kitchen_wall", "#b98d55", .9, grain=.1, gscale=5), 0)
box(Matrix(), (-.33, -4.7, -.03), (1.8, .9, .05), FLOORW, 0)
box(Matrix(), (-.5, -4.95, .45), (.75, .3, .9), JAMB, .008)
box(Matrix(), (-.5, -4.93, .92), (.82, .36, .04), FLOORW, .006)
for x, z, r, h in ((-.72, .94, .055, .16), (-.55, .94, .035, .24), (-.3, .94, .08, .07)):
    cyl(Matrix(), (x, -4.93, z + h / 2), r, h, CERAMIC, 24)
# pictures and a ceiling globe
for y, z, w, h in ((-.55, 1.55, .34, .44), (-1.15, 1.62, .26, .32), (-2.3, 1.55, .44, .34)):
    box(Matrix(), (XL + .016, y, z), (.03, w, h), JAMB, .008)
    box(Matrix(), (XL + .033, y, z), (.006, w - .05, h - .05), PAPERW, .001)
    box(Matrix(), (XL + .037, y, z - h * .04), (.003, w * .55, h * .5), M(f"print{z}{y}", "#6f6650", .7, grain=.6, gscale=14), .001)
glow_ = M("globe_glow", (1.0, .72, .42), .5, emit=4)
cyl(Matrix(), (-.1, -1.7, 2.43), .11, .05, BRASS, 32)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.11, location=(-.1, -1.7, 2.31), segments=32, ring_count=16)
bpy.context.object.data.materials.append(glow_); bpy.context.object.visible_shadow = False
for loc, energy, size, col in (((-.1, -1.7, 2.18), 16, .25, (1.0, .7, .42)), ((-.3, -4.7, 2.2), 14, .5, (1.0, .66, .36)), ((-.4, .6, 2.3), 6, .5, (1.0, .72, .46))):
    L_ = area(loc, (loc[0], loc[1], 0), energy, col, size); L_.name = "hall_light"
for o in set(sc.collection.objects) - _before:
    if not o.name.startswith("hall_"): o.name = "hall_" + o.name
