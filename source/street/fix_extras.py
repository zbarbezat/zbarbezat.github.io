"""on top of plate_base.png: second upper window (warped to share the lit window's perspective) and larger trash cans"""
W, H = 2560, 1440

def mask(path, pts):                                  # filled polygon as a PGM
    buf = bytearray(W * H)
    for y in range(max(0, int(min(p[1] for p in pts))), min(H, int(max(p[1] for p in pts)) + 1)):
        xs = sorted(x0 + (y + .5 - y0) * (x1 - x0) / (y1 - y0)
                    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]) if (y0 <= y + .5) != (y1 <= y + .5))
        for a, b in zip(xs[::2], xs[1::2]):
            a, b = max(0, round(a)), min(W, round(b)); buf[y * W + a:y * W + b] = b"\xff" * max(0, b - a)
    open(path, "wb").write(b"P5 %d %d 255\n" % (W, H) + buf)

def solve(A, b):
    n = len(b); M = [r + [v] for r, v in zip(A, b)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(M[r][c])); M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                f = M[r][c] / M[c][c]; M[r] = [u - f * v for u, v in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]

CANS = []        # the cans are now rendered in Blender (statics.py)
subprocess.run(["/opt/homebrew/bin/blender", "-b", "--disable-autoexec", "-P", "grid.py"], check=True, stdout=subprocess.DEVNULL)
inputs = ["-i", "plate_grid.png"]
chain = ["[0]null[o0]"]
n = 1
for k, (poly, (bx, by), (tx, ty)) in enumerate(CANS):
    at = lambda p: (tx + (p[0] - bx) * S, ty + (p[1] - by) * S)
    mask(f"m_can{k}.pgm", [at(p) for p in poly])
    mask(f"m_sh{k}.pgm", [(tx + 50 * c, ty - 1 + 7 * s) for c, s in ((-1,0),(-.7,-.7),(0,-1),(.7,-.7),(1,0),(.7,.8),(0,1),(-.7,.8))])
    inputs += ["-i", "bins_out.png", "-i", f"m_can{k}.pgm", "-i", f"m_sh{k}.pgm"]
    chain += [f"[{n+2}]gblur=sigma=6,format=gray,lut=y=val*0.6[sa{k}]", f"color=c=black:s={W}x{H},format=rgb24[k{k}]", f"[k{k}][sa{k}]alphamerge[sh{k}]",
              f"[{n}]scale={round(1024*S)}:{round(1536*S)}:flags=lanczos[b{k}]", f"color=c=black:s={W}x{H},format=rgb24[c{k}]",
              f"[c{k}][b{k}]overlay={round(tx-bx*S)}:{round(ty-by*S)}:format=rgb,format=rgb24[f{k}]",
              f"[{n+1}]gblur=sigma=0.8,format=gray[cm{k}]", f"[f{k}][cm{k}]alphamerge[can{k}]",
              f"[o{3*k}][sh{k}]overlay=0:0:format=rgb[o{3*k+1}]", f"[o{3*k+1}][can{k}]overlay=0:0:format=rgb[o{3*k+3}]"]
    n += 3
G = 420                                            # soft bloom around the lamp lens
inputs += ["-i", "statics.png", "-f", "lavfi", "-i", f"color=c=0xffb45a:s={G}x{G},format=rgba,geq=r='255':g='178+68*exp(-pow(hypot(X-{G/2},(Y-{G/2})*2)/20,2))':b='88+132*exp(-pow(hypot(X-{G/2},(Y-{G/2})*2)/20,2))':a='min(255,230*exp(-pow(hypot(X-{G/2},(Y-{G/2})*2.2)/22,2))+75*exp(-pow(hypot(X-{G/2},Y-{G/2})/85,2)))',trim=end_frame=1"]
chain += [f"[o{3*len(CANS)}][{n}]overlay=0:0:format=rgb[s0]", f"[s0][{n+1}]overlay={2356-G//2}:{226-G//2}:format=rgb,split[p1][p2]"]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(chain),
                "-map", "[p1]", "-frames:v", "1", "-q:v", "1", "plate.jpg", "-map", "[p2]", "-frames:v", "1", "-q:v", "3", "plate_web.jpg"], check=True)
