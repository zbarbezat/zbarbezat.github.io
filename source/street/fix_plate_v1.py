"""blend the edited patches (doors, second upper window) into the original plate, with ffmpeg"""
import subprocess
# patch file, its origin and size on the 2560x1440 plate, and the boxes (x0,y0,x1,y1) to keep from it
PATCHES = [("door3_out.png", (313, 400, 640, 960), [(322, 535, 692, 1218)]),
           ("win_out.png",   (860, 180, 600, 400), [(948, 198, 1132, 508)]),
           ("door2_out.png", (1640, 660, 840, 560), [(1758, 700, 1998, 1150), (2322, 785, 2402, 1112)]),
           # trash cans: one edited image holding two crops stacked (top, then bottom)
           ("bins_out.png",  (610, 940, 360, 540), [(695, 1025, 895, 1200)]),
           ("bins_out.png",  (1850, 630, 360, 540), [(1872, 1000, 2155, 1125)])]
inputs, chain, last, n, F = ["-i", "plate_v1.jpg"], [], "0", 0, 12
for name, (cx, cy, cw, ch), boxes in PATCHES:
    for x0, y0, x1, y1 in boxes:
        inputs += ["-i", name]; n += 1; w, h = x1 - x0, y1 - y0
        alpha = f"255*clip(min(min(X,{w-1}-X),min(Y,{h-1}-Y))/{F},0,1)"      # soft edge
        chain.append(f"[{n}]scale={cw}:{ch}:flags=lanczos,crop={w}:{h}:{x0-cx}:{y0-cy},format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='{alpha}'[p{n}]")
        chain.append(f"[{last}][p{n}]overlay={x0}:{y0}:format=rgb[o{n}]"); last = f"o{n}"
for out, q in (("plate.jpg", "1"), ("plate_web.jpg", "3")):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(chain), "-map", f"[{last}]", "-frames:v", "1", "-q:v", q, out], check=True)
