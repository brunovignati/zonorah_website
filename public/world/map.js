(() => {
'use strict';
const W = WORLD, C = W.countries, $ = s => document.querySelector(s);
const KIND = [{k:'Radio',col:[.62,.91,.44],css:'#9FE870',tot:'r',n:'radio stations'},
              {k:'TV',col:[.37,.78,.90],css:'#5EC8E5',tot:'t',n:'TV channels'},
              {k:'Streaming',col:[.95,.72,.29],css:'#F3B84B',tot:'s',n:'streaming channels'}];
const esc = s => String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt = n => n.toLocaleString('en-US');
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches || /[?&]still/.test(location.search);

// ---- Equal Earth projection
const A1=1.340264,A2=-0.081106,A3=0.000893,A4=0.003796,S3=Math.sqrt(3);
function proj(lon, lat){
  const l = lon*Math.PI/180, f = lat*Math.PI/180, th = Math.asin(S3/2*Math.sin(f)), t2=th*th, t6=t2*t2*t2;
  return [2*S3*l*Math.cos(th)/(3*(9*A4*t6*t2+7*A3*t6+3*A2*t2+A1)), th*(A1+A2*t2+t6*(A3+A4*t2))];
}
const WX = proj(180,0)[0], WY = proj(0,84)[1], WY0 = proj(0,-58)[1];

// ---- buffers
const land = new Float32Array(W.land.length*3);
W.land.forEach((p,i)=>{const q=proj(p[0],p[1]); land[i*3]=q[0]; land[i*3+1]=q[1]; land[i*3+2]=p[2];});
const pts = W.pts.slice().sort((a,b)=>a[0]-b[0]);
const pp = new Float32Array(pts.length*3); const range=[[0,0],[0,0],[0,0]];
pts.forEach((p,i)=>{const q=proj(p[1],p[2]); pp[i*3]=q[0]; pp[i*3+1]=q[1]; pp[i*3+2]=p[3]; const r=range[p[0]]; if(!r[1]) r[0]=i; r[1]=i+1-r[0]+0;});
// range[k] = [start,count]
range.forEach((r,k)=>{r[1]=pts.filter(p=>p[0]===k).length;});

// ---- spatial hash (world units)
const CELL=.04; const hash=new Map();
const key=(x,y)=>Math.floor(x/CELL)+','+Math.floor(y/CELL);
function addH(x,y,ref){const k=key(x,y); let a=hash.get(k); if(!a) hash.set(k,a=[]); a.push(ref);}
for(let i=0;i<pts.length;i++) addH(pp[i*3],pp[i*3+1],i+1);          // stations: +i
for(let i=0;i<land.length/3;i++) addH(land[i*3],land[i*3+1],-(i+1));  // land: -i
function near(x,y,rw,onlyLand){
  let best=null,bd=1e9; const c0=Math.floor((x-rw)/CELL),c1=Math.floor((x+rw)/CELL),r0=Math.floor((y-rw)/CELL),r1=Math.floor((y+rw)/CELL);
  for(let cx=c0;cx<=c1;cx++)for(let cy=r0;cy<=r1;cy++){const a=hash.get(cx+','+cy); if(!a)continue;
    for(const ref of a){let px,py,isP=ref>0; if(isP){const i=ref-1; if(!vis[pts[i][0]])continue; px=pp[i*3];py=pp[i*3+1];}else{const i=-ref-1; px=land[i*3];py=land[i*3+1];}
      const d=(px-x)*(px-x)+(py-y)*(py-y)*1; if(d<bd&&d<rw*rw){bd=d;best=ref;}}}
  return best;
}

// ---- GL
const cv=$('#gl'), gl=cv.getContext('webgl',{antialias:false,alpha:false,premultipliedAlpha:false});
if(!gl){document.body.insertAdjacentHTML('beforeend','<p style="position:fixed;inset:0;display:grid;place-items:center">WebGL is not available in this browser.</p>');return;}
const VS=`attribute vec3 a; uniform vec2 u_res,u_c,u_par; uniform float u_z,u_dpr,u_t,u_hot,u_sel,u_mode,u_size,u_intro;
varying float v_h; varying float v_tw;
void main(){vec2 p=(a.xy-u_c)*u_z+vec2(u_par.x,-u_par.y); gl_Position=vec4(p.x/(u_res.x*.5),p.y/(u_res.y*.5),0.,1.);
 float h=(abs(a.z-u_hot)<.5)?1.:0.; float s=(abs(a.z-u_sel)<.5)?1.:0.; v_h=max(h*.7,s);
 float zs=pow(u_z/${'`+Z0+`'},.5); float sz=u_size*clamp(zs,.8,2.4);
 v_tw=u_mode>.5?(.7+.3*sin(u_t*1.6+a.x*53.+a.y*71.)):1.;
 if(u_mode>.5){sz*=(1.+v_h*.5)*(.4+.6*u_intro);} else {sz*=(1.+v_h*.8);}
 gl_PointSize=sz*u_dpr;}`;
const FS=`precision mediump float; uniform vec3 u_col; uniform float f_mode,f_intro; varying float v_h; varying float v_tw;
void main(){float d=length(gl_PointCoord-.5)*2.; if(d>1.)discard; float soft=smoothstep(1.,.35,d);
 if(f_mode>.5){gl_FragColor=vec4(mix(u_col,vec3(1.),v_h*.35),soft*v_tw*.92*f_intro);}
 else{vec3 base=vec3(.40,.52,.36); gl_FragColor=vec4(mix(base,vec3(.62,.91,.44),v_h),soft*(.34+v_h*.6));}}`;
let Z0=1; // set later; shader gets it via uniform replace
function mk(t,src){const s=gl.createShader(t);gl.shaderSource(s,src);gl.compileShader(s);if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw gl.getShaderInfoLog(s);return s;}
function build(z0){const pr=gl.createProgram();gl.attachShader(pr,mk(gl.VERTEX_SHADER,VS.replace('`+Z0+`',z0.toFixed(3))));gl.attachShader(pr,mk(gl.FRAGMENT_SHADER,FS));gl.linkProgram(pr);if(!gl.getProgramParameter(pr,gl.LINK_STATUS))throw gl.getProgramInfoLog(pr);return pr;}
const bufL=gl.createBuffer(),bufP=gl.createBuffer();
gl.bindBuffer(gl.ARRAY_BUFFER,bufL);gl.bufferData(gl.ARRAY_BUFFER,land,gl.STATIC_DRAW);
gl.bindBuffer(gl.ARRAY_BUFFER,bufP);gl.bufferData(gl.ARRAY_BUFFER,pp,gl.STATIC_DRAW);
let prog,U={},aLoc;
function useProg(z0){prog=build(z0);gl.useProgram(prog);aLoc=gl.getAttribLocation(prog,'a');['u_res','u_c','u_par','u_z','u_dpr','u_t','u_hot','u_sel','u_mode','u_size','u_intro','u_col','f_mode','f_intro'].forEach(n=>U[n]=gl.getUniformLocation(prog,n));}

// ---- state
let bright=.38,w=0,h=0,dpr=1,z0=1,cx=0,cy=0,z=1,par=[0,0],parT=[0,0],hot=-1,sel=-1,intro=RM?1:0;
const vis=[true,true,true]; let anim=null;
function fitZoom(){return Math.min(w/(2*WX)*.94,(h*.74)/(WY+Math.abs(WY0)));}
function resize(){dpr=Math.min(devicePixelRatio||1,2);w=innerWidth;h=innerHeight;cv.width=w*dpr;cv.height=h*dpr;gl.viewport(0,0,cv.width,cv.height);
  const nz=fitZoom(); const first=!prog; const rel=first?1:z/z0; z0=nz; useProg(z0);
  if(first){cx=0;cy=(WY+WY0)/2-.05;z=z0*(RM?1:.82);} else z=z0*rel;}
addEventListener('resize',resize);resize();
gl.enable(gl.BLEND);gl.blendFunc(gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA);gl.clearColor(.039,.071,.031,1);

function draw(t){
  gl.clear(gl.COLOR_BUFFER_BIT);
  gl.uniform2f(U.u_res,w,h);gl.uniform2f(U.u_c,cx,cy);gl.uniform2f(U.u_par,par[0],par[1]);gl.uniform1f(U.u_z,z);gl.uniform1f(U.u_dpr,dpr);gl.uniform1f(U.u_t,t/1000);
  gl.uniform1f(U.u_hot,hot);gl.uniform1f(U.u_sel,sel);gl.uniform1f(U.u_intro,intro);gl.uniform1f(U.f_intro,intro*bright);
  gl.enableVertexAttribArray(aLoc);
  gl.bindBuffer(gl.ARRAY_BUFFER,bufL);gl.vertexAttribPointer(aLoc,3,gl.FLOAT,false,12,0);
  gl.uniform1f(U.u_mode,0);gl.uniform1f(U.f_mode,0);gl.uniform1f(U.u_size,2.3);gl.drawArrays(gl.POINTS,0,land.length/3);
  gl.bindBuffer(gl.ARRAY_BUFFER,bufP);gl.vertexAttribPointer(aLoc,3,gl.FLOAT,false,12,0);
  gl.uniform1f(U.u_mode,1);gl.uniform1f(U.f_mode,1);gl.uniform1f(U.u_size,3.6);
  for(let k=0;k<3;k++){if(!vis[k]||!range[k][1])continue;gl.uniform3fv(U.u_col,KIND[k].col);gl.drawArrays(gl.POINTS,range[k][0],range[k][1]);}
}
const ease=k=>k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2;
let tPrev=0;
function loop(t){
  const dt=Math.min(.05,(t-tPrev)/1000||.016);tPrev=t;
  if(intro<1)intro=Math.min(1,intro+dt*.6);bright+=((hero.classList.contains('off')?1:.38)-bright)*Math.min(1,dt*5);
  par[0]+=(parT[0]-par[0])*.08;par[1]+=(parT[1]-par[1])*.08;
  if(anim){const k=Math.min(1,(t-anim.t0)/anim.d),e=ease(k);cx=anim.cx0+(anim.cx1-anim.cx0)*e;cy=anim.cy0+(anim.cy1-anim.cy0)*e;z=Math.exp(Math.log(anim.z0)+(Math.log(anim.z1)-Math.log(anim.z0))*e);if(k>=1)anim=null;heroCheck();}
  draw(t);requestAnimationFrame(loop);
}
// intro: zoom in gently
if(!RM){const t0=performance.now();anim={t0,d:2600,cx0:cx,cy0:cy,cx1:cx,cy1:cy,z0:z,z1:z0};}
draw(0);requestAnimationFrame(loop);

// ---- coords
const toW=(sx,sy)=>[(sx-w/2-par[0])/z+cx,(h/2-sy+par[1]*0-par[1])/z+cy];
function toWorld(sx,sy){return [(sx-w/2-par[0])/z+cx,(h/2-sy+par[1])/z+cy];}
function flyTo(x,y,nz,d=1100){if(RM){cx=x;cy=y;z=nz;return;}anim={t0:performance.now(),d:RM?1:d,cx0:cx,cy0:cy,cx1:x,cy1:y,z0:z,z1:nz};}

// ---- UI: chips, totals
const tot={r:0,t:0,s:0};C.forEach(c=>{tot.r+=c.r;tot.t+=c.t;tot.s+=c.s;});
$('#chips').innerHTML=KIND.map((k,i)=>`<button class="chip" data-k="${i}" aria-pressed="true" style="--c:${k.css}"><i></i>${k.k}<b>${fmt(tot[k.tot])}</b></button>`).join('');
$('#chips').addEventListener('click',e=>{const b=e.target.closest('.chip');if(!b)return;const k=+b.dataset.k;vis[k]=!vis[k];b.setAttribute('aria-pressed',vis[k]);});
$('#tot').textContent=`${C.length} countries · dots show the most-voted radios and a sample of TV`;

// ---- hero/hint
const hero=$('#hero'),hint=$('#hint');let touched=false;
function heroCheck(){const off=touched||sel>=0||z>z0*1.12;hero.classList.toggle('off',off);if(RM)bright=off?1:.38;}
function used(){if(touched)return;touched=true;hint.style.opacity=0;heroCheck();}

// ---- hover
const tip=$('#tip'),ctry=$('#ctry');let mx=-1,my=-1,drag=null,moved=0;
function pick(sx,sy){
  const [x,y]=toWorld(sx,sy);const rw=14/z;
  const ref=near(x,y,rw);
  if(ref===null)return {c:-1};
  if(ref>0){const i=ref-1;return {c:pts[i][3],p:i};}
  return {c:land[(-ref-1)*3+2]};
}
function updateHover(){
  if(drag||mx<0){return;}
  const [x,y]=toWorld(mx,my);
  // stations first (tight radius), then country
  let best=-1,bd=1e9;const rw=9/z;
  const c0=Math.floor((x-rw)/CELL),c1=Math.floor((x+rw)/CELL),r0=Math.floor((y-rw)/CELL),r1=Math.floor((y+rw)/CELL);
  for(let a=c0;a<=c1;a++)for(let b=r0;b<=r1;b++){const l=hash.get(a+','+b);if(!l)continue;for(const ref of l){if(ref<0)continue;const i=ref-1;if(!vis[pts[i][0]])continue;const d=(pp[i*3]-x)**2+(pp[i*3+1]-y)**2;if(d<bd&&d<rw*rw){bd=d;best=i;}}}
  const pk=best>=0?{c:pts[best][3],p:best}:pick(mx,my);
  hot=pk.c;cv.classList.toggle('pick',pk.c>=0);
  if(pk.c>=0){const c=C[pk.c];ctry.innerHTML=`${esc(c.n)} <span>· ${fmt(c.r)} radio · ${fmt(c.t)} TV · ${fmt(c.s)} streaming</span>`;ctry.classList.add('on');}else ctry.classList.remove('on');
  if(pk.p!==undefined){const p=pts[pk.p],K=KIND[p[0]];tip.style.setProperty('--c',K.css);
    tip.innerHTML=`<div class="k">${K.k}</div><div class="n">${esc(p[4])}</div>${p[5]?`<div class="d">${esc(p[5])}</div>`:''}<div class="cn">${esc(C[p[3]].n)}</div>`;
    tip.classList.add('on');moveTip();}else tip.classList.remove('on');
}
function moveTip(){const r=tip.getBoundingClientRect();let x=mx,y=my;if(x+r.width+30>w)x-=r.width+28;if(y+r.height+30>h)y-=r.height+28;tip.style.left=x+'px';tip.style.top=y+'px';}

cv.addEventListener('pointermove',e=>{mx=e.clientX;my=e.clientY;
  if(!RM&&e.pointerType==='mouse'){parT=[-(mx-w/2)/w*16,-(my-h/2)/h*16];}
  if(drag){const dx=e.clientX-drag.x,dy=e.clientY-drag.y;moved+=Math.abs(dx)+Math.abs(dy);if(moved>5){cv.classList.add('drag');used();tip.classList.remove('on');}
    cx-=dx/z;cy+=dy/z;drag.x=e.clientX;drag.y=e.clientY;anim=null;clampView();}
  else updateHover();});
cv.addEventListener('pointerleave',()=>{mx=-1;hot=sel;tip.classList.remove('on');ctry.classList.remove('on');parT=[0,0];});
cv.addEventListener('pointerdown',e=>{cv.setPointerCapture(e.pointerId);drag={x:e.clientX,y:e.clientY};moved=0;});
cv.addEventListener('pointerup',e=>{cv.classList.remove('drag');const was=moved<=5;drag=null;
  if(was){mx=e.clientX;my=e.clientY;used();const pk=pick(mx,my);const st=(()=>{const [x,y]=toWorld(mx,my);return pk;})();if(pk.c>=0)openCountry(pk.c,pk.p);else closePanel();}});
cv.addEventListener('wheel',e=>{e.preventDefault();used();const [wx,wy]=toWorld(e.clientX,e.clientY);const f=Math.exp(-e.deltaY*(e.ctrlKey?.01:.0015));
  const nz=Math.min(z0*90,Math.max(z0*.8,z*f));const k=z/nz;cx=wx-(wx-cx)*k;cy=wy-(wy-cy)*k;
  // keep the point under the cursor fixed
  z=nz;const [ax,ay]=toWorld(e.clientX,e.clientY);cx+=wx-ax;cy+=wy-ay;anim=null;clampView();heroCheck();updateHover();},{passive:false});
function clampView(){cx=Math.max(-WX*1.05,Math.min(WX*1.05,cx));cy=Math.max(WY0*1.1,Math.min(WY*1.1,cy));}
// pinch
const ptrs=new Map();let pinch0=0,pz0=1;
cv.addEventListener('pointerdown',e=>{ptrs.set(e.pointerId,[e.clientX,e.clientY]);if(ptrs.size===2){const [a,b]=[...ptrs.values()];pinch0=Math.hypot(a[0]-b[0],a[1]-b[1]);pz0=z;drag=null;}});
cv.addEventListener('pointermove',e=>{if(!ptrs.has(e.pointerId))return;ptrs.set(e.pointerId,[e.clientX,e.clientY]);if(ptrs.size===2&&pinch0){const [a,b]=[...ptrs.values()];z=Math.min(z0*90,Math.max(z0*.8,pz0*Math.hypot(a[0]-b[0],a[1]-b[1])/pinch0));used();heroCheck();}});
['pointerup','pointercancel'].forEach(t=>cv.addEventListener(t,e=>{ptrs.delete(e.pointerId);if(ptrs.size<2)pinch0=0;}));

// ---- country panel
const side=$('#side');
function bboxProj(c){const [a,b,d,e]=c.bb;let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;for(let i=0;i<=8;i++)for(let j=0;j<=8;j++){const q=proj(a+(d-a)*i/8,Math.max(-85,Math.min(85,b+(e-b)*j/8)));x0=Math.min(x0,q[0]);x1=Math.max(x1,q[0]);y0=Math.min(y0,q[1]);y1=Math.max(y1,q[1]);}return [x0,y0,x1,y1];}
function openCountry(ci,pi){
  sel=ci;hot=ci;const c=C[ci];heroCheck();
  const pw=innerWidth>700?Math.min(400,innerWidth):0;
  const [x0,y0,x1,y1]=bboxProj(c);const bw=Math.max(x1-x0,.03),bh=Math.max(y1-y0,.03);
  let nz=Math.min((w-pw-120)/bw,(h-260)/bh);nz=Math.min(z0*70,Math.max(z0*1.3,nz));
  flyTo((x0+x1)/2+(pw/2)/nz,(y0+y1)/2,nz);
  const by=k=>pts.filter(p=>p[3]===ci&&p[0]===k);
  const li=(arr,k,n)=>arr.slice(0,n).map(p=>`<li style="--c:${KIND[k].css}"><i></i><div>${/^https?:\/\//i.test(p[6])?`<a href="${esc(p[6])}" target="_blank" rel="noopener noreferrer">${esc(p[4])}</a>`:`<span class="t">${esc(p[4])}</span>`}${p[5]?`<small>${esc(p[5])}</small>`:''}</div></li>`).join('');
  const sec=(k,n)=>{const a=by(k);return a.length?`<h3>${KIND[k].k}</h3><ul>${li(a,k,n)}</ul>`:'';};
  side.innerHTML=`<button class="x" aria-label="Close">×</button><div class="cont">${esc(c.k)}</div><h2>${esc(c.n)}</h2>
   <div class="stats">${KIND.map(k=>`<div class="stat" style="--c:${k.css}"><b>${fmt(c[k.tot])}</b><span>${k.k}</span></div>`).join('')}</div>
   <p class="note">Counts are what the open directories list today. The lists below show the most-voted radios, and a sample of TV and streaming channels.</p>
   ${sec(0,12)}${sec(1,8)}${sec(2,6)}`;
  side.classList.add('on');side.scrollTop=0;
}
function closePanel(){if(sel<0)return;sel=-1;side.classList.remove('on');flyTo(0,(WY+WY0)/2-.05,Math.min(z,z0*1.0),900);setTimeout(heroCheck,50);}
side.addEventListener('click',e=>{if(e.target.closest('.x'))closePanel();});
addEventListener('keydown',e=>{if(e.key==='Escape')closePanel();});
const q=new URLSearchParams(location.search).get('c');if(q){const i=C.findIndex(c=>c.c===q.toUpperCase());if(i>=0)setTimeout(()=>{used();openCountry(i);},50);}
})();
