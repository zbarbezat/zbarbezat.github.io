"""The lamp is the key (lamp.py). Here: a little warm bounce from the room behind us, the street through the glass."""
area((-.3, 1.2, 2.2), (0, 4.5, .6), 16, (1.0, .72, .48), 1.6)
area((2.4, 3.0, 2.2), (1.2, 4.8, .9), 7, (1.0, .70, .44), .9)
area(at(1150, 150, D - .2), at(1000, 800, 3.0), 3.0, (1.0, .58, .26), .6)      # sodium light in through the window
gl = point(at(1740, 560, 4.88), 1.1, (1.0, .66, .34), .08)                     # the glow behind the turntable lid
gl.visible_camera = gl.visible_transmission = gl.visible_glossy = False
for o_ in sc.collection.objects:
    if o_.type == "LIGHT" and o_.data.type == "AREA": o_.visible_transmission = o_.visible_glossy = False
