/* camera: one continuous move through the opening. p = 0 on the street, 1 inside the room */
const BASE = 'img/'+(new URLSearchParams(location.search).get('b')||'hq')+'/';
$$('img[data-src]').forEach(i=>i.src=BASE+i.dataset.src);
ORDER.forEach(k=>['dawn','day','dusk','night'].forEach(tm=>{             /* sharp patches around each opening */
  const c=new Image(); c.className='close'; c.alt=''; c.dataset.t=tm; c.dataset.close=1;
  c.onload=()=>{ $('.tod').append(c); paint(); };
  c.src=BASE+`c_${tm}_${k}.jpg`;
  Object.assign(c.style,{left:(T[k][0]-.07)*100+'%',top:(T[k][1]-.07)*100+'%',width:'14%',height:'14%',right:'auto',bottom:'auto'});
}));

const clamp=v=>Math.max(0,Math.min(1,v)), smooth=(a,b,v)=>{const x=clamp((v-a)/(b-a));return x*x*(3-2*x)}, lerp=(a,b,f)=>a+(b-a)*f;
const ASPECT={work:.5,about:.5,contact:.45,music:2.1};               /* real width / height of each opening */
function frame(k,p){
  const vw=innerWidth, vh=innerHeight, W=parseFloat(street.style.width), H=parseFloat(street.style.height), L=parseFloat(street.style.left), Tp=parseFloat(street.style.top);
  const q=QUADS[k].map(([x,y])=>[L+x*W, Tp+y*H]);
  const c0=[0,1].map(i=>(q[0][i]+q[1][i]+q[2][i]+q[3][i])/4);
  const h0=((q[3][1]-q[0][1])+(q[2][1]-q[1][1]))/2, asp=ASPECT[k], h1=Math.max(vh,vw/asp)*1.3;
  const e=p*p*p*(p*(p*6-15)+10);                                      /* ease in and out */
  const s=h0*Math.pow(h1/h0,e), w=(1-h0/s)/(1-h0/h1);                 /* steady dolly: size grows exponentially */
  const c=[lerp(c0[0],vw/2,w), lerp(c0[1],vh/2,w)];
  /* affine only (zoom + straighten): a true perspective warp sends the far end of the block to infinity */
  const u=[0,1].map(n=>((q[1][n]-q[0][n])+(q[2][n]-q[3][n]))/2), v=[0,1].map(n=>((q[3][n]-q[0][n])+(q[2][n]-q[1][n]))/2);
  const det=u[0]*v[1]-v[0]*u[1], tu=asp*h0, tv=h0, turn=w*.85;
  const R=[tu*v[1]/det, -tu*v[0]/det, -tv*u[1]/det, tv*u[0]/det];        /* maps the window's edges to upright */
  const M=[lerp(1,R[0],turn), lerp(0,R[1],turn), lerp(0,R[2],turn), lerp(1,R[3],turn)], z=s/h0;
  const A=z*M[0], C=z*M[1], B=z*M[2], D=z*M[3];
  const to=([x,y])=>[c[0]+A*(x-c0[0])+C*(y-c0[1]), c[1]+B*(x-c0[0])+D*(y-c0[1])];
  const d=q.map(to), o=to([L,Tp]);
  street.style.transform = p ? `matrix(${A},${B},${C},${D},${o[0]-L},${o[1]-Tp})` : '';

  if(p){ /* only keep the part of the facade that can be on screen, so the browser can still draw it */
    const reach=h0*Math.max(1.4, 1.25*Math.max(vw,vh)/s), cx=c0[0]-L, cy=c0[1]-Tp;
    const x0=Math.max(0,cx-reach), x1=Math.min(W,cx+reach), y0=Math.max(0,cy-reach), y1=Math.min(H,cy+reach);
    street.style.clipPath=`polygon(${x0}px ${y0}px,${x1}px ${y0}px,${x1}px ${y1}px,${x0}px ${y1}px)`;
  } else street.style.clipPath='';
  const room=$(`.room[data-r=${k}]`), st=room.querySelector('.stage'), door=k==='contact';
  const glass = door ? 1 : smooth(.0,.26,p);
  const open = door ? smooth(.02,.42,p) : 1;                          /* the front door swings open */
  const hole = door ? [d[0],[lerp(d[0][0],d[1][0],open),lerp(d[0][1],d[1][1],open)],[lerp(d[3][0],d[2][0],open),lerp(d[3][1],d[2][1],open)],d[3]] : d;
  room.style.visibility = p>0?'visible':'hidden';
  room.style.opacity = door ? (p>0.02?1:0) : glass;
  room.style.clipPath = p>=1 ? 'none' : `polygon(${hole.map(([x,y])=>`${x}px ${y}px`).join(',')})`;
  const qw=Math.hypot(d[1][0]-d[0][0],d[1][1]-d[0][1]), k0=Math.min(1,Math.max(qw/vw,h0/vh)*1.7);
  const r=lerp(k0,1,Math.pow(w,.9)), rc=[lerp(c[0],vw/2,w), lerp(c[1],vh/2,w)];
  st.style.transformOrigin=`${vw/2-parseFloat(st.style.left)}px ${vh/2-parseFloat(st.style.top)}px`;
  st.style.transform = p>=1 ? '' : `translate(${rc[0]-vw/2}px,${rc[1]-vh/2}px) scale(${r})`;
  room.classList.toggle('show',p>.9);

  const svg=$('#frame'), fo = door ? 0 : glass*(1-smooth(.5,.8,p));    /* mullions you pass between */
  if(!p||fo<=0){svg.innerHTML='';return}
  const mid=(a,b,f=.5)=>[lerp(a[0],b[0],f),lerp(a[1],b[1],f)];
  const bars = k==='music' ? [1/3,2/3].map(f=>[mid(d[0],d[1],f),mid(d[3],d[2],f)]) : [[mid(d[0],d[1]),mid(d[3],d[2])],[mid(d[0],d[3]),mid(d[1],d[2])]];
  svg.style.opacity=fo;
  svg.innerHTML=`<polygon points="${d.map(x=>x.join(',')).join(' ')}" fill="none" stroke="#190f0a" stroke-width="${s*.04}" stroke-linejoin="round"/>`+
    bars.map(([a,b])=>`<line x1="${a[0]}" y1="${a[1]}" x2="${b[0]}" y2="${b[1]}" stroke="#190f0a" stroke-width="${s*.022}"/>`).join('');
}

const still=matchMedia('(prefers-reduced-motion:reduce)');
let at=null, prog=0, want=null, raf=0, last=0;
function chrome(){
  const inside=want||(at&&prog>0);
  $$('nav button').forEach(b=>b.setAttribute('aria-current',b.dataset.k===want));
  $$('.ui').forEach(e=>{e.style.opacity=inside?0:1;e.style.pointerEvents=inside?'none':''});
  $$('.spot').forEach(s=>{s.style.display=inside?'none':'';s.classList.remove('on')});
}
function reset(k){const r=$(`.room[data-r=${k}]`); r.style.visibility='hidden'; r.classList.remove('show'); street.style.transform=''; street.style.clipPath=''; $('#frame').innerHTML=''}
function tick(now){
  const dt=Math.max(0,Math.min(50,now-last))/(still.matches?1:2600); last=now;
  if(at!==want && at){ prog=Math.max(0,prog-dt*1.35); frame(at,prog); if(prog===0){reset(at); at=null} }   /* step back out first */
  else if(want){ at=want; prog=Math.min(1,prog+dt); frame(at,prog) }
  chrome();
  const busy = at!==want || (want && prog<1);
  raf = busy ? requestAnimationFrame(tick) : 0;
}
function go(k){ want=k; if(!raf){last=performance.now(); raf=requestAnimationFrame(tick)} chrome(); }
