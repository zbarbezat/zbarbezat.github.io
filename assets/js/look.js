/* the camera follows the mouse, a hair. LOOK is -1..1, eased; the basement and street read it for real depth,
   the other (flat) rooms just drift a few pixels */
(()=>{
const LOOK=window.LOOK={x:0,y:0};
if(matchMedia('(prefers-reduced-motion: reduce)').matches) return;
let tx=0,ty=0,sx=0,sy=0,last=0;
addEventListener('pointermove',e=>{if(e.pointerType==='touch')return;tx=e.clientX/innerWidth*2-1;ty=e.clientY/innerHeight*2-1});
document.documentElement.addEventListener('pointerleave',()=>{tx=ty=0});
const flats=[...document.querySelectorAll('.room:not([data-r=music]):not([data-r=contact]):not([data-r=work]):not([data-r=about]) .stage')];
let onStreet=1;
const move=(el,k)=>{el.style.translate=`${-LOOK.x*9*k}px ${-LOOK.y*5*k}px`;el.style.scale=String(1+.016*k)};
(function step(ms){
  requestAnimationFrame(step);
  const dt=Math.min(.05,(ms-last)/1000||0); last=ms;
  const f=1-Math.exp(-dt*3.2);                       /* a heavy tripod head: it settles, never snaps */
  LOOK.x+=(tx-LOOK.x)*f; LOOK.y+=(ty-LOOK.y)*f;
  /* the street holds still while the camera is going through a window, so the opening stays aligned */
  onStreet+=((location.hash.length>1?0:1)-onStreet)*(1-Math.exp(-dt*9));
  LOOK.street=onStreet;
  flats.forEach(el=>move(el,1));
})(0);
})();
