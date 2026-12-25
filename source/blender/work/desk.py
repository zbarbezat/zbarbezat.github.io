"""The walnut desk: rounded top, a three-drawer pedestal with carved pulls, turned splayed legs."""
FD = 3.93
x0, x1 = xx(338, FD), xx(1602, FD)
BACK_ = 4.575
slab(Matrix.Translation(((x0 + x1) / 2, (FD + BACK_) / 2, TOP - .036)), x1 - x0, BACK_ - FD, .036, .024, WALNUT, .012)
# pedestal: a carcass whose edges stand proud of the three fronts
cy_, cd_ = 4.27, .56
def panel(u0, u1, v0, v1, d, t, m, bev): return pbox(u0, u1, v0, v1, d, t, m, bev)
for u0, u1 in ((382, 397), (703, 718)): panel(u0, u1, 711, 971, FD + .012, .56, WALNUT_V, .006)
panel(397, 703, 957, 971, FD + .012, .56, WALNUT, .005)
panel(397, 703, 711, 715, FD + .014, .55, WALNUT_D, .001)
box(Matrix(), ((xx(397, FD) + xx(703, FD)) / 2, FD + .34, (zz(712, FD) + zz(958, FD)) / 2), (xx(703, FD) - xx(397, FD), .44, zz(712, FD) - zz(958, FD)), M("inside", "#0a0503", .9), 0)
for k, (v0, v1) in enumerate(((716.5, 796.5), (799.5, 869), (872, 955.5))):
    panel(398.2, 701.8, v0, v1, FD + .02 + k * .0004, .02, WALNUT, .0022)
PULL = timber("pull", "#6a3416", .2, "x", 2.2, coat=.55)
def pull(u0, u1, vm, d):
    """a long leaf-shaped pull carved from one stick: thick in the middle, a finger hollow under it"""
    rings = []
    n = 26
    for i in range(n + 1):
        s = i / n; e = max(.02, math.sin(math.pi * s)) ** .75
        c = at(u0 + (u1 - u0) * s, vm - 1.5 + 3.0 * (1 - math.sin(math.pi * s)) * -.4, d)
        h, p = px(7.0, d) * e, .028 * e
        rings.append([c + V((0, dy, dz)) for dy, dz in ((.002, h * .9), (-p * .7, h * .75), (-p, h * .15), (-p * .85, -h * .3), (-p * .35, -h * .42), (.002, -h * .55))])
    loft(rings, PULL, smooth=50)
for vm in (737.5, 809.5, 882.5): pull(497, 606, vm, FD + .019)
# the apron rail across the knee hole and down the right end
pbox(718, 1545, 712, 738, FD + .2, .02, WALNUT_D, .004)
box(Matrix(), ((xx(718, FD) + x1) / 2 - .03, 4.51, TOP - .08), (x1 - xx(718, FD) - .08, .022, .088), WALNUT_D, .004)
box(Matrix(), (x1 - .07, 4.25, TOP - .08), (.022, .52, .088), WALNUT_Y, .004)

def leg(top_uv, foot_uv, d_top, d_foot, z_top, r0=.031, r1=.0145):
    p0 = V((xx(top_uv, d_top), d_top, z_top)); p1 = V((xx(foot_uv, d_foot), d_foot, .014))
    ax = p0 - p1
    T = Matrix.Translation(p1) @ ax.to_track_quat("Z", "Y").to_matrix().to_4x4()
    ln = ax.length
    lathe(T, [(r1 * .8, 0), (r1, .004), (r1 * 1.08, ln * .12), (r0 * .82, ln * .6), (r0, ln * .93), (r0 * .93, ln)], WALNUT_V, 32)
    cyl(Matrix(), p1 + V((0, 0, -.006)), r1 * .75, .012, BRASS, 24)
zc = zz(968, FD)
leg(450, 437, FD + .07, FD + .03, zc)
leg(478, 481, 4.48, 4.52, zc)
leg(528, 530, 4.36, 4.40, zc, .028, .013)
leg(1480, 1488, FD + .09, FD + .05, TOP - .04)
leg(1340, 1342, 4.48, 4.52, TOP - .04, .026, .013)
