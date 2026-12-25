"""Where a tall screen should look during each move: python3 flight/pan.py POSEDIR -> the PAN table in concepts/flight.js"""
import json, math, re, sys
ROOT = "/Users/zak/src/site-redesign/"
END = {"about": .312, "work": .37, "music": .52, "contact": .524}           # the page's framing of each room; the street is .44
ease = lambda a, b, t: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, (t - a) / (b - a))))
table, full = {}, {}
for k, end in END.items():
    D = json.load(open(f"{sys.argv[1]}/poses_{k}.json")); T, out = D["target"], D["out"]; N = len(D["frames"])
    raw = []
    for n, (p, yaw, sh) in enumerate(D["frames"]):
        t = n / (N - 1)
        fwd, right = (-math.sin(yaw), math.cos(yaw)), (math.cos(yaw), math.sin(yaw))
        r = (T[0] - p[0], T[1] - p[1]); depth = r[0] * fwd[0] + r[1] * fwd[1]
        ahead = sum((p[i] - T[i]) * out[i] for i in range(3))             # how far still to go to the wall
        u = .5 + r[0] * right[0] / max(depth, .3) * 40 / 36 + r[1] * right[1] / max(depth, .3) * 40 / 36
        u = max(.16, min(.84, u))
        near = ease(.2, 2.5, ahead)                                       # through the opening: look down the middle
        u = .5 + (u - .5) * near
        u = .44 + (u - .44) * ease(0, .2, t)
        u = u + (end - u) * ease(.7, 1, t)
        raw.append(u)
    w = [math.exp(-.5 * (i / 6) ** 2) for i in range(-15, 16)]
    soft = [sum(wi * raw[max(0, min(N - 1, n + i))] for wi, i in zip(w, range(-15, 16))) / sum(w) for n in range(N)]
    soft[0], soft[-1] = .44, end
    full[k] = [round(x, 5) for x in soft]
    table[k] = [round(soft[round(i * (N - 1) / 24)], 3) for i in range(25)]
json.dump(full, open(ROOT + "flight/pan.json", "w"))
js = ROOT + "concepts/flight.js"; s = open(js).read()
line = "const PAN=" + json.dumps(table, separators=(",", ":")) + ";"
if "const PAN=" in s: s = re.sub(r"const PAN=.*;", line, s)
else: s = s.replace("const css=", line + "   /* flight/pan.py */\nconst css=", 1)
open(js, "w").write(s); print(line)
