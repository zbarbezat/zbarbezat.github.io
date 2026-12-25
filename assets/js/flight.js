/* Rooms with a filmed camera move (flight/fly.py): play it, then hand over to the live room, and backwards on the way out.
   The clips already carry the zoom, bend and falloff the live page draws (flight/finish.py); the shade is laid on here.
   Phones get their own upright clips, with the sideways follow filmed in. */
(()=>{
const PACE=+new URLSearchParams(location.search).get('pace')||.75;    /* the clips run 1.6 s (contact 2.6) at full speed; played slower because that felt rushed. ?pace=1 to compare */
const FLY={about:'v=33',work:'v=33',music:'v=33',contact:'v=33'}, plain=go;
const PAN={"about":[0.44,0.45,0.459,0.473,0.491,0.511,0.531,0.551,0.569,0.583,0.592,0.595,0.59,0.581,0.561,0.537,0.515,0.496,0.476,0.451,0.42,0.388,0.358,0.335,0.312],"work":[0.44,0.449,0.459,0.473,0.49,0.51,0.53,0.551,0.569,0.584,0.593,0.597,0.592,0.582,0.562,0.538,0.517,0.5,0.484,0.466,0.445,0.422,0.402,0.386,0.37],"music":[0.44,0.454,0.467,0.485,0.507,0.529,0.551,0.571,0.588,0.601,0.608,0.608,0.6,0.588,0.566,0.54,0.52,0.508,0.504,0.505,0.508,0.512,0.515,0.518,0.52],"contact":[0.44,0.439,0.458,0.515,0.635,0.743,0.818,0.831,0.799,0.735,0.647,0.578,0.524,0.505,0.5,0.5,0.5,0.501,0.502,0.506,0.51,0.515,0.519,0.522,0.524]};   /* flight/pan.py: only for tablets held upright */
const css=document.createElement('style');
css.textContent='.flight{position:fixed;inset:0;z-index:2;overflow:hidden;opacity:0;visibility:hidden;pointer-events:none}.flight video{position:absolute;object-fit:cover;will-change:transform}';
document.head.append(css);
const upright=()=>innerWidth/innerHeight<=608/1080, clips={}; let flying=null, leaving=0;
function clip(k,way){                                          /* way: in, out, or the room it goes on to. Made when first wanted, for the screen as it is now */
  const id=k+'_'+way+(upright()?'_tall':''), when=window.NIGHT?'_night':'', on=!!FLY[way];
  if(clips[id]) return clips[id];
  const box=document.createElement('div'), v=document.createElement('video'); box.className='flight'; box.setAttribute('aria-hidden','true');
  v.muted=v.playsInline=true; v.defaultPlaybackRate=v.playbackRate=PACE; v.setAttribute('playsinline',''); v.preload='auto'; v.src=`/assets/rooms/${k}_${way}${when}${upright()?'_tall':''}.mp4?${on?LINKS:FLY[k]}`;
  const shades=['#street~.shade, .shade',`.room[data-r=${k}] .shade`,...(on?[`.room[data-r=${way}] .shade`]:[])].map(q=>{
    const d=document.createElement('div'); d.className='shade'; d.style.background="none"; d.style.backgroundImage=getComputedStyle(document.querySelector(q)).backgroundImage; return d});
  const same=shades.every(d=>d.style.backgroundImage===shades[0].style.backgroundImage);
  box.append(v,...(same?[shades[0]]:shades)); document.body.append(box);
  return clips[id]={box,v,tall:upright(),shades:same?null:shades};
}
/* window to window (flight/links.sh): out of one window, along the front of the house and in at the next, without going back to the street */
const LINKS='v=2', VIA={"work_about":[0.37,0.385,0.413,0.441,0.473,0.496,0.521,0.551,0.57,0.569,0.55,0.526,0.517,0.525,0.549,0.568,0.569,0.55,0.517,0.49,0.459,0.415,0.375,0.334,0.312],"about_contact":[0.312,0.346,0.399,0.459,0.501,0.54,0.581,0.593,0.59,0.592,0.602,0.613,0.594,0.551,0.514,0.503,0.5,0.5,0.501,0.504,0.508,0.513,0.518,0.522,0.524],"about_music":[0.312,0.334,0.375,0.415,0.459,0.49,0.517,0.549,0.568,0.566,0.549,0.527,0.522,0.532,0.559,0.578,0.576,0.556,0.528,0.514,0.508,0.51,0.513,0.518,0.52],"work_music":[0.37,0.385,0.413,0.441,0.473,0.496,0.521,0.551,0.57,0.568,0.551,0.529,0.523,0.533,0.56,0.578,0.577,0.556,0.528,0.514,0.508,0.51,0.513,0.518,0.52],"work_contact":[0.37,0.394,0.43,0.473,0.506,0.542,0.583,0.595,0.591,0.593,0.603,0.613,0.595,0.551,0.514,0.503,0.5,0.5,0.501,0.504,0.508,0.513,0.518,0.522,0.524],"music_contact":[0.52,0.516,0.511,0.508,0.518,0.547,0.591,0.608,0.599,0.586,0.588,0.605,0.592,0.551,0.514,0.503,0.5,0.5,0.501,0.504,0.508,0.513,0.518,0.522,0.524]};    /* flight/finish_link.py: the follow, again only for tablets held upright */
const via=(a,b)=>VIA[a+'_'+b]||[...VIA[b+'_'+a]].reverse();
/* the ways in are fetched one at a time once the street is up; a way out on arrival */
function queue(ks){ const k=ks.shift(); if(!k){ if(window.STREET_REST) STREET_REST(); return } const {v}=clip(k,'in'), next=()=>{v.removeEventListener('canplaythrough',next); queue(ks)};
  v.readyState>3?queue(ks):v.addEventListener('canplaythrough',next) }
const idle=()=>{ if(at&&prog===1&&FLY[at]&&!flying){ window.INDOORS=true; ahead(at) }          /* a link straight into a room */
  if(!(navigator.connection||{}).saveData && !still.matches) queue(Object.keys(FLY)) };
document.readyState==='complete'?setTimeout(idle,800):addEventListener('load',()=>setTimeout(idle,800));
/* on arrival: the way back out, then the ways on from here, one at a time; the ways on from the last room are let go */
function ahead(k){
  for(const id in clips){ const [a,b]=id.split('_'); if(FLY[b]&&a!==k&&!(flying&&flying.v===clips[id].v)){ const {v,box}=clips[id]; delete clips[id]; setTimeout(()=>{ v.removeAttribute('src'); v.load(); box.remove() },400) } }
  const next=ks=>{ if(at!==k) return; const w=ks.shift(); if(!w) return; const {v}=clip(k,w); let went=false; const on=()=>{ if(!went){ went=true; next(ks) } };
    if(v.readyState>3||v.error) on(); else ['canplaythrough','error'].forEach(e=>v.addEventListener(e,on,{once:true})) };
  const saver=(navigator.connection||{}).saveData; clip(k,'out'); if(!saver && !still.matches) setTimeout(()=>next(['out',...Object.keys(FLY).filter(r=>r!==k)]),0);
}
const level=()=>{ if(window.LOOK) LOOK.x=LOOK.y=0 };           /* the clips end looking straight ahead; the mouse eases in from there */
const inRoom=k=>{window.INDOORS=true; ahead(k); level(); want=at=k; prog=1; frame(k,1); $(`.room[data-r=${k}]`).classList.add('show'); chrome(); if(window.ARRIVED) ARRIVED(k)};
const outside=()=>{window.INDOORS=false; level(); if(at) reset(at); at=null; want=null; prog=0; chrome()};
function place(k,c){
  const st=$(`.room[data-r=${k}] .stage`).style, h=parseFloat(st.height), w=h*608/1080;
  Object.assign(c.v.style, c.tall ? {left:(innerWidth-w)/2+'px',top:st.top,width:w+'px',height:h+'px'}
                                  : {left:st.left,top:st.top,width:st.width,height:st.height});
}
function play(k,way,done){
  const c=clip(k,way), {v,box}=c, moves=[]; let over=false, guard;
  place(k,c);
  const fade=(to,ms)=>{ box.getAnimations().forEach(a=>a.cancel()); const from=getComputedStyle(box).opacity; box.style.opacity=to; box.animate([{opacity:from},{opacity:to}],ms) };
  const end=()=>{ if(over) return; over=true; clearTimeout(guard); flying=null; window.FLYING=false; done();
    requestAnimationFrame(()=>requestAnimationFrame(()=>{ fade(0,220);     /* the live picture has drawn itself underneath by now */
      setTimeout(()=>{ if(!flying||flying.v!==v){ box.style.visibility='hidden'; v.pause(); moves.forEach(a=>a.cancel()) } },240) })) };
  flying={v,end,place:()=>place(k,c)};
  v.onended=v.onerror=end; v.currentTime=0;
  guard=setTimeout(end,3500);                                  /* never strand a visitor: a clip that has not begun by now is skipped, */
  let up=false;
  const show=()=>{ if(over||up) return; up=true; window.FLYING=true;
    clearTimeout(guard); guard=setTimeout(end,v.duration*1000/PACE+2000);      /* and one that sticks halfway is cut short */
    box.style.visibility='visible'; fade(1,120);
    const ms=v.duration*1000/PACE, flip=way==='out', run=(el,frames)=>moves.push(el.animate(flip?frames.reverse():frames,{duration:ms,fill:'both'}));
    if(c.shades){ const [street,here,next]=c.shades;
      if(next){ run(street,[{opacity:0},{opacity:1},{opacity:0}]); run(here,[{opacity:1},{opacity:0},{opacity:0}]); run(next,[{opacity:0},{opacity:0},{opacity:1}]) }
      else { run(street,[{opacity:1},{opacity:0}]); run(here,[{opacity:0},{opacity:1}]) } }
    if(!c.tall && innerWidth<innerHeight){ const w=parseFloat(v.style.width), l=parseFloat(v.style.left);
      run(v,(FLY[way]?via(k,way):PAN[k]).map(fx=>({transform:`translateX(${Math.min(0,Math.max(innerWidth-w,innerWidth/2-fx*w))-l}px)`}))) }
    if(way!=='in') setTimeout(()=>{ if(!over){ reset(k); at=null; prog=0 } },160) };
  v.play().then(()=>{ v.requestVideoFrameCallback ? (v.requestVideoFrameCallback(show), setTimeout(show,250)) : show() }, end);
}
go=k=>{
  clearTimeout(leaving);
  if(flying) flying.end();
  if(still.matches) return plain(k);
  if(at && FLY[at] && at!==k && prog===1){                     /* step out through the same window: to the street, or straight on to the next room */
    const from=at, ms=window.SETTLE?SETTLE(from):0; want=null; $(`.room[data-r=${from}]`).classList.remove('show');
    if(k) want=k;                                             /* the menu marks where we are going */
    const out=()=>k ? play(from,k,()=>{ if(at) reset(at); inRoom(k) }) : play(from,'out',outside); chrome();
    if(ms) leaving=setTimeout(out,ms); else out();        /* scrolled down: the lights come up first */
    return;
  }
  if(k && FLY[k] && !at){ want=k; chrome(); return play(k,'in',()=>inRoom(k)) }
  plain(k);
};
let wide=innerWidth;                                           /* a phone's toolbar coming or going changes only the height */
addEventListener('resize',()=>{ if(!flying) return; if(innerWidth!==wide) flying.end(); else flying.place() });
addEventListener('resize',()=>{ wide=innerWidth });
})();
