"""blend the edited patches (doors, second upper window) into the original plate, with ffmpeg"""
import subprocess
# patch file, its origin and size on the 2560x1440 plate, and the boxes (x0,y0,x1,y1) to keep from it
PATCHES = [("door3_out.png", (313, 400, 640, 960), [(322, 535, 692, 1218)]),
           ("door2_out.png", (1640, 660, 840, 560), [(1758, 700, 1998, 1150), (2322, 785, 2402, 1112)]),
           # trash cans: one edited image holding two crops stacked (top, then bottom)
           ("bins_clean.png",  (610, 940, 360, 540), [(695, 1025, 895, 1200)]),
           ("bins_clean.png",  (1850, 630, 360, 540), [(1872, 1000, 2155, 1125)]),
           # Tofani-style doors, each with its own stoop railing
           ("lamp_clean.png", (2050, 90, 450, 300),  [(2168, 128, 2446, 352)]),
           ("tof1_out.png",  (40, 540, 480, 720),   [(118, 575, 408, 1236)]),
           ("tof2_out.png",  (320, 540, 480, 720),  [(406, 575, 690, 1232)]),
           ("tof4_out.png",  (1340, 560, 440, 660), [(1428, 722, 1644, 1152)]),
           ("tree_out.png",  (1560, 300, 600, 900),  [(1600, 330, 2140, 1182)]),
           ("study_out.png", (1095, 190, 240, 360),  [(1146, 258, 1288, 478)]),
           ("cdoor_out.png", (780, 520, 400, 720),   [(885, 595, 1175, 1190)])]
inputs, chain, last, n, F = ["-i", "plate_v1.jpg"], [], "0", 0, 12
for name, (cx, cy, cw, ch), boxes in PATCHES:
    for x0, y0, x1, y1 in boxes:
        inputs += ["-i", name]; n += 1; w, h = x1 - x0, y1 - y0
        alpha = f"255*clip(min(min(X,{w-1}-X),min(Y,{h-1}-Y))/{F},0,1)"      # soft edge
        chain.append(f"[{n}]scale={cw}:{ch}:flags=lanczos,crop={w}:{h}:{x0-cx}:{y0-cy},format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='{alpha}'[p{n}]")
        chain.append(f"[{last}][p{n}]overlay={x0}:{y0}:format=rgb[o{n}]"); last = f"o{n}"
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(chain), "-map", f"[{last}]", "-frames:v", "1", "plate_base.png"], check=True)
exec(open("windows.py").read())
exec(open("fix_extras.py").read())
