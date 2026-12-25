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

# window corners (lintel top, sill bottom): as generated, and where the lit window's lines put them
src = [(964, 208.75), (1112, 231.25), (965.75, 479.25), (1114.5, 489.5)]          # TL TR BL BR
dst = [(964, 185.25), (1112.5, 213), (965, 461.5), (1114.5, 481)]
A, b = [], []
for (x, y), (u, v) in zip(src, dst):
    A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
h = solve(A, b)
def warp(x, y):
    d = h[6] * x + h[7] * y + 1
    return (h[0] * x + h[1] * y + h[2]) / d, (h[3] * x + h[4] * y + h[5]) / d
corners = [warp(*p) for p in ((0, 0), (W, 0), (0, H), (W, H))]
persp = ":".join(f"{k}{i}={c[j]:.2f}" for i, c in enumerate(corners) for j, k in enumerate("xy"))
g = 4
mask("m_win.pgm", [(dst[0][0] - g, dst[0][1] - g), (dst[1][0] + g, dst[1][1] - g), (dst[3][0] + g + 2, dst[3][1] + g), (dst[2][0] - g, dst[2][1] + g)])

# cans: outline in bins_out.png pixels, base centre there, base centre wanted on the plate
S = 1.36 / 2.844
CANS = []        # the cans are now rendered in Blender (statics.py)
inputs = ["-i", "plate_base.png", "-i", "win_out.png", "-i", "m_win.pgm"]
chain = ["[0]split=2[bg][cv]", "[1]scale=600:400:flags=lanczos[ws]",
         f"[cv][ws]overlay=860:180:format=rgb,perspective={persp}:sense=destination:interpolation=cubic,format=rgb24[ww]",
         "[2]gblur=sigma=1.6,format=gray[wm]", "[ww][wm]alphamerge[win]", "[bg][win]overlay=0:0:format=rgb[o0]"]
n = 3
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
