import json, os, subprocess, time
B = "/Users/zak/src/site-redesign/"
d = json.load(open(B + "blender/jm_outline.json"))
svg = '<svg xmlns="http://www.w3.org/2000/svg" width="1118" height="2576" style="background:#222">'
for k, c in [("body", "#d9b477"), ("guard", "#6b2d14"), ("head", "#d9b477")]:
    svg += '<polygon fill="%s" points="%s"/>' % (c, " ".join("%s,%s" % tuple(p) for p in d[k]))
open(B + "blender/jm_outline.svg", "w").write(svg + "</svg>")
out = B + "blender/jm_outline.png"
before = os.path.getmtime(out) if os.path.exists(out) else 0
p = subprocess.Popen(["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome", "--headless=new", "--disable-gpu",
                      "--hide-scrollbars", "--user-data-dir=" + B + "shots/prof3", "--window-size=1118,2576",
                      "--screenshot=" + out, "file://" + B + "blender/jm_outline.svg"],
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for _ in range(40):
    if os.path.exists(out) and os.path.getmtime(out) > before:
        break
    time.sleep(1)
time.sleep(1)
p.kill()
print({k: len(v) for k, v in d.items()})
