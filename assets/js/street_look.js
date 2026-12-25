/* real depth for the street: the live canvas (plate, ginkgo, cars) is redrawn through the Blender depth map,
   so the road and poles move more than the houses, and the sky the other way */
(()=>{
const LOOK=window.LOOK, src=document.getElementById('sc'), stage=document.getElementById('street');
if(!LOOK||matchMedia('(prefers-reduced-motion: reduce)').matches) return;
const cv=document.createElement('canvas');
cv.style.cssText='position:absolute;inset:0;width:100%;height:100%';
const gl=cv.getContext('webgl',{alpha:false});
if(!gl) return;                                        /* the flat canvas underneath stays */
const vs='attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
const fs=`precision mediump float;
uniform sampler2D img,depth;uniform vec2 res,look;
void main(){
  vec2 u0=.5+(vec2(gl_FragCoord.x,res.y-gl_FragCoord.y)/res-.5)/1.034, u=u0;
  vec2 k=look*vec2(.033,.028);
  for(int i=0;i<3;i++) u=u0+k*(texture2D(depth,clamp(u,0.,1.)).r-.23);   // about the middle house
  gl_FragColor=texture2D(img,clamp(u,0.,1.));
}`;
const prog=gl.createProgram();
for(const [type,code] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){
  const s=gl.createShader(type);gl.shaderSource(s,code);gl.compileShader(s);
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)){console.error(gl.getShaderInfoLog(s));return}
  gl.attachShader(prog,s);
}
gl.linkProgram(prog);gl.useProgram(prog);
gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
const U=n=>gl.getUniformLocation(prog,n), uRes=U('res'), uLook=U('look');
function texture(unit){
  gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
  for(const [k,v] of [[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR]])gl.texParameteri(gl.TEXTURE_2D,k,v);
}
texture(1);const img=new Image();
img.onload=()=>{gl.activeTexture(gl.TEXTURE1);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,img);
  gl.uniform1i(U('depth'),1);texture(0);gl.uniform1i(U('img'),0);requestAnimationFrame(draw)};
img.src='/assets/street/depth.png?v=2';
let shown=false, ready=false, tick=0;
function draw(){
  requestAnimationFrame(draw);
  if(window.FLYING) return;                                                   /* a filmed move is on screen */
  const amp=LOOK.street??1;
  if(amp<.04){if(shown){cv.style.visibility='hidden';shown=false}return}      /* inside a room: rest */
  if(!ready){ /* wait until the street has something on it */
    if(!window.STREET_TICK) return;
    ready=true; src.parentNode.append(cv);
  }
  const dpr=Math.min(devicePixelRatio,1.5), w=Math.min(src.width,Math.round(stage.offsetWidth*dpr)), h=Math.min(src.height,Math.round(stage.offsetHeight*dpr));
  if(!w||!h) return;
  if(cv.width!==w||cv.height!==h){cv.width=w;cv.height=h;gl.viewport(0,0,w,h)}
  if(tick!==window.STREET_TICK){tick=window.STREET_TICK;gl.activeTexture(gl.TEXTURE0);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,src)}
  gl.uniform2f(uRes,w,h);gl.uniform2f(uLook,LOOK.x*amp,LOOK.y*amp);
  gl.drawArrays(gl.TRIANGLES,0,3);
  if(!shown){cv.style.visibility='visible';shown=true}
}
})();
