"""re-hang upper windows: clear three upper walls, then place window units by measurement.  plate_base.png -> plate_win.png"""
import subprocess
W, H = 2560, 1440
exec(open("fix_extras_v1.py").read().split("# window corners")[0])            # mask() and solve()

BLANK = [("blank1_out.png", (0, 40, 360, 480), (0, 55, 328, 492)),            # file, (x, y, w, h) on plate, box to keep
         ("blank3_out.png", (870, 140, 480, 400), (938, 172, 1322, 522)),
         ("blank4_out.png", (1420, 260, 384, 384), (1446, 292, 1724, 614)),
         ("center_out.png", (850, 540, 540, 680), (880, 545, 1362, 1205)),   # door and stoop centred
         ("fdoor_out.png", (2160, 700, 280, 440), (2286, 775, 2384, 1105))]   # the two far doors

def unit(lt, rt, lb_y, fl, fr, f_top, f_bot, sl, sr):
    """outline of lintel + frame + sill from corner points"""
    return [lt, rt, lb_y[1], (fr, f_top[1]), (fr, f_bot[1]), sr[0], sr[1], sl[1], sl[0], (fl, f_bot[0]), (fl, f_top[0]), lb_y[0]]

H1 = unit((101, 69), (263, 100), [(101, 103), (263, 132)], 110, 244, (114, 137), (420, 433), [(96, 417), (96, 441)], [(253, 434), (253, 459)])
H4L = unit((1460, 302), (1558, 323), [(1460, 326), (1558, 346)], 1469, 1549, (329, 344), (545, 558), [(1468, 544), (1469, 565)], [(1561, 558), (1561, 576)])
H4R = unit((1625, 337), (1709, 357), [(1625, 360), (1709, 379)], 1630, 1701, (362, 376), (573, 586), [(1630, 573), (1631, 591)], [(1712, 587), (1712, 604)])
H3R = [(1135.5,216.5),(1300.5,247),(1300.5,274),(1286,272),(1286,484),(1302,485),(1302,505.5),(1139.5,484.5),(1140,465),(1149,467),(1149,247),(1135.5,245)]
H3L = [(963,207.5),(1113,230.5),(1113,256),(1099,254),(1099,458),(1116,470),(1115.5,490.5),(964.5,480),(966,459),(976,457),(976,237),(963,234)]

def move(dx, dy): return lambda x, y: (x + dx, y + dy)
def homography(src, dst):
    A, b = [], []
    for (x, y), (u, v) in zip(src, dst):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; b += [u, v]
    h = solve(A, b)
    def f(x, y):
        d = h[6] * x + h[7] * y + 1
        return (h[0] * x + h[1] * y + h[2]) / d, (h[3] * x + h[4] * y + h[5]) / d
    return f

# (source image, outline on it, where it goes)
PLACE = [
    ("base", H1, move(43, 8)),                                                               # house 1, over the door
    ("base", H4L, homography([(1461,303),(1557,323),(1470,563),(1559,575)], [(-55,41),(105,72),(-58,412),(97,430)])),   # house 1, over the lower window
    ("base", H4L, move(-25, -5)),
    ("base", H4R, move(-25, -5)),
    ("dark", H3L, homography([(964,208.75),(1112,231.25),(965.75,479.25),(1114.5,489.5)], [(947,182),(1097,210),(947,461.6),(1097,481)])),   # over your door
    ("base", H3R, homography([(1136.5,217.5),(1299.5,248),(1140.75,483.75),(1300.75,504.5)], [(1153,220.6),(1303,248.6),(1153,485.3),(1303,504.8)])),  # study, over the lower window
]

inputs, chain = ["-i", "plate_base.png", "-i", "win_out.png"], []
n = 2
chain.append(f"[0]split={1 + sum(s == 'base' for s, _, _ in PLACE)}[bg]" + "".join(f"[b{i}]" for i, (s, _, _) in enumerate(PLACE) if s == "base"))
chain.append("[0]null[unused]") if False else None
last = "bg"
for k, (name, (cx, cy, cw, ch), (x0, y0, x1, y1)) in enumerate(BLANK):
    inputs += ["-i", name]; mask(f"m_blank{k}.pgm", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]); inputs += ["-i", f"m_blank{k}.pgm"]
    chain += [f"color=c=black:s={W}x{H},format=rgb24[kb{k}]", f"[{n}]scale={cw}:{ch}:flags=lanczos[pb{k}]", f"[kb{k}][pb{k}]overlay={cx}:{cy}:format=rgb,format=rgb24[cb{k}]",
              f"[{n+1}]gblur=sigma=5,format=gray[mb{k}]", f"[cb{k}][mb{k}]alphamerge[lb{k}]", f"[{last}][lb{k}]overlay=0:0:format=rgb[bl{k}]"]
    last = f"bl{k}"; n += 2
chain.append(f"[1]scale=600:400:flags=lanczos[ds];color=c=black:s={W}x{H},format=rgb24[dk];[dk][ds]overlay=860:180:format=rgb,format=rgb24[dark]")
for i, (src, outline, f) in enumerate(PLACE):
    corners = [f(*p) for p in ((0, 0), (W, 0), (0, H), (W, H))]
    persp = ":".join(f"{k}{j}={c[a]:.2f}" for j, c in enumerate(corners) for a, k in enumerate("xy"))
    mask(f"m_u{i}.pgm", [f(*p) for p in outline]); inputs += ["-i", f"m_u{i}.pgm"]
    s = f"b{i}" if src == "base" else "dark"
    chain += [f"[{s}]format=rgb24,perspective={persp}:sense=destination:interpolation=cubic,format=rgb24[w{i}]", f"[{n}]gblur=sigma=0.9,format=gray[mu{i}]",
              f"[w{i}][mu{i}]alphamerge[u{i}]", f"[{last}][u{i}]overlay=0:0:format=rgb[pl{i}]"]
    last = f"pl{i}"; n += 1
chain = [c for c in chain if c]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex", ";".join(chain), "-map", f"[{last}]", "-frames:v", "1", "plate_win.png"], check=True)
q = PLACE[-1][2]
print("WORK", [tuple(round(v) for v in q(*p)) for p in ((1151, 268), (1283, 283), (1282, 468), (1153, 463))])
