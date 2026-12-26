"""d26 = d25 with the live dusk street from ../street (serve the site-redesign folder, not concepts/)"""
import re, json
t = open("d25.html").read()
W, H = 2560, 1440
Q = {"work":    [(1166,270),(1288,283),(1286,468),(1165,464)],     # upper lit window: the study
     "about":   [(1159,610),(1295,617),(1294,877),(1159,873)],     # lower lit window
     "music":   [(1199,1023),(1343,1023),(1343,1116),(1199,1117)], # basement window
     "contact": [(962,687),(1080,689),(1080,999),(962,999)]}       # front door
G = json.load(open("../street/open3d.json"))                     # openings from the facade grid (run from concepts/)
def inset(q, n=5, top=0):
    d = [(n, n + top), (-n, n + top), (-n, -n), (n, -n)]
    return [(x + dx, y + dy) for (x, y), (dx, dy) in zip(q, d)]
Q.update(work=inset(G["C1"]), about=inset(G["gC"]), contact=inset(G["dC"], 4, 72))      # contact starts under the transom
Q["music"] = [(1221,1024),(1339,1024),(1339,1108),(1221,1108)]     # the cellar window, clear of the stoop rail
quads = {k: [[round(x / W, 4), round(y / H, 4)] for x, y in q] for k, q in Q.items()}
cent = {k: [round(sum(p[0] for p in q) / 4, 4), round(sum(p[1] for p in q) / 4, 4)] for k, q in quads.items()}
def sub(pat, rep, flags=0, count=1):
    global t
    t, n = re.subn(pat, lambda m: rep, t, count=count, flags=flags); assert n == count, pat
sub(r"const QUADS = .*?;\n", "const QUADS = " + json.dumps(quads) + ";\n")
sub(r"const T = .*?;\n", "const T = " + json.dumps(cent) + ";\n")
sub(r"const ASPECT=\{[^}]*\};", "const ASPECT={work:.66,about:.52,contact:.34,music:2.1};")
sub(r": \.77;", ": .44;")                                            # keep the centre house in frame on phones
sub(r"ORDER\.forEach\(k=>\['dawn'.*?\n\}\)\);\n", "", re.S)         # old close-up patches
sub(r"function paint\(\)\{.*?\n\}\n", "function paint(){}\n", re.S)
i = t.index('class="tod'); start = t.index('>', i) + 1; end = t.index('</div>', start)
t = t[:start] + '<canvas id="sc" width="3840" height="2160" style="position:absolute;inset:0;width:100%;height:100%"></canvas>' + t[end:]
sub(r"</style>", ".times{display:none}\n.credit{position:fixed;right:12px;bottom:8px;font-size:10px;opacity:.45;z-index:4}\n</style>")

s = open("../street/street.html").read(); js = s[s.index("<script>") + 8:s.index("</script>")]
a = js.index("/* every lamp"); b = js.index("    const dpr=Math.min"); c = js.index("    g.drawImage(bg,0,0,W,H);")
js = js[a:b] + js[c:]
js = js.replace("load('plate3d_film_web.jpg')", "load('../street/plate3d_film_web.jpg')").replace("'drive5f/meta.json'", "'../street/drive5f/meta.json'") \
       .replace("`drive5f/f", "`../street/drive5f/f").replace("'tree2f/meta.json'", "'../street/tree2f/meta.json'").replace("`tree2f/f", "`../street/tree2f/f")
assert js.count("../street/") == 5, js.count("../street/")
live = '''<script>
(()=>{const W=2560,H=1440,cv=document.getElementById('sc'),g=cv.getContext('2d');
g.scale(1.5,1.5);                /* coordinates stay 2560x1440; the pixels are sharper */
g.imageSmoothingQuality='high';
const load=s=>new Promise((r,j)=>{const i=new Image();i.onload=()=>r(i);i.onerror=j;i.src=s});
const q=new URLSearchParams(location.search);let start=null,next=1500;
''' + js + "})();\n</script>\n<div class=\"credit ui\">Car model: \"FREE 1997-1999 Toyota Camry\" by Romanov_13, CC BY 4.0, modified<br>Basement models, modified: Drum Kit by Serg.Morgun, mic stand by JMGameDev, bookbag by Jimmy.A.Carter, gym bag by SmallpolyArt, amp cabinets by Ryan_Nein, Jazzmaster by abot86, PA speaker by htut_hutt (CC BY 4.0), can by sidbeyond (Sketchfab Standard); Tube Screamer by fulcrumvisions.com (CC BY-NC-SA 4.0)</div>\n"
t = t.replace('<script src="music_live.js"></script>', live + '<script src="music_live.js"></script>')
assert "img/basement_photo.jpg" in t
t = t.replace("img/basement_photo.jpg", "img/basement_model.jpg").replace('src="music_live.js"', 'src="music_model.js?v=3"')
assert "</body>" in t or True
assert 'data-src="mail.jpg" alt="A wall of brass mailboxes"' in t
t = t.replace('data-src="mail.jpg" alt="A wall of brass mailboxes"', 'src="img/contact_model.jpg?v=3" alt="The front vestibule of a rowhouse, with letters on the tile floor"')
assert 'data-src="office.jpg" alt="A desk under a window"' in t
t = t.replace('data-src="bedroom.jpg" alt="A bedroom at evening"', 'src="img/about_model.jpg?v=6" alt="A front parlor at night: an armchair, a floor lamp, a record player and a window onto the street"')
t = t.replace('data-src="office.jpg" alt="A desk under a window"', 'src="img/work_model.jpg?v=3" alt="A walnut desk under a window at dusk, with a laptop and monitor full of code"')
credit = 'by fulcrumvisions.com (CC BY-NC-SA 4.0)'
assert credit in t
t = t.replace(credit, credit + '<br>Work room, modified: Aeron chair by pistolgripmedia, MacBook Pro by timblewee (CC BY 4.0)<br>Parlor: "Sleeping cat -- Apple LiDAR" by Chris Heinrich (CC BY 4.0), modified; "Acoustic Guitar - steel string" by Glowbox 3D (CC BY 4.0), modified')
# the credits fold away, so they never print over a room's caption
t, n = re.subn(r'<div class="credit ui">(.*?)</div>', lambda m: '<details class="credit ui"><summary>credits</summary><p>' + m.group(1) + '</p></details>', t, count=1, flags=re.S)
assert n == 1
t = t.replace('</style>', 'details.credit{opacity:1;text-align:right}.credit summary{cursor:pointer;list-style:none;opacity:.45}.credit summary::-webkit-details-marker{display:none}\n.credit p{margin:6px 0 0;padding:10px 12px;max-width:min(640px,calc(100vw - 24px));max-height:60vh;overflow:auto;background:rgba(12,10,14,.9);color:var(--paper);text-align:left;line-height:1.5}\n</style>', 1)
FILM = '<!-- 40 mm corner falloff and Portra grain, over whatever is on screen -->\n<div id="vig" style="position:fixed;inset:0;z-index:3;pointer-events:none;background:radial-gradient(ellipse 75% 75% at 50% 48%,rgba(12,10,14,0) 55%,rgba(12,10,14,.16) 82%,rgba(12,10,14,.38) 100%)"></div>\n<div id="grain" style="position:fixed;inset:-256px;z-index:3;pointer-events:none;opacity:.13;mix-blend-mode:overlay;will-change:transform"></div>\n<script>(()=>{const n=256,c=document.createElement(\'canvas\');c.width=c.height=n;const x=c.getContext(\'2d\'),d=x.createImageData(n,n);\nfor(let i=0;i<d.data.length;i+=4){const v=128+(Math.random()+Math.random()+Math.random()-1.5)*66;d.data[i]=v+(Math.random()-.5)*14;d.data[i+1]=v;d.data[i+2]=v+(Math.random()-.5)*14;d.data[i+3]=255}\nx.putImageData(d,0,0);const el=document.getElementById(\'grain\');el.style.backgroundImage=`url(${c.toDataURL()})`;\nif(!matchMedia(\'(prefers-reduced-motion:reduce)\').matches)setInterval(()=>{el.style.transform=`translate(${Math.random()*220|0}px,${Math.random()*220|0}px)`},83)})();</script>\n'
FILM += '<script src="look.js?v=5"></script>\n<script src="room_model.js?v=17"></script>\n<script src="street_look.js?v=5"></script>\n'
t = t.replace("</body>", FILM + "</body>") if "</body>" in t else t + FILM
SHADE = "linear-gradient(180deg,rgba(5,8,16,.45),transparent 24%,transparent 58%,rgba(5,8,16,.72)),linear-gradient(90deg,rgba(5,8,16,.42),transparent 40%)"
assert SHADE in t                                                        # a lighter wash, so the film's lifted blacks survive
t = t.replace(SHADE, "linear-gradient(180deg,rgba(14,14,18,.26),transparent 22%,transparent 62%,rgba(14,14,18,.55)),linear-gradient(90deg,rgba(14,14,18,.24),transparent 38%)")
t = t.replace('<script src="music_model.js', '<script src="flight.js?v=33"></script>\n<script src="music_model.js', 1); assert "flight.js" in t   # filmed camera moves
# the basement is dim inside, so its window on the street is too: no warm waver on it
assert "[1272,1069,76,54,.016,.8,0]," in t and "'../street/plate3d_film_web.jpg'" in t
t = t.replace("[1272,1069,76,54,.016,.8,0],", "").replace("'../street/plate3d_film_web.jpg'", "'../street/plate3d_film_web.jpg?v=2'")
# on a tall screen each room is framed on what matters in it
assert "work:.55,music:.52,about:.45,contact:.45}" in t
t = t.replace("work:.55,music:.52,about:.45,contact:.45}", "work:.37,music:.52,about:.312,contact:.524}")
def one(a, b):
    global t
    assert t.count(a) == 1, (a, t.count(a)); t = t.replace(a, b)
# the street rests while a filmed move plays or a room is open, and otherwise redraws at a film's 24 a second
one("  function frame(ms){\n    g.drawImage(bg,0,0,W,H);\n    flicker(g,ms);", """  let rested=true, drawn=0, t0=0;
  function frame(ms){
    requestAnimationFrame(frame);
    if(window.FLYING||window.INDOORS){rested=true;return}
    if(!rested&&ms-drawn<40) return;
    if(rested){rested=false;t0=ms;start=null;next=ms+(window.STREET_TICK?5000+Math.random()*6000:1500)}     /* back outside: the tree from its first pose, no car mid-road */
    drawn=ms; window.STREET_TICK=(window.STREET_TICK||0)+1;
    g.drawImage(bg,0,0,W,H);
    g.globalAlpha=Math.min(1,(ms-t0)/1500); flicker(g,ms); g.globalAlpha=1;                      /* lights start from the still's level */""")
one("    requestAnimationFrame(frame);\n  }\n  requestAnimationFrame(frame);", "  }\n  requestAnimationFrame(frame);")
one("Math.floor(ms/1000*tm.fps)%tm.n", "Math.floor((ms-t0)/1000*tm.fps)%tm.n")
one("g.scale(1.5,1.5);                /* coordinates stay 2560x1440; the pixels are sharper */", "const px=Math.max(innerWidth,innerHeight*16/9)*Math.min(devicePixelRatio,1.5)>2600?1.5:1;      /* coordinates stay 2560x1440; big screens get more pixels */\ncv.width=W*px;cv.height=H*px;g.scale(px,px);")
t = t.replace("tree2f/", "tree2w/").replace("drive5f/", "drive5w/")
one("padStart(3,'0')}.png`)));\n  const soften", "padStart(3,'0')}.webp?v=2`)));\n  const soften")
one("padStart(3,'0')}.png`)));\n  soften(tree)", "padStart(3,'0')}.webp?v=2`)));\n  soften(tree)")
one("plate3d_film_web.jpg?v=2", "plate3d_film_web.jpg?v=5")
# the grain rests during a move too; phones get a still, cheaper one
one("setInterval(()=>{el.style.transform", "matchMedia('(pointer:coarse)').matches?Object.assign(el.style,{mixBlendMode:'normal',opacity:.035}):setInterval(()=>{if(!window.FLYING&&!window.GLIDING)el.style.transform")
# dusk or night, by the visitor's clock (?time=night|dusk to look); same frames, the sky's light taken out
one("(()=>{const W=2560,H=1440,cv=", """{const h=new Date().getHours()+new Date().getMinutes()/60, t=new URLSearchParams(location.search).get('time');window.NIGHT=t?t==='night':h>=19.5||h<5.5}
(()=>{const W=2560,H=1440,cv=""")
one("'../street/plate3d_film_web.jpg?v=5'", "`../street/plate3d_${window.NIGHT?'night':'film'}_web.jpg?v=5`")
one("`../street/tree2w/f$", "`../street/tree2${window.NIGHT?'nw':'w'}/f$")
one("`../street/drive5w/f$", "`../street/drive5${window.NIGHT?'nw':'w'}/f$")
# what each room says lives in rooms.html; it scrolls up over the room (read.css, read.js)
src = open("rooms.html").read()
for part in re.split(r"<!--room (?=\w+-->)", src)[1:]:
    name, body = part.split("-->", 1)
    body, *pages = re.split(r"<!--page (?=[\w-]+-->)", body)              # pages inside the room, at #room/page
    pages = "".join(f'<article class="page" data-p="{p.split("-->", 1)[0]}" hidden><a class="up" href="#{name}">← {name}</a>' + p.split("-->", 1)[1].strip() + "</article>" for p in pages)
    opening, _, more = body.split("<!--open-->", 1)[1].partition("<!--more-->")
    back = '<button class="back">← back to the street</button>'
    on = ('<button class="next">Read more ↓</button>' if more else "") + back
    html = '<div class="dim"></div><div class="scroll" tabindex="-1"><div class="open"><div class="panel">' + opening.strip() + '<div class="after">' + on + '</div></div></div>' \
         + ('<div class="more">' + more.strip() + back + '</div>' if more else "") + pages + '</div></section>'
    t, n = re.subn(r'(<section class="room" data-r="' + name + r'">.*?)<div class="panel">.*?</section>', lambda m: m.group(1) + html, t, count=1, flags=re.S)
    assert n == 1, name
# an address may name a page inside a room (#music/kayfabe); Escape steps out of the page first
one("const read=()=>{const k=location.hash.slice(1);", "const roomOf=()=>location.hash.slice(1).split('/')[0];\nconst read=()=>{const k=roomOf();")
one("if(e.key==='Escape')home()", "if(e.key==='Escape')location.hash=location.hash.includes('/')?roomOf():''")
one("if(q0.has('p')){ const k=location.hash.slice(1);", "if(q0.has('p')){ const k=roomOf();")
one("else { const k=location.hash.slice(1);", "else { const k=roomOf();")
t = t.replace("</style>", open("read.css").read() + "</style>", 1)
one('<script src="flight.js?v=33"></script>', '<script src="read.js?v=9"></script>\n<script src="flight.js?v=45"></script>')
one("room_model.js?v=17", "room_model.js?v=18"); one("music_model.js?v=3", "music_model.js?v=4")
# a first visit: draw the street as soon as its picture and one tree frame are in; the sway, then the cars, follow behind the clips
one("  const meta=await (await fetch('../street/drive5w/meta.json')).json();\n  const bg=await load(", "  const json=async s=>(await fetch(s)).json(), side=window.NIGHT?'nw':'w', pad=i=>String(i).padStart(3,'0');\n  const treeAt=i=>load(`../street/tree2${side}/f${pad(i)}.webp?v=2`).then(soft1);\n  const first=[json('../street/drive5w/meta.json'),json('../street/tree2w/meta.json'),treeAt(0)];\n  const bg=await load(")
i = t.index("  const imgs=await Promise.all(meta.frames.map("); j = t.index("  const k=W/meta.res[0], dur=")
old = t[i:j]; body = old[old.index("    const c=document.createElement('canvas')"):old.index("    list[i]=c;")]
t = t[:i] + """  const [meta,tm,pose]=await Promise.all(first); let tree=[pose], imgs=null, sway=null;
  const rest=async()=>{ tree=await Promise.all([...Array(tm.n).keys()].map(i=>i?treeAt(i):pose)); sway=null;
    imgs=await Promise.all(meta.frames.map(f=>load(`../street/drive5${side}/f${pad(f.i)}.webp?v=2`).then(soft1))) };
  let begun=false; window.STREET_REST=()=>{ if(!begun){begun=true;rest()} }; setTimeout(STREET_REST,9000);      /* flight.js calls this once the clips are in */
""" + t[j:]
one("(async()=>{\n  const json=", "function soft1(im){                      /* soften a crop's edges so the shadow layer has no hard line */\n" + body + "    return c;\n}\n(async()=>{\n  const json=")
one("if(rested){rested=false;t0=ms;", "if(rested){rested=false;t0=ms;sway=null;")
one("    {const im=tree[q.has('t')?+q.get('t'):Math.floor((ms-t0)/1000*tm.fps)%tm.n]", "    if(sway===null) sway=ms;\n    {const im=tree[(q.has('t')?+q.get('t'):Math.floor((ms-sway)/1000*tm.fps))%tree.length]")
one("if(start===null&&ms>next)start=ms;", "if(start===null&&imgs&&ms>next)start=ms;")
one("if(q.has('n'))n=+q.get('n');", "if(q.has('n'))n=imgs?+q.get('n'):null;")
one("    g.drawImage(bg,0,0,W,H);\n    g.globalAlpha", "    g.drawImage(bg,0,0,W,H); if(window.STREET_TICK===1) $('.view').classList.add('lit');\n    g.globalAlpha")
one("i.onload=()=>r(i);i.onerror=j;i.src=s});\nconst q=", "i.onload=()=>r(i);i.onerror=j;if(s.includes('plate3d'))i.fetchPriority='high';i.src=s});\nconst q=")
t = t.replace("</style>", ".view{opacity:0;transition:opacity .6s}.view.lit{opacity:1}\n</style>", 1)
# the same address the shaders ask for, so each room's picture is fetched once
t, n = re.subn(r'src="img/(about|work|contact|basement)_model\.jpg\?v=\d+"', r'fetchpriority="low" src="img/\1_model.jpg?v=11"', t); assert n == 4, n
open("d26.html", "w").write(t)
