# mean colour of matching patches: photo (left half of cmp.png) vs model (right half)
import subprocess
P = {"brick_hi": (400, 160, 60, 40), "brick_mid": (380, 550, 120, 40), "brick_low": (500, 940, 30, 40), "lintel": (150, 205, 80, 18),
     "cornice": (240, 140, 40, 20), "marble": (260, 1155, 60, 20), "base": (390, 1135, 80, 20), "frame": (341, 690, 4, 60)}
for name, (x, y, w, h) in P.items():
    out = []
    for dx in (0, 660):
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", "/Users/zak/src/site-redesign/shots/cmp.png", "-vf",
                              f"crop={w}:{h}:{x+dx}:{y},format=rgb24", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
        out.append(tuple(sum(raw[i::3]) // (len(raw) // 3) for i in range(3)))
    print(f"{name:10s} photo {out[0]}  model {out[1]}")
