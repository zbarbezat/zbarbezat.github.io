BS = "/Users/zak/src/site-redesign/"
t = open(BS + "concepts/d23.html").read()


def cut(a, b, new):
    global t
    i = t.index(a)
    j = t.index(b, i)
    t = t[:i] + new + t[j:]


def rep(a, b, n=1):
    global t
    assert t.count(a) == n, (t.count(a), a[:60])
    t = t.replace(a, b)


cut(".zoom{transition:", ".spot{position:absolute", "#street{transform-origin:0 0}\n.close{position:absolute;pointer-events:none}\n")
cut(".room{opacity:0;visibility:hidden", ".panel{position:absolute", """.room{visibility:hidden;z-index:2;background:#07090e}
.room .stage{will-change:transform}
#frame{position:fixed;inset:0;width:100%;height:100%;z-index:3;pointer-events:none;overflow:visible}
""")
rep(".room.show .panel{opacity:1;transform:none;transition-delay:.7s}", ".room .panel{pointer-events:none}.room.show .panel{opacity:1;transform:none;pointer-events:auto}")
rep("@media(prefers-reduced-motion:reduce){.zoom,.room .stage{transition:none!important}.room .stage{transform:none}}", "@media(prefers-reduced-motion:reduce){.panel{transition:none}}")
rep('<div class="stage zoom" id="street">', '<div class="stage" id="street">')
rep("<header>", '<svg id="frame" aria-hidden="true"></svg>\n\n<header>')
for n in ['dawn', 'day', 'dusk', 'night', 'office', 'basement', 'bedroom', 'mail']:
    rep(f'src="img/v/{n}.jpg"', f'data-src="{n}.jpg"')
rep("const T = ", "const QUADS = " + open(BS + "blender/hq/quads.json").read() + ";\nconst T = ")
cut("/* camera: push into the window", "const read=()=>", open(BS + "concepts/engine.js").read())
rep("addEventListener('resize',fit);", "addEventListener('resize',()=>{fit(); if(at) frame(at,prog)});")
rep("fit(); paint(); setInterval(paint,60000); read();", """fit(); paint(); setInterval(paint,60000);
const q0=new URLSearchParams(location.search);
if(q0.has('p')){ const k=location.hash.slice(1); at=want=k; prog=+q0.get('p'); frame(k,prog); chrome(); }  /* hold a frame for checking */
else { const k=location.hash.slice(1); if(ORDER.includes(k)){ at=want=k; prog=1; frame(k,1); chrome(); } }""")
rep("const layers=$$('.tod img')", "const layers=$$('.tod img:not([data-close])')")
rep("    x.style.opacity=o;\n  });", "    x.style.opacity=o; $$(`.tod img[data-close][data-t=${x.dataset.t}]`).forEach(c=>c.style.opacity=o);\n  });")
open(BS + "concepts/d24.html", "w").write(t)
print("built")
