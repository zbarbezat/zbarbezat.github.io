/* the basement photo, with film effects and a faint change of glow in the string lights */
(()=>{
const room=document.querySelector('.room[data-r=music]'), stage=room.querySelector('.stage'), photo=stage.querySelector('img');
const canvas=document.createElement('canvas');
canvas.style.cssText='position:absolute;inset:0;width:100%;height:100%';
const gl=canvas.getContext('webgl',{preserveDrawingBuffer:true});
if(!gl) return;                                   /* the plain photo underneath stays */
const vs='attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}';
const fs=`precision highp float;
uniform sampler2D img,glow;uniform vec2 res;uniform float t,move,film;uniform vec3 level;
const vec2 S=vec2(2048.,1152.);
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
vec3 tex(vec2 u){return texture2D(img,clamp(u,0.,1.)).rgb;}
void main(){
  vec2 sc=vec2(gl_FragCoord.x,res.y-gl_FragCoord.y)/res;
  float ca=res.x/res.y, ia=S.x/S.y;
  vec2 fit=ca>ia?vec2(1.,ia/ca):vec2(ca/ia,1.);
  vec2 c=sc-.5;
  float r2=dot(c*vec2(ia,1.),c*vec2(ia,1.));
  c*=1.+film*.028*(r2-.5);                                     // barrel distortion
  vec2 u=.5+c*fit;
  vec2 px=1./S;
  float soft=film*smoothstep(.3,.95,r2)*2.2;                  // corners fall off focus
  vec2 ab=c*film*.0022*r2;                                     // colour fringing
  vec3 col=vec3(0.);
  for(int i=0;i<8;i++){
    float a=float(i)*.785398;vec2 o=vec2(cos(a),sin(a))*px*soft*(mod(float(i),2.)+1.);
    col+=vec3(tex(u+o+ab).r,tex(u+o).g,tex(u+o-ab).b);
  }
  col/=8.;
  vec3 m=texture2D(glow,u).rgb;
  float change=dot(m,level);                                   // faint rise and fall around each bulb
  col*=1.+move*change;
  col+=move*max(change,0.)*vec3(.06,.06,.06);
  if(film>.5){
    vec3 hal=vec3(0.);
    for(int i=0;i<12;i++){
      float a=float(i)*.5236, rad=7.+mod(float(i),3.)*7.;
      hal+=max(tex(u+vec2(cos(a),sin(a))*px*rad)-.72,0.);
    }
    col+=hal/12.*vec3(.55,.42,.4);                              // halation
    col=mix(col,col*col*(3.-2.*col),.03);                        // film contrast
    col=col*.965+vec3(.006,.007,.008);                           // lifted blacks
    col*=1.-.22*smoothstep(.2,1.05,r2);                          // vignette
    float frame=move>.5?floor(t*24.):1.;
    vec2 g=floor(gl_FragCoord.xy/1.6);
    float n=h(g+frame*17.13)+h(g*1.37+frame*5.71)-1.;
    float lum=dot(col,vec3(.299,.587,.114));
    col+=n*.032*(1.-.6*lum);                                     // grain
  }
  gl_FragColor=vec4(col,1.);
}`;
const prog=gl.createProgram();
for(const [type,src] of [[gl.VERTEX_SHADER,vs],[gl.FRAGMENT_SHADER,fs]]){
  const s=gl.createShader(type);gl.shaderSource(s,src);gl.compileShader(s);
  if(!gl.getShaderParameter(s,gl.COMPILE_STATUS)){console.error(gl.getShaderInfoLog(s));return}
  gl.attachShader(prog,s);
}
gl.linkProgram(prog);gl.useProgram(prog);
gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());
gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);
gl.enableVertexAttribArray(0);gl.vertexAttribPointer(0,2,gl.FLOAT,false,0,0);
const U=n=>gl.getUniformLocation(prog,n);
const still=matchMedia('(prefers-reduced-motion: reduce)');
// three slow, unrelated swells, at most about +/-22%
const swell=(i,t)=>.14*Math.sin(t*(.9+i*.23)+i*2.1)+.08*Math.sin(t*(1.7+i*.31)+i*4.6);
function draw(ms){
  requestAnimationFrame(draw);
  if(room.style.visibility!=='visible') return;   /* idle while out on the street */
  const t=ms/1000, dpr=Math.min(devicePixelRatio,1.5), w=Math.round(stage.offsetWidth*dpr), h=Math.round(stage.offsetHeight*dpr);
  if(!w||!h) return;
  if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h;gl.viewport(0,0,w,h)}
  gl.uniform2f(U('res'),w,h);gl.uniform1f(U('t'),t);gl.uniform1f(U('move'),still.matches?0:1);gl.uniform1f(U('film'),1);
  gl.uniform3f(U('level'),swell(0,t),swell(1,t),swell(2,t));
  gl.drawArrays(gl.TRIANGLES,0,3);
}
function load(src,unit,name){
  return new Promise(done=>{const img=new Image();img.onload=()=>{
    gl.activeTexture(gl.TEXTURE0+unit);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());
    for(const [k,v] of [[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR]])gl.texParameteri(gl.TEXTURE_2D,k,v);
    gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,img);
    gl.uniform1i(U(name),unit);done();
  };img.src=src});
}
Promise.all([load('img/basement_photo.jpg?v=15',0,'img'),load('img/basement_glow.png?v=15',1,'glow')])
  .then(()=>{stage.append(canvas);requestAnimationFrame(draw)});
})();
