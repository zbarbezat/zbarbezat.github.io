"""A worn Persian-style rug: borders, a medallion, little repeated motifs, thread showing through."""
def rug_tex():
    h, w = 900, 1500
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    RED, BLUE, TAN, DARK = rgbf("#6e2a20"), rgbf("#2a3040"), rgbf("#a08862"), rgbf("#3a1c18")
    img = np.zeros((h, w, 3), np.float32) + RED
    edge = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y))
    def diamond(px_, py_, sx, sy): return np.abs(x % px_ - px_ / 2) / sx + np.abs(y % py_ - py_ / 2) / sy
    for k, (cell, c1, c2) in enumerate(((60, TAN, BLUE), (44, DARK, TAN))):
        dm = diamond(cell, cell, cell * .36, cell * .36)
        img = mixc(img, c1, (dm < 1.0) * (.55 - k * .1)); img = mixc(img, c2, (dm < .45) * .6)
    for a, b, c in ((0, 26, TAN), (26, 40, DARK), (40, 128, BLUE), (128, 142, TAN), (142, 156, DARK)):
        img = np.where(((edge >= a) & (edge < b))[..., None], c, img)
    band = (edge > 44) & (edge < 124)
    dm = diamond(84, 84, 30, 30)
    img = mixc(img, TAN, (band & (dm < 1.1)) * .8); img = mixc(img, RED, (band & (dm < .7)) * .9); img = mixc(img, DARK, (band & (dm < .3)) * 1.0)
    for r, c in ((330, BLUE), (300, TAN), (282, DARK), (200, RED), (150, TAN), (120, BLUE), (60, RED), (30, TAN)):
        star = np.abs(x - w / 2) / 1.6 + np.abs(y - h / 2) + 24 * np.abs(np.sin(np.arctan2(y - h / 2, x - w / 2) * 8))
        img = np.where((star < r)[..., None], c, img)
    grey = img @ np.array((.3, .55, .15), np.float32)
    img = img * .68 + grey[..., None] * np.array((.36, .30, .26), np.float32)
    for _ in range(2): img = (img + np.roll(img, 3, 0) + np.roll(img, -3, 0) + np.roll(img, 3, 1) + np.roll(img, -3, 1)) / 5
    wear = np.clip((vnoise(h, w, 130, 1) * .5 + vnoise(h, w, 34, 2) * .3 + vnoise(h, w, 8, 6) * .2 - .42) * 3.6, 0, .82)
    img = mixc(img, rgbf("#6e5440"), wear)
    img *= (1 + (vnoise(h, w, (2, 5), 3) - .5) * .34 + (vnoise(h, w, (5, 2), 4) - .5) * .26 + (vnoise(h, w, 2.4, 5) - .5) * .25)[..., None]
    return np.clip(img * .72, 0, 1)
x0, x1 = xx(388, 4.55), xx(1935, 4.55)
m = sheet("rug", [V((x0, 4.55, .011)), V((x1, 4.57, .011)), V((x1 + .1, 2.6, .011)), V((x0 - .1, 2.58, .011)),
                  lambda s, t: V((.004 * mnoise.noise(Vector((t * 30, s, 0))) * (s < .01 or s > .99), 0, .0016 * mnoise.noise(Vector((s * 9, t * 6, 2)))))], rug_tex(), .98, 60, 50)
bs = m.data.materials[0].node_tree.nodes["Principled BSDF"]; bs.inputs["Specular IOR Level"].default_value = .05
FR = M("rug_fringe", "#a08c68", .95, grain=.3, gscale=200)
x = x0
while x < x1:
    tube([V((x, 4.555, .008)), V((x + rnd(-.006, .006), 4.58 + rnd(0, .012), .004))], .0018, FR, 0, 1)
    x += .011
