"""Copy the finished page into a checkout of the website repo, with only the files it loads.   python3 publish.py REPO
Run concepts/build_d26.py first. This never deletes, commits or pushes anything."""
import os, re, shutil, subprocess, sys
S = os.path.dirname(os.path.abspath(__file__)) + "/"
D = (sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(S.rstrip("/"))).rstrip("/") + "/"
INSIDE = os.path.realpath(S) == os.path.realpath(D + "source")      # run from the website repo's own source/: the pictures and code are already here, so only the page and scripts are written
assert os.path.exists(D + "CNAME"), "not the website repo: " + D
JS = ["read.js", "flight.js", "music_model.js", "look.js", "room_model.js", "street_look.js"]
ROOMS = [f"{r}_{w}{n}{t}.mp4" for r in ("about", "work", "music", "contact") for w in ("in", "out", *(o for o in ("about", "work", "music", "contact") if o != r)) for n in ("", "_night") for t in ("", "_tall")] \
      + [f"{r}_model{x}" for r in ("about", "work", "contact", "basement") for x in (".jpg", "_depth.png")] + ["basement_model_glow.png", "contact_letter.jpg"]
for d in ("js", "rooms", "street"): os.makedirs(D + "assets/" + d, exist_ok=True)

def fix(t):
    t = re.sub(r"(?<=[\"'`])img/", "/assets/rooms/", t)
    return re.sub(r"(?<=[\"'`])\.\./street/", "/assets/street/", t)

t = open(S + "concepts/d26.html").read()
def one(a, b):
    global t
    assert t.count(a) == 1, (a, t.count(a)); t = t.replace(a, b)
t = "\n".join(l for l in t.split("\n") if not l.startswith(("const BASE = ", "$$('img[data-src]')")))
for j in JS:
    t, n = re.subn(r'src="' + re.escape(j), 'src="/assets/js/' + j, t); assert n == 1, j
    open(D + "assets/js/" + j, "w").write(fix(open(S + "concepts/" + j).read()))
one("</html>", ""); t = t.rstrip() + "\n</html>\n"
one("<title>Zak Barbezat</title>", """<title>Zak Barbezat</title>
<meta name="description" content="Zak Barbezat: programmer and musician in Philadelphia.">
<meta name="theme-color" content="#07090e">
<meta property="og:title" content="Zak Barbezat"><meta property="og:description" content="Programmer and musician in Philadelphia.">
<meta property="og:url" content="https://zbarbezat.com/"><meta property="og:image" content="https://zbarbezat.com/assets/street/card.jpg"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">""")
open(D + "index.html", "w").write(fix(t))
if INSIDE: print("page and scripts written to", os.path.realpath(D)); sys.exit()
for f in ROOMS: shutil.copyfile(S + "concepts/img/" + f, D + "assets/rooms/" + f)
for f in ("depth.png", "plate3d_film_web.jpg", "plate3d_night_web.jpg", "card.jpg"): shutil.copyfile(S + "street/" + f, D + "assets/street/" + f)
for d in ("tree2w", "tree2nw", "drive5w", "drive5nw"):
    os.makedirs(D + "assets/street/" + d, exist_ok=True)
    for f in os.listdir(S + "street/" + d):
        if f.endswith((".webp", ".json")): shutil.copyfile(f"{S}street/{d}/{f}", f"{D}assets/street/{d}/{f}")
# the code behind the page, for source/: the website repo is public, so only text files of these kinds, never pictures (photos, ai/) or old copies
listed = subprocess.check_output(["git", "-C", S, "ls-files", "-co", "--exclude-standard"], text=True).splitlines()
source = [f for f in listed if os.path.exists(S + f) and (f in ("README.md", "publish.py") or f.split("/")[0] in ("concepts", "blender", "street", "flight")
          and f.endswith((".py", ".js", ".css", ".sh", ".json", ".html")) and "/img/" not in f and "/backup/" not in f and f != "street/gen.py")]
for f in source:
    assert not re.search(r"sk-[A-Za-z0-9_-]{16,}|AIza[\w-]{30}|gh[pousr]_\w{20}", open(S + f, errors="ignore").read()), "looks like a key in " + f
    os.makedirs(os.path.dirname(D + "source/" + f), exist_ok=True); shutil.copyfile(S + f, D + "source/" + f)
print(len(source), "source files")
print("copied to", os.path.realpath(D))
