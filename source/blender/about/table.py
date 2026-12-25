"""A little round side table and its mug."""
TW = timber("table_walnut", "#3c1b0b", .24, "x", 2.0)
TL = timber("table_leg", "#321608", .3, "z", 2.5)
td = 4.4
c = V((xx(945, td), td, 0)); top = zz(682, td); R_ = px(87, td)
lathe(Matrix.Translation(c), [(R_ - .014, top - .03), (R_, top - .018), (R_, top - .006), (R_ - .006, top), (0, top)], TW, 72)
lathe(Matrix.Translation(c), [(R_ * .72, top - .055), (R_ * .72, top - .03)], TL, 48)
feet = []
for a in (math.radians(x) for x in (215, 325, 35, 145)):
    p0 = c + V((R_ * .62 * math.cos(a), R_ * .62 * math.sin(a), top - .03)); p1 = c + V((R_ * .86 * math.cos(a), R_ * .86 * math.sin(a), .004))
    ax = p0 - p1
    lathe(Matrix.Translation(p1) @ ax.to_track_quat("Z", "Y").to_matrix().to_4x4(), [(.011, 0), (.013, .01), (.019, ax.length * .7), (.022, ax.length)], TL, 24)
    feet.append(p1.lerp(p0, .26))
for i in range(4): tube([feet[i], feet[(i + 1) % 4]], .008, TL, 0)
MUG = speckled("parlor_mug", "#d8c8a4", "#4a3018", .9, 230)
mc = c + V((-.006, -.03, top))
r = px(23, td); hh = px(52, td)
lathe(Matrix.Translation(mc), [(r * .84, 0), (r * .98, .005), (r, .014), (r * .995, hh - .006), (r, hh), (r * .93, hh + .002), (r * .9, hh - .006), (r * .88, .012), (0, .01)], MUG, 64, False)
cyl(Matrix(), mc + V((0, 0, hh - .012)), r * .89, .002, M("tea", "#3a1c08", .05, coat=1.0), 48)
hz = lambda f: mc + V((0, 0, hh * f))
tube([hz(.8) + V((r * .93, 0, 0)), hz(.82) + V((r * 1.4, 0, 0)), hz(.55) + V((r * 1.62, 0, 0)), hz(.27) + V((r * 1.34, 0, 0)), hz(.2) + V((r * .93, 0, 0))], .0062, MUG, 10, 6)
