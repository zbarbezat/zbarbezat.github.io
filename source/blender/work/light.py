"""Room light: the lamp is the key (see lamp.py); this is what's behind us, the blue at the window, and the screens."""
area((-.7, 1.2, 2.35), (.0, 4.3, .8), 40, (1.0, .82, .66), 1.4)              # soft warm light from the room behind
area((1.9, 2.7, 2.4), (.9, 4.6, .9), 17, (1.0, .80, .62), .9)
area(at(860, 100, D - .16), at(860, 700, 3.0), 2.6, (.36, .52, 1.0), .7)     # blue hour through the window
point(at(1220, 540, 4.12), .7, (.55, .70, 1.0), .2)                           # screen glow on the desk
area((0, 2.2, 1.2), (0, 3.6, 0), 7, (1.0, .78, .56), .9)                      # lift off the floor and rug
for o_ in sc.collection.objects:                                              # no lamp should show up in the window glass
    if o_.type == "LIGHT" and o_.data.type == "AREA": o_.visible_transmission = o_.visible_glossy = False
