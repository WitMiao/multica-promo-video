import * as THREE from './vendor/three.module.js';
export { THREE };
export const clamp=(x,a=0,b=1)=>x<a?a:x>b?b:x, lerp=(a,b,k)=>a+(b-a)*k;
export const seg=(t,a,b)=>clamp((t-a)/(b-a));
export const E={ lin:x=>x, io:x=>x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2, io5:x=>x<.5?16*x**5:1-Math.pow(-2*x+2,5)/2, out:x=>1-Math.pow(1-x,3), out5:x=>1-Math.pow(1-x,5), in3:x=>x*x*x, in2:x=>x*x,
  expo:x=>x>=1?1:1-Math.pow(2,-10*x), back:x=>{const c=1.4;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)}, sine:x=>-(Math.cos(Math.PI*x)-1)/2 };
export const ez=(t,a,b,e='io')=>E[e](seg(t,a,b));
// decaying spring from 0→1 starting at t0
export const spring=(t,t0,f=2.6,d=6)=>t<t0?0:1-Math.exp(-d*(t-t0))*Math.cos(2*Math.PI*f*(t-t0));
export const ring=(t,t0,f=6,d=5)=>t<t0?0:Math.exp(-d*(t-t0))*Math.sin(2*Math.PI*f*(t-t0));
export const rnd=(i)=>{const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)};
export const INK='#0b0b0c',PAPER='#efeff2',AMBER='#eda100',GREEN='#1f9d49',BLUE='#2b6bf3',MUTE='#77777e',FAINT='#a3a3aa';
export const SANS='Inter, NotoSC',MONO='JBMono, NotoSC';

export const IMG={};
export async function loadImages(list){ await Promise.all(list.map(async([k,u])=>{const im=new Image();im.src=u;await im.decode();IMG[k]=im;})) }

// ---------- canvas-textured slab ----------
export function rrShape(w,h,r){const s=new THREE.Shape(),x=-w/2,y=-h/2;s.moveTo(x+r,y);s.lineTo(x+w-r,y);s.absarc(x+w-r,y+r,r,-Math.PI/2,0);s.lineTo(x+w,y+h-r);s.absarc(x+w-r,y+h-r,r,0,Math.PI/2);s.lineTo(x+r,y+h);s.absarc(x+r,y+h-r,r,Math.PI/2,Math.PI);s.lineTo(x,y+r);s.absarc(x+r,y+r,r,Math.PI,1.5*Math.PI);return s}
export let ANISO=8; export const setAniso=v=>ANISO=v;
export class Slab extends THREE.Group{
  constructor({w,h,r=.16,d=.08,res=2,draw,key=()=>0,side='#ffffff',shadow=true,dark=false}){
    super(); this.w=w;this.h=h;this.drawFn=draw;this.keyFn=key;this.last=undefined;
    const S=100*res; this.res=res; const c=this.cv=document.createElement('canvas'); c.width=Math.round(w*S); c.height=Math.round(h*S);
    this.ctx=c.getContext('2d'); const tx=this.tx=new THREE.CanvasTexture(c); tx.colorSpace=THREE.SRGBColorSpace; tx.anisotropy=ANISO; tx.generateMipmaps=true; tx.minFilter=THREE.LinearMipmapLinearFilter;
    const sh=rrShape(w,h,Math.min(r,w/2-.001,h/2-.001));
    const fg=new THREE.ShapeGeometry(sh,16),uv=fg.attributes.uv,ps=fg.attributes.position; for(let i=0;i<uv.count;i++)uv.setXY(i,ps.getX(i)/w+.5,ps.getY(i)/h+.5);
    this.face=new THREE.Mesh(fg,new THREE.MeshLambertMaterial({map:tx})); this.face.position.z=d/2+.002; this.face.receiveShadow=shadow;
    const bg=new THREE.ExtrudeGeometry(sh,{depth:d-.02,bevelEnabled:true,bevelSize:.01,bevelThickness:.01,bevelSegments:2,curveSegments:16}); bg.translate(0,0,-d/2+.01);
    this.body=new THREE.Mesh(bg,new THREE.MeshLambertMaterial({color:side})); this.body.castShadow=shadow; this.body.receiveShadow=shadow; this.add(this.body,this.face);
  }
  paint(t){ if(!this.visible) return; const k=this.keyFn(t); if(k===this.last) return; this.last=k; const c=this.ctx; c.setTransform(1,0,0,1,0,0); c.clearRect(0,0,this.cv.width,this.cv.height); c.scale(this.res,this.res); c.textBaseline='alphabetic'; c.textAlign='left'; c.globalAlpha=1; c.letterSpacing='0px'; this.drawFn(c,t,this.w*100,this.h*100); this.tx.needsUpdate=true; }
}
// transparent text printed on the wall
export class Print extends THREE.Mesh{
  constructor({w,h,res=2,draw,key=()=>0}){ const c=document.createElement('canvas'); c.width=Math.round(w*100*res);c.height=Math.round(h*100*res); const tx=new THREE.CanvasTexture(c); tx.colorSpace=THREE.SRGBColorSpace; tx.anisotropy=ANISO; tx.premultiplyAlpha=true;
    super(new THREE.PlaneGeometry(w,h),new THREE.MeshLambertMaterial({map:tx,transparent:true,premultipliedAlpha:true,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneMinusSrcAlphaFactor})); this.receiveShadow=true;
    Object.assign(this,{cv:c,ctx:c.getContext('2d'),tx,res,w,h,drawFn:draw,keyFn:key,last:undefined}); this.renderOrder=1; }
  paint(t){ return Slab.prototype.paint.call(this,t) }
}
// ---------- text helpers ----------
export function txt(c,s,x,y,{size=16,weight=400,color=INK,font=SANS,align='left',ls=0,alpha=1,max=0}={}){ c.font=`${weight} ${size}px ${font}`; c.fillStyle=color; c.textAlign=align; c.letterSpacing=ls+'px'; const g=c.globalAlpha; c.globalAlpha=g*alpha; if(max){let q=s;while(q.length&&c.measureText(q).width>max)q=q.slice(0,-1); if(q!==s)s=q+'…'} c.fillText(s,x,y); const w=c.measureText(s).width; c.globalAlpha=g; return w }
export const tw=(c,s,o)=>{c.font=`${o.weight||400} ${o.size||16}px ${o.font||SANS}`;c.letterSpacing=(o.ls||0)+'px';return c.measureText(s).width};
export function rr(c,x,y,w,h,r,fill,stroke,lw=1){c.beginPath();c.roundRect(x,y,w,h,r);if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.strokeStyle=stroke;c.lineWidth=lw;c.stroke()}}
export const typed=(s,t,t0,cps)=>{const a=[...s];return a.slice(0,Math.max(0,Math.floor((t-t0)*cps))).join('')};
export function logo(c,k,x,y,s){const im=IMG[k]; if(im){const r=Math.min(s/im.width,s/im.height); const w=im.width*r,h=im.height*r; c.drawImage(im,x+(s-w)/2,y+(s-h)/2,w,h)} else {txt(c,k[0].toUpperCase(),x+s/2,y+s*.78,{size:s*.8,weight:700,align:'center'})}}
export const ST={todo:{c:MUTE,n:'待办',p:0},in_progress:{c:AMBER,n:'进行中',p:.5},in_review:{c:GREEN,n:'审核中',p:.75},done:{c:BLUE,n:'已完成',p:1}};
// same geometry as the product's StatusIcon (14px box, outer r 6, fill r 3.5)
export function statusIcon(c,k,x,y,s){const S=ST[k],f=s/14;c.save();c.translate(x+s/2,y+s/2);c.scale(f,f);c.strokeStyle=c.fillStyle=S.c;c.lineWidth=1.5;c.beginPath();c.arc(0,0,6,0,7);c.stroke();
  if(S.p===1){c.fill();c.strokeStyle='#fff';c.lineCap=c.lineJoin='round';c.lineWidth=1.3;c.beginPath();c.moveTo(-2.8,.2);c.lineTo(-.9,2.1);c.lineTo(3,-2);c.stroke()}
  else if(S.p){c.beginPath();c.moveTo(0,0);c.arc(0,0,3.6,-Math.PI/2,-Math.PI/2+2*Math.PI*S.p);c.fill()} c.restore()}
export const PEOPLE={xia:{n:'小夏',ch:'夏',c:'#3b3b41'},ye:{n:'阿野',ch:'野',c:'#6b5b4b'},man:{n:'小满',ch:'满',c:'#4a5a52'},you:{n:'你',ch:'你',c:'#0b0b0c'}};
export const AGENTS={fe:{n:'Frontend',l:'claude'},be:{n:'Backend',l:'codex'},rv:{n:'Reviewer',l:'cursor'},qa:{n:'QA',l:'copilot'},doc:{n:'Docs',l:'kimi'},ops:{n:'Ops',l:'opencode'}};
export function avatar(c,id,x,y,s){ if(PEOPLE[id]){const p=PEOPLE[id];c.fillStyle=p.c;c.beginPath();c.arc(x+s/2,y+s/2,s/2,0,7);c.fill();txt(c,p.ch,x+s/2,y+s*.68,{size:s*.5,weight:600,color:'#fff',align:'center'})} else {const a=AGENTS[id];rr(c,x+.5,y+.5,s-1,s-1,s*.27,'#fff','rgba(0,0,0,.16)',Math.max(1,s*.03));logo(c,a.l,x+s*.2,y+s*.2,s*.6)} }
export const nameOf=id=>(PEOPLE[id]||AGENTS[id]).n;

// ---------- the line ----------
const RAD=14;
export class Line extends THREE.Mesh{
  constructor(N,{color=INK,rough=.5,basic=false}={}){ const g=new THREE.BufferGeometry(),V=(N+1)*(RAD+1); const pos=new Float32Array(V*3),nor=new Float32Array(V*3),u=new Float32Array(V); const idx=[];
    for(let i=0;i<=N;i++)for(let j=0;j<=RAD;j++){u[i*(RAD+1)+j]=i/N; if(i<N&&j<RAD){const a=i*(RAD+1)+j,b=a+RAD+1;idx.push(a,b,a+1,b,b+1,a+1)}}
    g.setAttribute('position',new THREE.BufferAttribute(pos,3).setUsage(THREE.DynamicDrawUsage));g.setAttribute('normal',new THREE.BufferAttribute(nor,3).setUsage(THREE.DynamicDrawUsage));g.setAttribute('aU',new THREE.BufferAttribute(u,1));g.setIndex(idx);
    const U={uA:{value:0},uB:{value:1},uStops:{value:[-1,-1,-1,-1].map(x=>x)},uCols:{value:[0,0,0,0].map(()=>new THREE.Color(color))},uGlow:{value:0}};
    const m=basic?new THREE.MeshBasicMaterial({color}):new THREE.MeshStandardMaterial({color:color===INK?'#050506':color,roughness:rough,metalness:0,envMapIntensity:.09});
    const patch=(s)=>{Object.assign(s.uniforms,U);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute float aU;varying float vU;').replace('#include <begin_vertex>','#include <begin_vertex>\nvU=aU;');
      s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying float vU;uniform float uA,uB;uniform float uStops[4];uniform vec3 uCols[4];').replace('#include <color_fragment>','#include <color_fragment>\nif(vU<uA||vU>uB)discard;for(int i=0;i<4;i++){if(uStops[i]>=0.0&&vU<=uStops[i]&&(i==0?true:vU>uStops[i-1]))diffuseColor.rgb=uCols[i];}')};
    m.onBeforeCompile=patch; super(g,m); this.N=N;this.U=U;this.frustumCulled=false;this.castShadow=true;this.receiveShadow=false;
    const dm=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking}); dm.onBeforeCompile=s=>{Object.assign(s.uniforms,U);s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nattribute float aU;varying float vU;').replace('#include <begin_vertex>','#include <begin_vertex>\nvU=aU;');s.fragmentShader=s.fragmentShader.replace('void main() {','varying float vU;uniform float uA,uB;\nvoid main() {\nif(vU<uA||vU>uB)discard;')}; this.customDepthMaterial=dm; }
  // P: Float32Array of (N+1)*3 ; R: radius number | fn(u)
  set(P,R){ const N=this.N,g=this.geometry,p=g.attributes.position.array,n=g.attributes.normal.array; let ux=0,uy=0,uz=1; const f=typeof R==='function';
    for(let i=0;i<=N;i++){const a=Math.max(0,i-1)*3,b=Math.min(N,i+1)*3; let tx=P[b]-P[a],ty=P[b+1]-P[a+1],tz=P[b+2]-P[a+2]; const L=Math.hypot(tx,ty,tz)||1;tx/=L;ty/=L;tz/=L;
      let d=ux*tx+uy*ty+uz*tz; ux-=d*tx;uy-=d*ty;uz-=d*tz; let q=Math.hypot(ux,uy,uz); if(q<1e-4){ux=0;uy=0;uz=1;d=tz;ux-=d*tx;uy-=d*ty;uz-=d*tz;q=Math.hypot(ux,uy,uz)||1} ux/=q;uy/=q;uz/=q;
      const vx=ty*uz-tz*uy,vy=tz*ux-tx*uz,vz=tx*uy-ty*ux,r=f?R(i/N):R;
      for(let j=0;j<=RAD;j++){const h=j/RAD*Math.PI*2,c=Math.cos(h),s=Math.sin(h),k=(i*(RAD+1)+j)*3,nx=ux*c+vx*s,ny=uy*c+vy*s,nz=uz*c+vz*s;n[k]=nx;n[k+1]=ny;n[k+2]=nz;p[k]=P[i*3]+nx*r;p[k+1]=P[i*3+1]+ny*r;p[k+2]=P[i*3+2]+nz*r}}
    g.attributes.position.needsUpdate=true;g.attributes.normal.needsUpdate=true }
}
// arclength-resample a dense polyline [[x,y,z]...] to N+1 points
export function resample(pts,N){ const S=[0]; for(let i=1;i<pts.length;i++)S.push(S[i-1]+Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1],(pts[i][2]||0)-(pts[i-1][2]||0))); const T=S.at(-1),o=new Float32Array((N+1)*3); let k=0;
  for(let i=0;i<=N;i++){const s=T*i/N; while(k<S.length-2&&S[k+1]<s)k++; const f=(s-S[k])/((S[k+1]-S[k])||1); for(let c=0;c<3;c++)o[i*3+c]=lerp(pts[k][c]||0,pts[k+1][c]||0,f)} o.total=T;o.S=S; return o }
export const at=(P,u,out=[0,0,0])=>{const N=P.length/3-1,x=clamp(u)*N,i=Math.min(N-1,Math.floor(x)),f=x-i;for(let c=0;c<3;c++)out[c]=lerp(P[i*3+c],P[i*3+3+c],f);return out};

// eight-armed asterisk: Multica's mark
export const STAR='M42 50L42 0.644A50 50 0 0 1 58 0.644L58 50ZM44.343 44.343L79.243 9.443A50 50 0 0 1 90.557 20.757L55.657 55.657ZM50 42L99.356 42A50 50 0 0 1 99.356 58L50 58ZM55.657 44.343L90.557 79.243A50 50 0 0 1 79.243 90.557L44.343 55.657ZM58 50L58 99.356A50 50 0 0 1 42 99.356L42 50ZM55.657 55.657L20.757 90.557A50 50 0 0 1 9.443 79.243L44.343 44.343ZM50 58L0.644 58A50 50 0 0 1 0.644 42L50 42ZM44.343 55.657L9.443 20.757A50 50 0 0 1 20.757 9.443L55.657 44.343Z';
export function starMesh(r,depth=.22,color=INK){ const g=new THREE.Group(),m=new THREE.MeshStandardMaterial({color,roughness:.4,envMapIntensity:.09}); const a=r*2/100;
  for(let i=0;i<8;i++){const s=new THREE.Shape(),w=8*a; s.moveTo(-w,0);s.lineTo(w,0);s.lineTo(w,49.356*a); s.quadraticCurveTo(0,50.7*a,-w,49.356*a); s.lineTo(-w,0); const G=new THREE.ExtrudeGeometry(s,{depth:depth-i*.0006,bevelEnabled:false}); G.translate(0,0,-depth/2+i*.0003); const q=new THREE.Mesh(G,m); q.rotation.z=i*Math.PI/4; q.castShadow=true; g.add(q)} g.mat=m; return g }

// ---------- renderer with temporal / lens / light accumulation ----------
const halton=(i,b)=>{let f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i=Math.floor(i/b)}return r};
export class Film{
  constructor(W,H,N){ this.W=W;this.H=H;this.N=N; const r=this.r=new THREE.WebGLRenderer({antialias:false,preserveDrawingBuffer:true,powerPreference:'high-performance'}); r.setPixelRatio(1);r.setSize(W,H,false);r.shadowMap.enabled=true;r.shadowMap.type=THREE.PCFShadowMap;r.toneMapping=THREE.NoToneMapping; setAniso(r.capabilities.getMaxAnisotropy()); document.body.appendChild(r.domElement);
    this.rt=new THREE.WebGLRenderTarget(W,H,{type:THREE.HalfFloatType}); this.acc=new THREE.WebGLRenderTarget(W,H,{type:THREE.FloatType,depthBuffer:false,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});
    this.q=new THREE.Mesh(new THREE.PlaneGeometry(2,2)); this.qs=new THREE.Scene();this.qs.add(this.q);this.q.frustumCulled=false; this.qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1);
    const vs='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
    this.add=new THREE.ShaderMaterial({uniforms:{a:{value:null},w:{value:1}},vertexShader:vs,fragmentShader:'uniform sampler2D a;uniform float w;varying vec2 v;void main(){gl_FragColor=vec4(texture2D(a,v).rgb*w,1.);}',blending:THREE.CustomBlending,blendSrc:THREE.OneFactor,blendDst:THREE.OneFactor,depthTest:false,depthWrite:false});
    this.ov=document.createElement('canvas');this.ov.width=W;this.ov.height=H;this.oc=this.ov.getContext('2d');this.ot=new THREE.CanvasTexture(this.ov);this.ot.colorSpace=THREE.NoColorSpace;this.ot.premultiplyAlpha=true;this.ot.generateMipmaps=false;this.ot.minFilter=THREE.LinearFilter;
    this.out=new THREE.ShaderMaterial({uniforms:{a:{value:this.acc.texture},o:{value:this.ot},s:{value:0},fade:{value:0}},vertexShader:vs,fragmentShader:`uniform sampler2D a,o;uniform float s,fade;varying vec2 v;
      float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
      void main(){vec3 c=clamp(texture2D(a,v).rgb,0.,1.);c=mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));vec4 t=texture2D(o,v);c=c*(1.-t.a)+t.rgb;c=mix(c,vec3(.937,.937,.949),fade);c+=(h(gl_FragCoord.xy+s*61.)+h(gl_FragCoord.xy+s*61.+17.)-1.)*(1.5/255.);gl_FragColor=vec4(c,1.);}`,depthTest:false,depthWrite:false});
    this.cam=new THREE.PerspectiveCamera(28,W/H,.5,400); this.cam.userData={fx:0}; }
  frame(t,fps,film){ const N=film.samples(t,this.N),r=this.r; film.paint(t,this); r.setRenderTarget(this.acc);r.setClearColor(0,0);r.clear(); const ac=r.autoClear;
    for(let i=0;i<N;i++){ const ts=t+((i+.5)/N-.5)*.5/fps, k=i+1, jx=halton(k,2)-.5,jy=halton(k,3)-.5, lr=Math.sqrt(halton(k,5)),la=halton(k,7)*6.2832, sr=Math.sqrt(halton(k,11)),sa=halton(k,13)*6.2832;
      const sc=film.update(ts,this,{lx:lr*Math.cos(la),ly:lr*Math.sin(la),sx:sr*Math.cos(sa),sy:sr*Math.sin(sa)}); const W=this.W,H=this.H; this.cam.setViewOffset(W,H,jx,jy+H*film.shift,W,H); this.cam.updateProjectionMatrix();
      r.setRenderTarget(this.rt); r.setClearColor(0x000000,1); r.autoClear=true; r.render(sc,this.cam);
      this.q.material=this.add;this.add.uniforms.a.value=this.rt.texture;this.add.uniforms.w.value=1/N; r.setRenderTarget(this.acc); r.autoClear=false; r.render(this.qs,this.qc); r.autoClear=ac; }
    this.oc.clearRect(0,0,this.W,this.H); film.overlay(t,this.oc,this.W,this.H); this.ot.needsUpdate=true; this.q.material=this.out; this.out.uniforms.s.value=Math.round(t*fps)%97; this.out.uniforms.fade.value=film.fade||0; r.setRenderTarget(null); r.render(this.qs,this.qc); }
  // BT.709 limited-range planar YUV420, packed 4 bytes per texel, top row first
  yuv(buf){ const W=this.W,H=this.H,r=this.r; if(!this.fin){ this.fin=new THREE.WebGLRenderTarget(W,H,{depthBuffer:false,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter}); this.pk=new THREE.WebGLRenderTarget(W/4,H*3/2,{depthBuffer:false,minFilter:THREE.NearestFilter,magFilter:THREE.NearestFilter});
      this.pm=new THREE.ShaderMaterial({glslVersion:THREE.GLSL3,uniforms:{a:{value:this.fin.texture}},vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}',depthTest:false,depthWrite:false,fragmentShader:`precision highp float;precision highp int;uniform sampler2D a;out vec4 o;const int W=${W},H=${H};
      vec3 g(int x,int y){return texelFetch(a,ivec2(x,H-1-y),0).rgb;} float Y(vec3 c){return dot(c,vec3(.2126,.7152,.0722));}
      float b(int x,int y){ if(y<H)return (16.+219.*Y(g(x,y)))/255.; int r=y-H,q=H/4;bool v=r>=q;if(v)r-=q;int cx=x,cy=r*2;if(x>=W/2){cx-=W/2;cy+=1;} vec3 c=(g(cx*2,cy*2)+g(cx*2+1,cy*2)+g(cx*2,cy*2+1)+g(cx*2+1,cy*2+1))*.25;float l=Y(c);return (128.+224.*(v?(c.r-l)/1.5748:(c.b-l)/1.8556))/255.; }
      void main(){ivec2 p=ivec2(gl_FragCoord.xy);int x=p.x*4;o=vec4(b(x,p.y),b(x+1,p.y),b(x+2,p.y),b(x+3,p.y));}`}); }
    this.q.material=this.out; r.setRenderTarget(this.fin); r.render(this.qs,this.qc); this.q.material=this.pm; r.setRenderTarget(this.pk); r.render(this.qs,this.qc); r.readRenderTargetPixels(this.pk,0,0,W/4,H*3/2,buf); r.setRenderTarget(null); }
}
