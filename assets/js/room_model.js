/* rooms rebuilt in Blender (blender/room.sh): film effects, mouse depth, and a very faint breathing of their lamps */
(()=>{
/* pivot: nearness (1.5 m / distance) that holds still; lamps: [x, y, radius] on the picture, 0..1 */
/* bulb: a lamp that flickers now and then. letter: frames packed by blender/letter_post.py and where they sit */
const ROOMS={contact:{pivot:.35,shift:.027,lamp:[.627,.028,.05],bulb:[.245,.24,.34],
  letter:{src:'/assets/rooms/contact_letter.jpg?v=1',rect:[1236/2880,828/1620,1736/2880,1548/1620],cols:8,rows:5,count:33}}};
ROOMS.work={pivot:.34,shift:.03,lamp:[.29,.375,.09],
  steam:[.343,.506,.14,.012],                      /* x, rim y, height, half-width */
  cursor:[.5556,.3781,.5563,.3857]};
ROOMS.about={pivot:.33,shift:.028,lamp:[.355,.23,.12],breathe:[.306,.628,.042],   /* the cat's back: centre and reach */
  record:[.8217,.4933,.0120,.0025]};               /* the label: centre, half-width, half-height (printed by about.py) */
const params=new URLSearchParams(location.search);
const vs='attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
const fs=`precision highp float;
uniform sampler2D img,depth,sheet;uniform vec2 look,res,grid;uniform float t,move,pivot,shift,flick,frame_,fade;uniform vec3 lamp,bulb;uniform vec4 rect,steam,cursor,record;uniform vec3 breathe;
const vec2 S=vec2(2880.,1620.);
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
vec3 tex(vec2 u){return texture2D(img,clamp(u,0.,1.)).rgb;}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float near(vec2 u,vec3 l){vec2 d=(u-l.xy)*vec2(S.x/S.y,1.);return exp(-dot(d,d)/(l.z*l.z));}
void main(){
  vec2 sc=vec2(gl_FragCoord.x,res.y-gl_FragCoord.y)/res;
  float ca=res.x/res.y, ia=S.x/S.y;
  vec2 fit=ca>ia?vec2(1.,ia/ca):vec2(ca/ia,1.);
  vec2 c=sc-.5;
  float r2=dot(c*vec2(ia,1.),c*vec2(ia,1.));
  c*=1.+.022*(r2-.5);
  vec2 u0=.5+c*fit/1.035, u=u0;
  vec2 k=look*vec2(shift,shift*ia*.6);
  for(int i=0;i<3;i++) u=u0+k*(texture2D(depth,clamp(u,0.,1.)).r-pivot);
  if(record.z>0.){                               // the record turns at 33 rpm
    vec2 p=(u-record.xy)/record.zw;
    if(dot(p,p)<1.){float a=move*t*3.49;u=record.xy+mat2(cos(a),sin(a),-sin(a),cos(a))*p*record.zw;}
  }
  if(breathe.z>0.){                              // asleep: her back rises and falls, about once in four seconds
    u.y+=move*.0017*near(u,breathe)*(.5+.5*sin(t*1.55));
  }
  vec2 px=1./S;
  float soft=smoothstep(.3,.95,r2)*2.;
  vec3 col=vec3(0.);
  for(int i=0;i<8;i++){
    float a=float(i)*.785398;vec2 o=vec2(cos(a),sin(a))*px*soft*(mod(float(i),2.)+1.);
    col+=tex(u+o);
  }
  col/=8.;
  if(fade>0.){                                   // add only what the letter changes: it, its shadow, the flap
    vec2 q=(u-rect.xy)/(rect.zw-rect.xy);
    if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){
      vec2 m=clamp(q,vec2(.002),vec2(.998)), tile=vec2(mod(frame_,grid.x),floor(frame_/grid.x));
      vec3 d=texture2D(sheet,(tile+m)/grid).rgb-texture2D(sheet,m/grid).rgb;
      float edge=smoothstep(0.,.04,min(min(q.x,1.-q.x),min(q.y,1.-q.y)));
      col+=d*smoothstep(.012,.035,max(abs(d.r),max(abs(d.g),abs(d.b))))*edge*fade;
    }
  }
  float breath=move*(.6*sin(t*1.3)+.4*sin(t*2.9+1.7));
  col*=1.+.02*breath*near(u,lamp);
  if(steam.z>0.){                                    // coffee steam: two slow curls, thinning as they climb
    float up=(steam.y-u.y)/steam.z;
    if(up>0.&&up<1.){
      float T=move*t;
      float x=(u.x-steam.x)/(steam.w*(.55+up*1.3));
      x+=(vn(vec2(up*3.2-T*.55,2.))-.5)*2.4*up;
      float wisp=vn(vec2(x*1.7+3.,up*5.-T*1.1))*.65+vn(vec2(x*4.,up*11.-T*1.9))*.35;
      float a=exp(-x*x*2.2)*smoothstep(.0,.05,up)*(1.-smoothstep(.45,1.,up))*mix(1.,smoothstep(.18,.68,wisp),smoothstep(.05,.4,up));
      col=mix(col,vec3(.93,.88,.8),a*.62);
    }
  }
  if(u.x>cursor.x&&u.x<cursor.z&&u.y>cursor.y&&u.y<cursor.w&&(move<.5||fract(t*.9)<.55)) col=mix(col,vec3(.72,.76,.8),.85);
  col*=1.-flick*(near(u,bulb)*vec3(1.,1.08,1.2)+.18);          // the sconce dips, and the room with it
  col*=1.-.2*smoothstep(.2,1.05,r2);
  float tick=move>.5?floor(t*24.):1.;
  vec2 g=floor(gl_FragCoord.xy/1.6);
  float n=h(g+tick*17.13)+h(g*1.37+tick*5.71)-1.;
  col+=n*.012*(1.-.6*dot(col,vec3(.299,.587,.114)));
  gl_FragColor=vec4(col,1.);
}`;
const still=matchMedia('(prefers-reduced-motion: reduce)');
for(const [name,cfg] of Object.entries(ROOMS)){
  const room=document.querySelector(`.room[data-r=${name}]`), stage=room.querySelector('.stage');
  const canvas=document.createElement('canvas');
  canvas.style.cssText='position:absolute;inset:0;width:100%;height:100%';
  const gl=canvas.getContext('webgl',{preserveDrawingBuffer:true});
  if(!gl) continue;                                    /* the plain picture underneath stays */
  const prog=gl.createProgram();
  let ok=true;
  for(const [type,src] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){
    const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);
    if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)){console.error(gl.getShaderInfoLog(s));ok=false;break}
    gl.attachShader(prog,s);
  }
  if(!ok) continue;
  gl.linkProgram(prog);gl.useProgram(prog);
  gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
  const U=n=>gl.getUniformLocation(prog,n);
  const load=(src,unit,u)=>new Promise(done=>{const img=new Image();img.onload=()=>{
    gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
    for(const [k,v] of [[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR]])gl.texParameteri(gl.TEXTURE_2D,k,v);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,img);
    gl.uniform1i(U(u),unit);done();
  };img.src=src});
  /* an uneasy old bulb: a constant hair of shimmer, and every few seconds a quick stumble or two */
  let next=2500, dips=[];
  const flicker=ms=>{
    if(still.matches) return 0;
    if(ms>next){
      dips=[[ms,70,.07+Math.random()*.05]];
      if(Math.random()<.6) dips.push([ms+130+Math.random()*90,50,.05+Math.random()*.04]);
      next=ms+3500+Math.random()*6000;
    }
    let f=.006*Math.sin(ms/47)*Math.sin(ms/131);
    for(const [at,len,depth] of dips) if(ms>=at&&ms<at+len) f+=depth*Math.sin(Math.PI*(ms-at)/len);
    return f;
  };
  /* the post: the first letter a few seconds after you come in, then now and then. ?letter=N holds frame N */
  let due=null, sent=null;
  const post=ms=>{
    const L=cfg.letter, held=params.get('letter');
    if(!L) return [0,0];
    if(held!==null) return [Math.min(L.count-1,+held),1];
    if(still.matches) return [0,0];
    if(due===null) due=ms+4500;
    if(ms>due){sent=ms;due=ms+30000+Math.random()*25000}
    if(sent===null) return [0,0];
    const s=(ms-sent)/1000, f=Math.floor(s*24);
    if(f<L.count) return [f,1];
    const gone=1-Math.max(0,s-16)/5;                   /* it lies there a while, then is quietly picked up */
    return gone>0?[L.count-1,gone]:[0,0];
  };
  const draw=ms=>{
    requestAnimationFrame(draw);
    if(window.FLYING||window.READING) return;
    if(room.style.visibility!=='visible'){due=sent=null;return}      /* idle while out on the street */
    const dpr=Math.min(devicePixelRatio,1.5), w=Math.round(stage.offsetWidth*dpr), h=Math.round(stage.offsetHeight*dpr);
    if(!w||!h) return;
    if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;gl.viewport(0,0,w,h)}
    gl.uniform2f(U('res'),w,h);gl.uniform1f(U('t'),ms/1000);gl.uniform1f(U('move'),still.matches?0:1);
    gl.uniform1f(U('pivot'),cfg.pivot);gl.uniform1f(U('shift'),cfg.shift);
    gl.uniform3fv(U('lamp'),cfg.lamp);gl.uniform3fv(U('bulb'),cfg.bulb||[0,0,1]);gl.uniform1f(U('flick'),cfg.bulb?flicker(ms):0);
    gl.uniform4fv(U('steam'),cfg.steam||[0,0,0,1]);gl.uniform4fv(U('cursor'),cfg.cursor||[0,0,0,0]);gl.uniform4fv(U('record'),cfg.record||[0,0,0,0]);gl.uniform3fv(U('breathe'),cfg.breathe||[0,0,0]);
    const [f,a]=post(ms);gl.uniform1f(U('frame_'),f);gl.uniform1f(U('fade'),a);if(cfg.letter){gl.uniform4fv(U('rect'),cfg.letter.rect);gl.uniform2f(U('grid'),cfg.letter.cols,cfg.letter.rows)}
    const look=window.LOOK||{x:0,y:0};gl.uniform2f(U('look'),look.x,look.y);
    gl.drawArrays(gl.TRIANGLES,0,3);
  };
  Promise.all([load(`/assets/rooms/${name}_model.jpg?v=11`,0,'img'),load(`/assets/rooms/${name}_model_depth.png?v=11`,1,'depth'),...(cfg.letter?[load(cfg.letter.src,2,'sheet')]:[])])
    .then(()=>{stage.append(canvas);stage.style.translate=stage.style.scale='';requestAnimationFrame(draw)});
}
})();
