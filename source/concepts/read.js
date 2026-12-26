/* Reading in a room: the page scrolls inside the room, the picture dims behind it, and the room
   is put back exactly as the camera left it before a move out begins. */
(()=>{
const head=$('header'), rooms={}, calm=matchMedia('(prefers-reduced-motion:reduce)');
/* the move down to the words: quick away, soft landing, and little time spent at speeds below a pixel a frame, where
   scrolling ticks. It is a real scroll on purpose: sliding the page as a layer made Chrome lose the text now and then.
   Any wheel, touch, click or key hands control back. */
let raf=0, waiting=0;
const shadow=(box,y)=>{ const f=Math.max(0,Math.min(1,y/(box.clientHeight*.6))); return .84*f*(2-f) };       /* how dark the room is with the page this far up */
const ease=x=>{ let a=0,b=1,t=x; for(let i=0;i<22;i++){ const u=1-t; if(3*u*u*t*.4+3*u*t*t*.15+t*t*t<x) a=t; else b=t; t=(a+b)/2 } return 3*(1-t)*t*t+t*t*t };   /* cubic-bezier(.4,0,.15,1) */
const halt=()=>{ clearTimeout(waiting); cancelAnimationFrame(raf); if(window.GLIDING){ window.GLIDING=false; window.READING=false } };
['wheel','touchstart','pointerdown','keydown'].forEach(e=>addEventListener(e,halt,{passive:true,capture:true}));
function glide(box,more,ms){
  halt(); const dim=box.parentNode.querySelector('.dim'), from=box.scrollTop, to=Math.min(box.scrollHeight-box.clientHeight,Math.round(more.offsetTop-parseFloat(document.documentElement.style.getPropertyValue('--head')))); let t0=0;
  if(calm.matches){ box.scrollTop=to; return }
  window.GLIDING=window.READING=true;                    /* the room and the grain rest while the page moves */
  const step=now=>{ t0=t0||now; const p=Math.min(1,(now-t0)/ms), y=from+(to-from)*ease(p); box.scrollTop=y; dim.style.opacity=shadow(box,y);
    if(p<1) raf=requestAnimationFrame(step); else window.GLIDING=false };
  raf=requestAnimationFrame(step);
}
const size=()=>document.documentElement.style.setProperty('--head',Math.round(head.getBoundingClientRect().bottom)+'px');
size(); addEventListener('resize',size);
chrome();                                     /* the credits arrive after the first pass, so hide them here when a link opens straight into a room */
$$('.room').forEach(room=>{
  const box=room.querySelector('.scroll'), dim=room.querySelector('.dim'), next=room.querySelector('.next'), more=room.querySelector('.more');
  const open=room.querySelector('.open'), pages=[...room.querySelectorAll('.page')]; let page=null;
  const level=()=>{ if(!room.classList.contains('show')) return;            /* a flick still coasting as you leave must not dim the room again */
    if(page){ dim.style.opacity=.84; window.READING=true; return }
    dim.style.opacity=shadow(box,box.scrollTop);
    window.READING=window.GLIDING||box.scrollTop>=box.clientHeight*.6 };          /* the room rests once it is nearly dark */
  box.addEventListener('scroll',level,{passive:true});
  if(next) next.onclick=()=>{ glide(box,more,900); box.focus({preventScroll:true}) };
  /* a page inside the room (#music/kayfabe) takes the place of the opening words, with the lights down */
  const turn=()=>{ const [r,p]=location.hash.slice(1).split('/'); if(r!==room.dataset.r) return;      /* on the way out the page stays as it is */
    const to=pages.find(a=>a.dataset.p===p)||null, from=page; if(to===from) return;
    halt(); page=to; open.hidden=!!to; pages.forEach(a=>a.hidden=a!==to); box.classList.toggle('paged',!!to); box.scrollTop=0;
    if(!room.classList.contains('show')) return;
    room.classList.add('turn'); setTimeout(()=>room.classList.remove('turn'),450); level();
    if(!calm.matches) (to||open).animate([{opacity:0},{opacity:1}],{duration:450,easing:'ease-out'});
    (to?box:open.querySelector(`a[href="#${r}/${from.dataset.p}"]`)||box).focus({preventScroll:true}) };
  if(pages.length){ turn(); addEventListener('hashchange',turn) }
  let shown=false;
  const arrive=()=>{ const s=room.classList.contains('show'); if(s===shown) return; shown=s;
    if(s){ box.scrollTop=0; level(); box.focus({preventScroll:true}) }      /* arrow keys and space scroll straight away */
    else { halt(); window.READING=false; dim.style.opacity=0 } };
  new MutationObserver(arrive).observe(room,{attributes:true,attributeFilter:['class']}); arrive();
  rooms[room.dataset.r]=box;
});
/* how long to wait for the lights to come back up before the camera may leave */
window.ARRIVED=k=>{ const box=rooms[k], more=box.querySelector('.more'); if(!more) return;      /* the filmed move has landed: a beat to see the room, then read */
  halt(); waiting=setTimeout(()=>glide(box,more,1050),950) };
window.SETTLE=k=>{ halt(); return rooms[k].scrollTop>4||rooms[k].classList.contains('paged')?280:0 };
})();
