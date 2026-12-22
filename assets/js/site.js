const NS='http://www.w3.org/2000/svg',svg=document.getElementById('art');
const el=(n,a={},p)=>{const e=document.createElementNS(NS,n);for(const k in a)e.setAttribute(k,a[k]);if(p)p.appendChild(e);return e};
const rnd=(()=>{let s=21;return()=>(s=(s*16807)%2147483647)/2147483647})();
const cloudsG=el('g',{},svg);
function cumulus(cx,cy,k,cls){const w=el('g',{class:cls,filter:'url(#cloudf)'},cloudsG),pts=[[0,0,80],[90,-30,95],[190,-10,85],[-90,10,70],[60,-110,80],[130,-130,70],[20,-170,60],[100,-200,55],[-30,-90,65],[170,-95,65],[250,20,60],[-150,30,50]];
 const s=el('g',{transform:`translate(${cx} ${cy+18*k}) scale(${k})`},w),m=el('g',{transform:`translate(${cx} ${cy}) scale(${k})`},w);
 pts.forEach(([x,y,r])=>el('circle',{cx:x,cy:y,r,style:'fill:var(--cloudS)'},s));pts.forEach(([x,y,r])=>el('circle',{cx:x-4,cy:y-10,r:r*.92,style:'fill:var(--cloud)'},m))}
cumulus(930,340,.58,'cloud');cumulus(330,360,.46,'cloud c2');cumulus(1250,330,.44,'cloud c3');cumulus(640,250,.3,'cloud c2');
const washes=el('g',{filter:'url(#wash)'},svg),lines=el('g',{filter:'url(#boil)'},svg);let LT=lines,WT=washes;
let N=0;
const cr=(P,closed)=>{const n=P.length;let d=`M${P[0][0].toFixed(1)} ${P[0][1].toFixed(1)}`;const g=i=>closed?P[(i+n)%n]:P[Math.max(0,Math.min(n-1,i))];
 for(let i=0;i<(closed?n:n-1);i++){const p0=g(i-1),p1=g(i),p2=g(i+1),p3=g(i+2);d+=`C${(p1[0]+(p2[0]-p0[0])/6).toFixed(1)} ${(p1[1]+(p2[1]-p0[1])/6).toFixed(1)} ${(p2[0]-(p3[0]-p1[0])/6).toFixed(1)} ${(p2[1]-(p3[1]-p1[1])/6).toFixed(1)} ${p2[0].toFixed(1)} ${p2[1].toFixed(1)}`}return d};
function ln(pts,o={}){const j=o.j??2.2,dense=[];
 for(let i=0;i<pts.length-1;i++){const[x1,y1]=pts[i],[x2,y2]=pts[i+1],n=Math.max(1,Math.round(Math.hypot(x2-x1,y2-y1)/(o.step||110)));for(let k=0;k<n;k++)dense.push([x1+(x2-x1)*k/n,y1+(y2-y1)*k/n])}
 dense.push(pts[pts.length-1]);const P=dense.map(([x,y])=>[x+(rnd()-.5)*2*j,y+(rnd()-.5)*2*j]);
 let d;if(o.sharp)d='M'+P.map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join(' L');else d=cr(P,false);
 el('path',{d,pathLength:1,class:'ink',style:`animation-delay:${(.3+Math.min(N++*.009,6)).toFixed(2)}s;animation-duration:${o.dur||1.1}s`},LT)}
const loopPts=(cx,cy,rx,ry,k=9)=>{const p=[];for(let i=0;i<k;i++){const a=i/k*6.283+rnd()*.3;p.push([cx+Math.cos(a)*rx*(.9+rnd()*.2),cy+Math.sin(a)*ry*(.9+rnd()*.2)])}p.push(p[0].map((v,i)=>v+(rnd()-.5)*5));return p};
const loop=(cx,cy,rx,ry,k)=>ln(loopPts(cx,cy,rx,ry,k),{j:1,step:999});
const G=600;
const xf=(pts,ox,oy,s=1,ang=0)=>pts.map(([x,y])=>{const X=x*s,Y=y*s;return[ox+X*Math.cos(ang)-Y*Math.sin(ang),oy+X*Math.sin(ang)+Y*Math.cos(ang)]});
const GY=690;
const wr=(x,y,w,h,fill,op=.95,cls)=>el('rect',{x,y,width:w,height:h,fill,opacity:op,...(cls?{class:cls}:{})},WT);
const sq=(x,y,w,h,o={})=>ln([[x,y],[x+w,y+1],[x+w+1,y+h],[x-1,y+h-1],[x,y-1]],{j:1,sharp:1,dur:.6,...o});
const txt=(x,y,s,size=15,cls='room-label')=>{const e=el('text',{x,y,class:cls,'font-size':size},LT);e.textContent=s;return e};
const BR=['#a65a45','#c4d6ea','#efe7d2','#a65a45','#c4d6ea','#e9b9a6','#efe7d2'];
const C={brick:'#a65a45',brown:'#6f4f43',cream:'#e4dcc8',sage:'#b4bfa6',slate:'#4f5a68',blue:'#b0644b',butter:'#cdbb92',wood:'#e4dfd0',shut:'#2f4a3a',door:'#b66f52'};
const LITc='#f0d890';
wr(30,GY,1260,24,'#bdb8aa',.95);
const hsh=(a,b)=>Math.abs(Math.sin(a*12.9898+b*78.233)*43758.5453)%1;
function win(x,y,w,h,o={}){const lit=rnd()<.38;
 wr(x,y+1,w,h,lit?LITc:'#6f8296',lit?.95:.5,lit&&rnd()<.5?'pulse':undefined);
 if(o.arch)ln([[x,y+h],[x,y+9],[x+w/2,y-4],[x+w,y+9],[x+w,y+h],[x,y+h]],{j:.5,dur:.5});else sq(x,y,w,h,{dur:.4,j:.6});
 if(!o.nomull){ln([[x+w/2,y+(o.arch?2:0)],[x+w/2,y+h]],{j:.3,dur:.2});if(!o.arch&&h>34)ln([[x,y+h*.4],[x+w,y+h*.4]],{j:.25,dur:.15})}
 if(o.lintel)ln([[x-5,y-6],[x+w+5,y-6]],{j:.4,dur:.2});
 if(o.sill)ln([[x-5,y+h+4],[x+w+5,y+h+4]],{j:.4,dur:.2});wdetail(x,y,w,h,o);
 if(o.shut){wr(x-10,y,8,h,C.shut,.9);wr(x+w+4,y,8,h,C.shut,.9);ln([[x-10,y],[x-10,y+h],[x-2,y+h],[x-2,y]],{j:.3,sharp:1,dur:.3});ln([[x+w+4,y],[x+w+4,y+h],[x+w+12,y+h],[x+w+12,y]],{j:.3,sharp:1,dur:.3})}}
function wdetail(x,y,w,h,o){const q=hsh(x,y);
 if(h>30&&!o.arch){
  
  if(q<.14){ln([[x+2,y+2],[x+w*.38,y+h*.5],[x+2,y+h*.5]],{j:.2,dur:.2});ln([[x+w-2,y+2],[x+w*.62,y+h*.5],[x+w-2,y+h*.5]],{j:.2,dur:.2})}
  else if(q<.26){for(let k=1;k<5;k++)ln([[x+2,y+k*h*.1],[x+w-2,y+k*h*.1]],{j:.1,dur:.08})}
  else if(q<.5&&o.sill){wr(x-3,y+h+4,w+6,7,'#6b4636',.95);ln([[x-3,y+h+4],[x+w+3,y+h+4],[x+w+3,y+h+11],[x-3,y+h+11],[x-3,y+h+4]],{j:.2,sharp:1,dur:.2});for(let k=0;k<5;k++){const cx=x+1+k*(w-2)/4;el('circle',{cx,cy:y+h+1,r:3,fill:['#b5453f','#e9b6c0','#6f9b5a','#e8c466','#6f9b5a'][k],opacity:.95},WT);loop(cx,y+h+1,3,3,5)}}
  else if(q<.58){wr(x+3,y+h*.55,w-6,h*.4,'#9aa4ad',.95);sq(x+3,y+h*.55,w-6,h*.4,{dur:.2,j:.2});ln([[x+6,y+h*.68],[x+w-6,y+h*.68]],{j:.1,dur:.1});ln([[x+6,y+h*.78],[x+w-6,y+h*.78]],{j:.1,dur:.1})}
 }}
function door(cx,b,w=32,h=64){wr(cx-w/2+2,b-h+3,w,h,['#2b2b30','#2f5a46','#8e2f2a','#27405f','#4a3a2c'][Math.floor(rnd()*5)],.95);ln([[cx-w/2,b],[cx-w/2,b-h+14],[cx,b-h-2],[cx+w/2,b-h+14],[cx+w/2,b]],{j:.5,dur:.6});ln([[cx,b-h+4],[cx,b]],{j:.3,dur:.2});loop(cx+w/4,b-h*.45,2.8,2.8,5);ln([[cx-w/2+5,b-h*.2],[cx-w/2+5,b-h*.5],[cx-3,b-h*.5],[cx-3,b-h*.2],[cx-w/2+5,b-h*.2]],{j:.2,sharp:1,dur:.2});ln([[cx+3,b-h*.2],[cx+3,b-h*.5],[cx+w/2-5,b-h*.5],[cx+w/2-5,b-h*.2],[cx+3,b-h*.2]],{j:.2,sharp:1,dur:.2});ln([[cx-w/2+2,b-h+17],[cx+w/2-2,b-h+17]],{j:.15,dur:.15});ln([[cx-4,b-h*.62],[cx+4,b-h*.62]],{j:.1,dur:.06});loop(cx,b-h*.58,1.8,1.8,5);ln([[cx+w/2+5,b-h*.7],[cx+w/2+5,b-h*.58]],{j:.1,dur:.08});el('circle',{cx:cx+w/2+5,cy:b-h*.7-3,r:3.2,fill:'#f4e6ae',opacity:.9,class:'pulse'},WT);ln([[cx-w/2-1,b+2],[cx+w/2+1,b+2]],{j:.2,dur:.1});ln([[cx-w/2+2,b+5],[cx+w/2-2,b+5]],{j:.2,dur:.1})}
function steps(cx,n,w){for(let i=0;i<n;i++){const y=GY-i*5;ln([[cx-w/2-8+i*3,y],[cx+w/2+8-i*3,y]],{j:.3,dur:.2})}}
function cornice(x,w,y,br=true){ln([[x-8,y],[x+w+8,y-1]],{j:.6,dur:.4});ln([[x-8,y+8],[x+w+8,y+7]],{j:.6,dur:.4});if(br)for(let bx=x+2;bx<x+w;bx+=15)ln([[bx,y+8],[bx,y+15]],{j:.2,dur:.12});for(let bx=x;bx<x+w;bx+=8)ln([[bx,y+1],[bx,y+5]],{j:.1,dur:.06})}
function bricks(x,y,w,h,n){const rows=Math.floor(h/13);for(let r=0;r<rows;r++){if(rnd()<.18)continue;const yy=y+r*13+rnd()*3;const sx=x+6+rnd()*18,len=12+rnd()*22;ln([[sx,yy],[Math.min(sx+len,x+w-6),yy]],{j:.15,dur:.1});[.5].forEach(f=>ln([[sx+len*f,yy-6],[sx+len*f,yy]],{j:.1,dur:.05}));if(rnd()<.5){const s2=x+w*.5+rnd()*20,l2=10+rnd()*20;ln([[s2,yy+2],[Math.min(s2+l2,x+w-6),yy+2]],{j:.15,dur:.1})}}}
function body(x,w,top,col,roundTop=true){wr(x,top,w,GY-top,col,.96);const l1=(rnd()-.5)*4,l2=(rnd()-.5)*4;ln([[x,GY],[x+l1,(GY+top)/2],[x+l1*1.4,top],[x+w*.5,top-(roundTop?2:0)],[x+w+l2*1.4,top+1],[x+w+l2,(GY+top)/2],[x+w,GY]],{j:1.3,dur:1.6})}
// big yard trees peeking over the roofs
function yardTree(x,y,r){const keep=LT,gw=el('g',{class:'flora'},washes),gl=el('g',{class:'flora'},lines);LT=gl;
 [[0,0,r],[r*.7,r*.25,r*.7],[-r*.65,r*.3,r*.65]].forEach(([dx,dy,rr])=>el('circle',{cx:x+dx,cy:y+dy,r:rr,class:'canopy',opacity:.7},gw));
 {const arc=(cx,cy,rx,ry,a0,a1)=>{const p=[];for(let i=0;i<=8;i++){const a=a0+(a1-a0)*i/8;p.push([cx+Math.cos(a)*rx*(.94+rnd()*.12),cy+Math.sin(a)*ry*(.94+rnd()*.12)])}ln(p,{j:.8,step:999})};arc(x,y,r*1.05,r*.82,3.5,6.0);arc(x+r*.75,y+r*.25,r*.62,r*.5,4.2,6.1);arc(x-r*.7,y+r*.3,r*.55,r*.46,3.3,5.2)}LT=keep}
yardTree(862,GY-300,66);yardTree(1300,GY-300,60);yardTree(130,GY-330,52);
// 1 trinity: one narrow room per floor
{const x=85,w=95,top=GY-360;body(x,w,top,C.brick);cornice(x,w,top+8,false);bricks(x,top+30,w,300,14);
 [0,1,2].forEach(i=>win(x+w/2-12,top+36+i*94,24,44,{lintel:1,sill:1}));steps(x+w/2,2,30);door(x+w/2,GY-10,28,58)}
// 2 bay-front Victorian with bracketed cornice
{const x=180,w=130,top=GY-390;body(x,w,top,C.sage);cornice(x,w,top+8);
 const y1=top+104,y2=top+246;wr(x+10,y1+4,w-14,y2-y1,'#d3dcc9',.95);
 ln([[x+26,y1],[x+14,y1+14],[x+14,y2-14],[x+26,y2],[x+w-26,y2],[x+w-14,y2-14],[x+w-14,y1+14],[x+w-26,y1],[x+26,y1]],{j:.7,dur:.9,sharp:1});
 [x+30,x+w/2-9,x+w-48].forEach(wx=>win(wx,y1+22,18,y2-y1-40,{nomull:1}));
 win(x+22,top+38,24,46,{lintel:1});win(x+w-46,top+38,24,46,{lintel:1});
 win(x+20,top+280,26,42,{sill:1});steps(x+w-36,3,30);door(x+w-36,GY-15,30,58)}
// 3 mansard roof with dormers
{const x=310,w=125,top=GY-410;
 wr(x,top+90,w,GY-top-90,C.butter,.96);el('path',{d:`M${x-2} ${top+92}L${x+16} ${top}L${x+w-16} ${top}L${x+w+2} ${top+92}Z`,fill:C.slate,opacity:.95},WT);
 ln([[x-2,top+92],[x+16,top],[x+w-16,top],[x+w+2,top+92]],{j:.8,dur:.9,sharp:1});
 ln([[x,GY],[x,top+92]],{j:1.2,dur:1});ln([[x+w,GY],[x+w,top+92]],{j:1.2,dur:1});
 [x+22,x+w-48].forEach(dx=>{wr(dx+2,top+36,26,34,'#6f8296',.8);sq(dx,top+34,26,34,{dur:.4});ln([[dx-4,top+34],[dx+13,top+14],[dx+30,top+34]],{j:.5,dur:.4})});
 for(let k=0;k<5;k++)ln([[x+8,top+10+k*17],[x+w-8,top+10+k*17]],{j:.5,dur:.2});for(let k=0;k<5;k++)for(let c=0;c<6;c++)ln([[x+14+c*18+(k%2)*9,top+10+k*17],[x+14+c*18+(k%2)*9,top+27+k*17]],{j:.1,dur:.06});
 for(let k=x+18;k<x+w-14;k+=9)ln([[k,top-1],[k,top-8]],{j:.1,dur:.05});ln([[x+16,top-8],[x+w-16,top-8]],{j:.2,dur:.2});[x+16,x+w/2,x+w-16].forEach(k=>loop(k,top-12,2.5,3.5,5));
 cornice(x,w,top+94);[0,1].forEach(i=>[x+22,x+w-48].forEach(wx=>win(wx,top+128+i*84,26,48,{arch:i===0,lintel:i===1})));
 win(x+22,top+300,26,40,{sill:1});steps(x+w-40,3,30);door(x+w-40,GY-15,30,58)}
// 4 porch-front twin
{const x=755,w=140,top=GY-290;
 wr(x,top+70,w,GY-top-70,C.wood,.96);wr(x,top+3,w,64,C.slate,.0);
 ln([[x,GY],[x,top+70]],{j:1,dur:.8});ln([[x+w,GY],[x+w,top+70]],{j:1,dur:.8});
 el('path',{d:`M${x-8} ${top+72}L${x+w*.5} ${top-14}L${x+w+8} ${top+72}Z`,fill:C.slate,opacity:.9},WT);ln([[x-8,top+72],[x+w*.5,top-14],[x+w+8,top+72],[x-8,top+72]],{j:.9,dur:1.2,sharp:1});
 loop(x+w/2,top+36,11,11,6);for(let r=0;r<5;r++){const yy=top+14+r*9,half=(yy-(top-14))*(w/2+8)/86;for(let cx=x+w/2-half+7;cx<x+w/2+half-6;cx+=10){if(Math.abs(cx-(x+w/2))<16&&yy>top+20&&yy<top+54)continue;ln([[cx-5,yy],[cx,yy+4],[cx+5,yy]],{j:.1,dur:.04})}}win(x+24,top+96,24,38,{lintel:1});win(x+w-48,top+96,24,38,{lintel:1});
 wr(x+8,GY-100,w-2,10,'#8a7a5c',.9);ln([[x-4,GY-100],[x+w+4,GY-101]],{j:.5,dur:.4});
 [x+12,x+w/2,x+w-12].forEach(cx=>ln([[cx,GY-100],[cx,GY]],{j:.6,dur:.4}));
 ln([[x+12,GY-40],[x+w-12,GY-41]],{j:.4,dur:.4});for(let b=x+18;b<x+w-12;b+=12)ln([[b,GY-40],[b,GY-12]],{j:.2,dur:.1});
 win(x+26,GY-90+14,22,36,{});door(x+w-40,GY,28,56)}
// 5 Federal row with shutters and dormers
{const x=895,w=120,top=GY-380;
 wr(x,top+60,w,GY-top-60,'#9a4d3b',.96);el('path',{d:`M${x-4} ${top+62}L${x+10} ${top}L${x+w-10} ${top}L${x+w+4} ${top+62}Z`,fill:C.slate,opacity:.92},WT);
 ln([[x-4,top+62],[x+10,top],[x+w-10,top],[x+w+4,top+62]],{j:.7,dur:.8,sharp:1});
 ln([[x,GY],[x,top+62]],{j:1.2,dur:1});ln([[x+w,GY],[x+w,top+62]],{j:1.2,dur:1});
 [x+22,x+w-44].forEach(dx=>{wr(dx+2,top+28,22,28,'#6f8296',.8);sq(dx,top+26,22,28,{dur:.3});ln([[dx-3,top+26],[dx+11,top+10],[dx+25,top+26]],{j:.4,dur:.3})});
 ln([[x-4,top+64],[x+w+4,top+63]],{j:.5,dur:.4});bricks(x,top+70,w,290,30);
 [0,1].forEach(i=>[x+26,x+w-48].forEach(wx=>win(wx,top+90+i*86,22,44,{shut:1,sill:1})));
 win(x+22,top+268,22,40,{shut:1});steps(x+w-40,3,26);door(x+w-40,GY-15,26,56);ln([[x+w-56,GY-80],[x+w-24,GY-80]],{j:.4,dur:.2})}
// 6 brownstone with a tall stoop
{const x=1015,w=125,top=GY-400;body(x,w,top,C.brown);cornice(x,w,top+8);bricks(x,top+30,w,340,10);
 [0,1].forEach(i=>[x+22,x+w-48].forEach(wx=>win(wx,top+44+i*90,26,52,{lintel:1,sill:1})));
 const db=GY-96;[x+22].forEach(wx=>win(wx,db-70,26,58,{arch:1}));door(x+w-44,db,30,62);
 for(let i=0;i<6;i++){const y=GY-i*16;ln([[x+w-44-24-i*0,y],[x+w-44+24,y]],{j:.3,dur:.15});if(i)ln([[x+w-68,y],[x+w-68,y+16]],{j:.2,dur:.1})}
 ln([[x+w-70,GY],[x+w-70,db-24],[x+w-30,db-26]],{j:.4,dur:.5});for(let yy=GY-6;yy>db-22;yy-=7)ln([[x+w-73,yy],[x+w-67,yy]],{j:.1,dur:.05});ln([[x+w-66,db-18],[x+w-30,db-20]],{j:.2,dur:.1});
 win(x+18,GY-40,24,28,{});}
// 7 corner store with an awning
{const x=1140,w=150,top=GY-330;body(x,w,top,C.blue,false);cornice(x,w,top+8,false);
 [0,1].forEach(i=>[x+16,x+w/2-12,x+w-40].forEach(wx=>win(wx,top+40+i*74,24,40,{lintel:1})));
 const sy=GY-118;wr(x+10,sy+6,w-8,84,'#9db5c9',.55);sq(x+8,sy,w-8,84,{dur:.7});ln([[x+w/2,sy],[x+w/2,sy+84]],{j:.4,dur:.3});[32,60].forEach(o=>{ln([[x+14,sy+o],[x+w/2-6,sy+o]],{j:.3,dur:.15});ln([[x+w/2+6,sy+o],[x+w-14,sy+o]],{j:.3,dur:.15})});
 wr(x+8,sy-26,w+4,26,'#3f6b52',.95);ln([[x+4,sy-26],[x+w+8,sy-26],[x+w+14,sy+2],[x-2,sy+2],[x+4,sy-26]],{j:.6,sharp:1,dur:.7});
 for(let k=0;k<=8;k++)ln([[x+k*(w+8)/8,sy-26],[x+k*(w+8)/8-2,sy+2]],{j:.3,dur:.1});
 wr(x+16,top+176,w-26,16,'#efe6cf',.95);sq(x+16,top+176,w-26,16,{dur:.4});door(x+w-24,GY,24,52)}
function chimney(x,top){wr(x,top-24,14,30,'#8f4a38',.95);ln([[x,top+4],[x,top-24],[x+14,top-24],[x+14,top+2]],{j:.3,sharp:1,dur:.3});ln([[x-2,top-26],[x+16,top-26]],{j:.2,dur:.15});ln([[x+3,top-24],[x+3,top-12]],{j:.1,dur:.08})}
chimney(145,GY-360);chimney(905,GY-380);chimney(1100,GY-400);chimney(795,GY-296);
// roof furniture
{const aY=GY-392;ln([[252,aY],[252,aY-44]],{j:.2,dur:.3});[[-16,-14],[-12,-22],[-8,-30],[-5,-38]].forEach(([w2,dy])=>ln([[252+w2,aY+dy],[252-w2+0,aY+dy]],{j:.1,dur:.08}));ln([[252,aY],[236,aY+6],[268,aY+6]],{j:.1,dur:.1});
 loop(1118,GY-412,9,7,7);ln([[1118,GY-405],[1126,GY-396]],{j:.2,dur:.12});ln([[1110,GY-408],[1126,GY-416]],{j:.1,dur:.08});
 const tx=1200,ty=GY-332;wr(tx,ty-34,28,30,'#9a7a56',.95);sq(tx,ty-34,28,30,{dur:.3,j:.3});ln([[tx-2,ty-34],[tx+14,ty-48],[tx+30,ty-34]],{j:.2,dur:.2});[0,1,2,3].forEach(k=>ln([[tx+k*8+2,ty-34],[tx+k*8+2,ty-4]],{j:.1,dur:.05}));[tx+3,tx+25].forEach(lx=>ln([[lx,ty-4],[lx,ty+4]],{j:.2,dur:.1}));
 ln([[990,GY-300],[990,GY-318],[1010,GY-318],[1010,GY-300]],{j:.1,sharp:1,dur:.15});
 [0,1,2].forEach(k=>ln([[320+k*30,GY-412],[320+k*30,GY-420]],{j:.1,dur:.04}))}
// fire escape on the corner shop
{const fx=1148,fw=134,top=GY-330;[top+86,top+160].forEach((fy,i)=>{wr(fx,fy,fw,6,'#4f5a68',.55);ln([[fx,fy],[fx+fw,fy]],{j:.2,dur:.3});ln([[fx,fy+6],[fx+fw,fy+6]],{j:.2,dur:.3});ln([[fx,fy-24],[fx+fw,fy-24]],{j:.2,dur:.3});for(let k=fx;k<=fx+fw;k+=9)ln([[k,fy-24],[k,fy]],{j:.1,dur:.03});
  if(i===0){for(let s=0;s<8;s++)ln([[fx+fw-34+s*4,fy+6+s*9],[fx+fw-20+s*4,fy+6+s*9]],{j:.1,dur:.05});ln([[fx+fw-36,fy+6],[fx+fw-4,fy+78]],{j:.2,dur:.2});ln([[fx+fw-22,fy+6],[fx+fw+8,fy+78]],{j:.2,dur:.2})}})}
// pots, bike, cobbles, weeds
[107,248,369,829,949,1240].forEach(px=>{wr(px-6,GY-11,12,11,'#a65a45',.95);ln([[px-6,GY-11],[px+6,GY-11],[px+4,GY],[px-4,GY],[px-6,GY-11]],{j:.15,sharp:1,dur:.2});[[-4,-18],[0,-23],[4,-17]].forEach(([dx,dy])=>{ln([[px,GY-11],[px+dx,GY+dy]],{j:.2,dur:.1});el('ellipse',{cx:px+dx,cy:GY+dy,rx:4,ry:2.6,fill:'#6f9b5a',opacity:.95},WT)})});
{const by=GY-10;loop(326,by,10,10,8);loop(354,by,10,10,8);ln([[326,by],[338,by-16],[351,by-16],[354,by],[341,by],[338,by-16]],{j:.2,dur:.3});ln([[348,by-16],[351,by-23],[357,by-24]],{j:.2,dur:.15});ln([[336,by-18],[341,by-19]],{j:.1,dur:.08})}
for(let px=60;px<1280;px+=64){if(hsh(px,1)<.5)continue;[-3,0,3].forEach(d=>ln([[px+d,GY+22],[px+d*1.6,GY+15]],{j:.1,dur:.05}))}
// the cutaway house: four floors, four sections
const x0=435,x1=755,fh=112,roof=GY-4*fh,rooms=[
 {id:'work',c:'#e6d9b8',y:roof},{id:'music',c:'#d6aa8a',y:roof+fh},{id:'writing',c:'#b9c7b0',y:roof+2*fh},{id:'contact',c:'#d8c2bd',y:roof+3*fh}];
rooms.forEach(r=>wr(x0,r.y,x1-x0,fh,r.c,.97));
ln([[x0,GY],[x0-3,GY-250],[x0+1,roof],[x0+150,roof-3],[x1+1,roof],[x1+4,GY-250],[x1,GY]],{j:1.8,dur:2});
ln([[x0-14,roof],[x1+14,roof-2]],{j:1.2});ln([[x0-8,roof-12],[x1+8,roof-13]],{j:1.2});
[1,2,3].forEach(i=>ln([[x0,roof+i*fh],[x1,roof+i*fh-2]],{j:1.2}));
[0,1,2,3].forEach(i=>{const fy=roof+(i+1)*fh;ln([[x0+3,fy-7],[x1-3,fy-8]],{j:.3,dur:.4});for(let bx=x0+16;bx<x1-20;bx+=38)ln([[bx,fy-3],[bx+14,fy-3]],{j:.2,dur:.08});for(let k=0;k<14;k++)el('circle',{cx:x0+14+rnd()*(x1-x0-28),cy:roof+i*fh+30+rnd()*(fh-50),r:1.1,class:'fill-ink',opacity:.25},LT)});
// work: desk, laptop, window, lamp
{const y=roof;
 txt(x0+14,y+26,'work');
 ln([[470,y+84],[640,y+83]],{j:1});ln([[480,y+84],[479,y+112]],{j:.8});ln([[630,y+84],[631,y+112]],{j:.8});
 wr(498,y+34,70,46,'#cfe0f3',.95);ln([[494,y+82],[498,y+32],[570,y+31],[574,y+82],[494,y+82]],{j:.8,sharp:1,dur:.7});ln([[484,y+84],[586,y+83]],{j:.8});
 txt(505,y+60,'> ',15,'mono');txt(522,y+60,'_',15,'mono blink');ln([[505,y+68],[540,y+68]],{j:.5,dur:.3});
 loop(616,y+74,8,9,6);ln([[612,y+62],[615,y+56],[612,y+50]],{j:.4,dur:.2});ln([[620,y+62],[623,y+55],[620,y+49]],{j:.4,dur:.2});[['#e8d48a',452,y+38],['#e4c7ad',468,y+46],['#b9cfe9',453,y+56]].forEach(([c,nx,ny])=>{wr(nx,ny,14,14,c,.95);sq(nx,ny,14,14,{dur:.2,j:.3})});
 wr(668,y+26,56,58,'#b9cfe9',.95);sq(668,y+26,56,58,{dur:.6});ln([[696,y+26],[696,y+84]],{j:.5,dur:.3});ln([[668,y+55],[724,y+55]],{j:.5,dur:.3});ln([[668,y+26],[677,y+44],[668,y+62]],{j:.3,dur:.2});ln([[724,y+26],[715,y+44],[724,y+62]],{j:.3,dur:.2});
 ln([[600,y],[601,y+18]],{j:.5,dur:.3});ln([[588,y+18],[614,y+18],[610,y+30],[592,y+30],[588,y+18]],{j:.6,sharp:1,dur:.4})}
// music: Jazzmaster on the wall, amp, pedal
{const y=roof+fh;
 txt(x0+14,y+26,'music');
 wr(448,y+56,96,56,'#2f2f3b',.92);wr(454,y+72,84,34,'#d9c9a0',.9);sq(448,y+56,96,56,{dur:.8});ln([[460,y+84],[532,y+83]],{j:.5,dur:.3});ln([[460,y+93],[532,y+92]],{j:.5,dur:.3});
 [462,484,506,528].forEach(x=>loop(x,y+66,4,4,5));
 wr(578,y+98,64,14,'#d38a5c',.95);sq(578,y+98,64,14,{dur:.4});[592,610,628].forEach(x=>loop(x,y+105,3,3,5));
 const ang=-1.5,ox=726,oy=y+50,s=.74,P=pts=>xf(pts,ox,oy,s,ang),path=pts=>'M'+pts.map(p=>p[0].toFixed(1)+' '+p[1].toFixed(1)).join(' L')+'Z';
 const body=P([[0,0],[20,-3],[32,-15],[38,-34],[35,-50],[28,-58],[24,-66],[30,-78],[32,-92],[24,-100],[12,-103],[6,-100],[-6,-100],[-14,-108],[-23,-113],[-32,-105],[-34,-88],[-30,-72],[-29,-58],[-40,-44],[-43,-24],[-35,-8],[-18,-1],[0,0]]);
 el('path',{d:path(body),fill:'#e6cc9c',opacity:.97},WT);
 const pg=P([[-1,-10],[18,-14],[29,-32],[26,-48],[19,-58],[24,-70],[28,-86],[20,-95],[8,-97],[-8,-97],[-16,-102],[-24,-96],[-26,-82],[-22,-70],[-24,-58],[-33,-46],[-35,-26],[-26,-13]]);
 el('path',{d:path(pg),fill:'#6a3a1f',opacity:.88},WT);
 el('path',{d:path(P([[-5,-103],[5,-103],[5,-200],[-5,-200]])),fill:'#7a5740',opacity:.95},WT);
 const hs=P([[-5,-200],[-9,-214],[-8,-236],[0,-243],[8,-238],[8,-214],[5,-200]]);el('path',{d:path(hs),fill:'#e6cc9c',opacity:.97},WT);
 [[[-12,-90],[14,-90],[14,-81],[-12,-81]],[[-12,-68],[14,-68],[14,-59],[-12,-59]]].forEach(q=>el('path',{d:path(P(q)),fill:'#f1ead6',opacity:.95},WT));
 el('path',{d:path(P([[-11,-26],[11,-26],[11,-10],[-11,-10]])),fill:'#d9dde2',opacity:.95},WT);
 ln(body,{j:.6,step:30,dur:1.4});ln(pg.concat([pg[0]]),{j:.4,step:30,dur:.8});
 ln(P([[-5,-103],[-5,-200]]),{j:.3,step:200});ln(P([[5,-103],[5,-200]]),{j:.3,step:200});
 for(let k=0;k<8;k++)ln(P([[-5,-118-k*10.5],[5,-118-k*10.5]]),{j:.1,dur:.06});
 ln(hs.concat([hs[0]]),{j:.3,step:30,dur:.6});
 for(let k=0;k<6;k++){const q=P([[-8,-212-k*4.6]])[0];el('circle',{cx:q[0],cy:q[1],r:1.6,class:'fill-ink'},LT)}
 [[[-12,-90],[14,-90],[14,-81],[-12,-81],[-12,-90]],[[-12,-68],[14,-68],[14,-59],[-12,-59],[-12,-68]],[[-11,-26],[11,-26],[11,-10],[-11,-10],[-11,-26]],[[-24,-92],[-14,-92],[-14,-76],[-24,-76],[-24,-92]]].forEach(q=>ln(P(q),{j:.2,sharp:1,dur:.3}));
 ln(P([[-14,-36],[14,-35]]),{j:.2,dur:.2});ln(P([[24,-84],[30,-84]]),{j:.2,dur:.15});
 [[21,-22],[12,-16]].forEach(([kx,ky])=>{const q=P([[kx,ky]])[0];loop(q[0],q[1],3,3,5)})}
{const sy=roof+fh;ln([[440,sy+9],[590,sy+23],[748,sy+9]],{j:.4,step:100});for(let k=0;k<7;k++){const bx=452+k*46,by=sy+9+14*Math.sin(Math.PI*(bx-440)/308);el('circle',{cx:bx,cy:by+4,r:3.6,fill:'#f0dfaa',opacity:.95,class:k%2?'pulse':''},WT)}}
// writing: bookshelf, desk, notebook, plant
{const y=roof+2*fh;
 txt(x0+14,y+26,'writing');
 ln([[445,y+68],[535,y+67]],{j:.8});ln([[445,y+104],[535,y+103]],{j:.8});
 [[450,24,'#a65a45'],[476,18,'#d9c9a0'],[496,26,'#4f6f5a'],[524,10,'#7f6a8a']].forEach(([bx,bh,bc])=>{wr(bx,y+68-bh*1.1,13,bh*1.1,bc,.95);sq(bx,y+68-bh*1.1,13,bh*1.1,{dur:.3,j:.5})});
 [[450,32,'#4f6f5a'],[471,24,'#a65a45'],[490,30,'#efe7d2'],[512,22,'#c4d6ea']].forEach(([bx,bh,bc])=>{wr(bx,y+104-bh,15,bh,bc,.95);sq(bx,y+104-bh,15,bh,{dur:.3,j:.5})});
 ln([[580,y+82],[720,y+81]],{j:1});ln([[590,y+82],[589,y+112]],{j:.8});ln([[710,y+82],[711,y+112]],{j:.8});
 wr(608,y+62,60,18,'#fff7e0',.97);ln([[606,y+82],[616,y+60],[672,y+60],[662,y+82]],{j:.6,sharp:1,dur:.6});ln([[640,y+60],[636,y+82]],{j:.4,dur:.3});ln([[618,y+68],[632,y+67]],{j:.4,dur:.3});ln([[646,y+68],[660,y+67]],{j:.4,dur:.3});
 ln([[690,y+78],[708,y+60]],{j:.5,dur:.3});
 wr(730,y+92,22,20,'#b0644b',.95);sq(730,y+92,22,20,{dur:.3,j:.4});[[-1,-26,-22],[10,-30,10],[20,-22,40]].forEach(([dx,dy,r])=>{ln([[741,y+92],[741+dx,y+92+dy]],{j:.3,dur:.2});el('ellipse',{cx:741+dx,cy:y+92+dy,rx:8,ry:4,fill:'#6f9b5a',opacity:.95,transform:`rotate(${r} ${741+dx} ${y+92+dy})`},WT)});wr(622,y+16,46,32,'#eae2c9',.95);sq(622,y+16,46,32,{dur:.4,j:.5});ln([[626,y+44],[638,y+30],[646,y+38],[656,y+26],[664,y+44]],{j:.4,dur:.3})
}
// contact: front door, mailbox, a sunflower in a pot
{const y=roof+3*fh;
 txt(x0+14,y+26,'contact');
 ln([[575,GY],[575,GY-72],[595,GY-96],[615,GY-72],[615,GY]],{j:1,dur:.9});wr(575,GY-96,40,96,'#8a4a2f',.95);ln([[575,GY],[575,GY-72],[595,GY-96],[615,GY-72],[615,GY]],{j:.6,dur:.6});loop(608,GY-40,3.5,3.5,5);ln([[582,GY-50],[582,GY-80],[594,GY-80],[594,GY-50],[582,GY-50]],{j:.2,sharp:1,dur:.2});ln([[598,GY-50],[598,GY-80],[608,GY-80],[608,GY-50],[598,GY-50]],{j:.2,sharp:1,dur:.2});ln([[582,GY-10],[582,GY-44],[608,GY-44],[608,GY-10],[582,GY-10]],{j:.2,sharp:1,dur:.2});ln([[583,GY-62],[607,GY-62]],{j:.4,dur:.3});
 wr(470,y+48,44,32,'#e8e1cc',.97);sq(470,y+48,44,32,{dur:.5});ln([[470,y+48],[492,y+66],[514,y+48]],{j:.5,dur:.3});ln([[492,y+80],[492,y+112]],{j:.6,dur:.3});
 ln([[560,GY+4],[630,GY+3]],{j:.6,dur:.3});ln([[552,GY+14],[638,GY+13]],{j:.6,dur:.3});
 wr(684,y+84,34,28,'#a65a45',.97);sq(684,y+84,34,28,{dur:.4});ln([[701,y+84],[702,y+44]],{j:.6,dur:.3});wr(688,y+22,28,28,'#e8c466',.97);loop(702,y+36,13,13,6);
 for(let k=0;k<8;k++){const a=k/8*6.283;ln([[702+Math.cos(a)*15,y+36+Math.sin(a)*15],[702+Math.cos(a)*23,y+36+Math.sin(a)*23]],{j:.5,dur:.3})}}
for(let bx=x0-6;bx<x1+8;bx+=14)ln([[bx,roof-12],[bx,roof-17]],{j:.1,dur:.04});
// work details
{const y=roof;ln([[560,y+84],[552,y+96],[548,y+112]],{j:.4,dur:.3});ln([[570,y+84],[576,y+100],[582,y+112]],{j:.4,dur:.3});
 loop(645,y+40,10,10,8);ln([[645,y+40],[645,y+34]],{j:.1,dur:.06});ln([[645,y+40],[650,y+42]],{j:.1,dur:.06});
 wr(588,y+72,18,11,'#fff7e0',.95);sq(588,y+72,18,11,{dur:.2,j:.2});ln([[591,y+76],[603,y+76]],{j:.1,dur:.05});
 }
// music details
{const y=roof+fh;[[548,'#2b2b30'],[556,'#8e2f2a'],[564,'#e8c466']].forEach(([vx,c],i)=>{wr(vx,y+66-i,9,46+i,c,.95);sq(vx,y+66-i,9,46+i,{dur:.2,j:.2})});}
// writing details
{const y=roof+2*fh;wr(548,y+30,26,34,'#fffaf0',.97);sq(548,y+30,26,34,{dur:.3,j:.3});for(let k=0;k<6;k++)ln([[552,y+36+k*5],[570-(k===5?8:0),y+36+k*5]],{j:.1,dur:.05});loop(561,y+28,2,2,5);
 ln([[560,y+112],[640,y+111]],{j:.4,dur:.3});ln([[570,y+108],[630,y+107]],{j:.3,dur:.2});
 wr(686,y+66,14,16,'#d9c9a0',.95);sq(686,y+66,14,16,{dur:.2,j:.2});ln([[690,y+66],[690,y+60],[696,y+60],[696,y+66]],{j:.1,dur:.08});
 [0,1,2].forEach(k=>ln([[448+k*34,y+14],[470+k*34,y+14]],{j:.2,dur:.1}))}
// contact details
{const y=roof+3*fh;el('circle',{cx:634,cy:GY-72,r:5,fill:'#f4e6ae',opacity:.9,class:'pulse'},WT);ln([[629,GY-72],[639,GY-72]],{j:.1,dur:.06});ln([[520,GY-3],[546,GY-3]],{j:.2,dur:.1})}
// street, trees
ln([[0,GY],[700,GY+3],[1320,GY-1]],{step:200});ln([[40,GY+24],[700,GY+22],[1280,GY+25]],{step:200});
for(let px=40;px<1290;px+=64)ln([[px,GY+3],[px+1,GY+22]],{j:.4,dur:.12});loop(660,GY+14,15,5,8);ln([[648,GY+14],[672,GY+14]],{j:.3,dur:.1});ln([[1190,GY+6],[1198,GY+14],[1194,GY+21]],{j:.3,dur:.12});

wr(894,GY-24,12,24,'#a63a32',.95);ln([[893,GY],[894,GY-16],[892,GY-19],[894,GY-24],[900,GY-29],[906,GY-24],[908,GY-19],[906,GY-16],[907,GY]],{j:.2,dur:.4});ln([[891,GY-14],[909,GY-14]],{j:.1,dur:.1});
ln([[1338,GY],[1337,GY-185]],{j:.4,step:200});ln([[1337,GY-185],[1330,GY-196],[1312,GY-194]],{j:.3,dur:.3});el('circle',{cx:1308,cy:GY-188,r:10,fill:'#f4e6ae',opacity:.9,class:'pulse'},WT);loop(1310,GY-192,6,4,5);
const washes2=el('g',{filter:'url(#wash)'},svg),lines2=el('g',{filter:'url(#boil)'},svg);
const bump=(cx,cy,rx,ry,n=15)=>{const p=[];for(let k=0;k<n;k++){const a=k/n*6.283,m=1+(k%2?.08:-.05)+(rnd()-.5)*.05;p.push([cx+Math.cos(a)*rx*m,cy+Math.sin(a)*ry*m])}p.push(p[0]);return p};
function tree(x,s,kind){const keep=[LT,WT],gl=el('g',{class:'sway'},lines2),gw=el('g',{class:'sway'},washes2);LT=gl;WT=gw;
 ln([[x-20*s,GY+8],[x+20*s,GY+8]],{j:.4,dur:.3});ln([[x-14*s,GY+14],[x+14*s,GY+14]],{j:.4,dur:.3});for(let k=-3;k<=3;k++)ln([[x+k*6*s,GY+10],[x+k*6*s,GY-12*s]],{j:.1,dur:.06});ln([[x-19*s,GY-12*s],[x+19*s,GY-12*s]],{j:.1,dur:.1});[-3,3].forEach(k=>loop(x+k*6*s,GY-14*s,1.6,1.6,5));
 const plane=kind==='plane',cy=GY-(plane?190:200)*s,fl=el('g',{class:'flora'},gw);
 (plane?[[0,0,46],[26,10,32],[-26,14,30],[0,-24,28]]:[[0,-6,34],[0,-36,30],[16,14,26],[-16,16,24]]).forEach(([dx,dy,r])=>el('circle',{cx:x+dx*s,cy:cy+dy*s,r:r*s,class:'canopy',opacity:.97},fl));
 el('path',{d:`M${x-8*s} ${GY+8}L${x-6*s} ${GY-70*s}L${x-5*s} ${GY-126*s}L${x+5*s} ${GY-126*s}L${x+6*s} ${GY-70*s}L${x+8*s} ${GY+8}Z`,fill:plane?'#bdb7a2':'#8d7a67',opacity:.98},gw);
 ln([[x-8*s,GY+8],[x-6*s,GY-70*s],[x-5*s,GY-126*s]],{j:.8,step:200});ln([[x+8*s,GY+8],[x+6*s,GY-70*s],[x+5*s,GY-126*s]],{j:.8,step:200});
 if(plane)[[-1,-30],[2,-52],[-2,-76],[1,-98],[0,-14]].forEach(([dx,dy])=>el('ellipse',{cx:x+dx*s,cy:GY+dy*s,rx:3.4*s,ry:5.6*s,fill:'#cfcdb8',opacity:.9},gw));
 ln([[x,GY-112*s],[x-28*s,GY-150*s]],{j:.6});ln([[x,GY-118*s],[x+28*s,GY-158*s]],{j:.6});ln([[x+1,GY-122*s],[x,GY-165*s]],{j:.6});[[-28,150,-38,168],[-28,150,-22,172],[28,158,40,176],[28,158,20,178],[0,165,-8,184],[0,165,9,186]].forEach(([a,b,c,d])=>ln([[x+a*s,GY-b*s],[x+c*s,GY-d*s]],{j:.3,dur:.12}));if(!plane)for(let k=0;k<8;k++){const bx=x+(rnd()*8-4)*s;ln([[bx,GY-10*s-k*14*s],[bx+rnd()*2,GY-10*s-k*14*s-9*s]],{j:.2,dur:.08})}
 const lf=el('g',{class:'flora'},gl);LT=lf;
 ln(plane?bump(x,cy,54*s,42*s):bump(x,cy-8*s,38*s,54*s),{j:.6,step:999});
 for(let i=0;i<42;i++){const a=rnd()*6.283,d=Math.sqrt(rnd())*(plane?40:30),px=x+Math.cos(a)*d*s,py=cy+Math.sin(a)*d*s*(plane?.75:1.5);ln(plane?[[px-3,py],[px,py+3.5],[px+3,py]]:[[px-4,py+2],[px,py-2],[px+4,py+2]],{j:.2,dur:.1})}
 if(plane)[[-32,34],[-4,40],[30,34]].forEach(([dx,dy])=>{ln([[x+dx*s,cy+dy*s-6*s],[x+dx*s,cy+(dy+10)*s]],{j:.2,dur:.1});el('circle',{cx:x+dx*s,cy:cy+(dy+14)*s,r:4*s,fill:'#8a7a5c',opacity:.95},gw);loop(x+dx*s,cy+(dy+14)*s,4*s,4*s,5)});
 LT=keep[0];WT=keep[1];return{x,s,cy}}
const T1=tree(183,1.4,'plane'),T2=tree(1015,1.4,'ginkgo');
const sil=(pts,fill,cls)=>el('path',{d:cr(pts,true),...(fill?{fill,opacity:.97}:{class:'fill-ink'}),...(cls?{class:cls}:{})},LT);
function placed(x,y,k,d,cls,fn){const tr=`translate(${x} ${y}) scale(${k*d} ${k})`,keep=LT,o=el('g',{transform:tr},LT);LT=el('g',{class:cls||'',style:`animation-delay:${(rnd()*2).toFixed(1)}s`},o);fn();LT=keep}
function pigeon(x,y,d=1){placed(x,y,1.1,d,'bob',()=>{sil([[-18,-9],[-8,-4],[2,-2],[9,-6],[11,-13],[14,-19],[10,-22],[6,-19],[2,-15],[-6,-16],[-13,-14]]);
 ln([[-2,-3],[-2,0]],{j:.1,dur:.08});ln([[4,-3],[4,0]],{j:.1,dur:.08})})}
pigeon(1052,GY-400);pigeon(1076,GY-400,-1);pigeon(368,GY-410);pigeon(228,GY-390,-1);
const kk=[LT,WT];LT=lines2;WT=washes2;
function squirrel(x,y){placed(x,y,1.5,1,'',()=>{sil([[2,0],[11,0],[13,-8],[11,-16],[13,-22],[12,-27],[15,-30],[12,-33],[8,-31],[6,-34],[4,-30],[2,-24],[-1,-14],[0,-6]]);sil([[-3,-2],[-14,-6],[-20,-18],[-18,-32],[-9,-42],[0,-40],[-4,-34],[-10,-28],[-11,-18],[-7,-10],[0,-9]],null,'fill-ink flick')})}

function cardinal(x,y){placed(x,y,1.5,1,'bob',()=>{sil([[-18,7],[-9,-1],[-4,-6],[2,-8],[4,-14],[3,-19],[7,-14],[10,-10],[7,-3],[0,2],[-8,3]],'#b5453f');sil([[8,-11],[13,-9],[8,-7]],'#d99a58')})}
cardinal(T2.x-28*T2.s,GY-165*T2.s);
LT=kk[0];WT=kk[1];
function cat(x,y){placed(x,y,1.05,1,'bob',()=>{sil([[-10,0],[-14,-14],[-9,-26],[-12,-34],[-8,-40],[-7,-49],[-2,-43],[3,-43],[8,-49],[9,-40],[12,-34],[8,-26],[14,-14],[10,0]]);ln([[10,-3],[24,-2],[28,-12],[22,-18]],{j:.3,dur:.3})})}
cat(1205,GY);
[[330,222],[356,208],[386,226],[1090,224],[1116,210]].forEach(([bx,by])=>ln([[bx-6,by-3],[bx,by],[bx+6,by-3]],{j:.3,dur:.2}));
// each floor links to its section
rooms.forEach(r=>{const a=el('a',{href:'#'+r.id,'aria-label':r.id},svg);el('rect',{x:x0,y:r.y,width:x1-x0,height:fh,class:'hit'},a)});


// hand-drawn "line boil"
if(!matchMedia('(prefers-reduced-motion:reduce)').matches){const t=document.getElementById('bt');let i=0;setInterval(()=>t.setAttribute('seed',[1,5,9][i++%3]),260)}
// mood follows the section
(function(){const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting)document.documentElement.dataset.s=e.target.dataset.s}),{rootMargin:'-45% 0px -45% 0px'});document.querySelectorAll('[data-s]').forEach(s=>s!==document.documentElement&&io.observe(s))})();

// phone: zoom the drawing in on the cutaway house
{const mq=matchMedia('(max-width:760px)'),vb=()=>svg.setAttribute('viewBox',mq.matches?'408 176 404 548':'0 130 1340 620');mq.addEventListener('change',vb);vb()}
