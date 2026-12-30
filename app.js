{
const $=i=>document.getElementById(i),FT=3.28084,EX=1.5;
const PLACES=[['coast','Whole coast'],['funston','Fort Funston'],['olympic','Olympic Club shore'],['thornton','Thornton Beach'],['dalycity','Daly City cliffs'],['northridge','Northridge bluffs'],['mussel','Mussel Rock'],['ravine','Westline ravine'],['north','Pacifica northern bluffs'],['esplanade','Esplanade Avenue'],['palmetto','Palmetto and mobile homes'],['beachblvd','Beach Boulevard'],['mori','Sharp Park and Mori Point'],['rockaway','Rockaway Beach'],['headland','Rockaway headland'],['lindamar','Linda Mar']];
// shoreline points, 33 feet apart from north to south; the first M run from Fort Funston to Mussel Rock, the rest are Pacifica
const M=721,N=1947,RANGE={coast:[0,N],funston:[10,190],olympic:[190,330],thornton:[330,420],dalycity:[420,540],northridge:[540,630],mussel:[630,M],ravine:[M+26,M+58],north:[M+50,M+130],esplanade:[M+128,M+216],palmetto:[M+206,M+292],beachblvd:[M+292,M+378],mori:[M+378,M+606],rockaway:[M+606,M+690],headland:[M+690,M+770],lindamar:[M+770,M+905]};
const FAST=[10,120],PAC=[M+50,M+257];
const STOPS=[['1997','Oct','1997'],['1998','Apr','1998'],['2009','Oct','2009'],['2014','Sep','2014'],['2016','May','2016'],['2023','late','2023'],...[2030,2040,2050,2060,2070,2080,2090,2100,2125,2150,2175,2200].map(y=>[''+y,'',''+y])];
// last stop, and the stop where the USGS cliff projection ends (2100). Everything after it is this page's own projection
const LAST=STOPS.length-1,USGS=13;
const EP=['1997','1998','2009','2014','2016','2023'];
// feet of sea level rise above 2000: by 2100, by 2200. State of California 2024 guidance to 2150, then the shape of NOAA's 2017 scenarios
const SLR={low:['1.6 ft','3.6 ft'],mid:['3.1 ft','9.6 ft'],high:['6.5 ft','18.9 ft']};
const MODE={none:'No protection',hold:'Protection holds'};
// size, grid step, origin and highest ground of each close-up
const DIM={"funston":[306,600,3,1484.6,-6929.6,76],"olympic":[313,463,3,1794.5,-5160.5,81],"thornton":[312,365,2.5,2124.2,-3802.1,110],"dalycity":[255,406,3,2295.9,-2920.8,174],"northridge":[272,368,2.5,2452.0,-1733.8,190],"mussel":[288,459,3,2386.4,-846.8,202],"ravine":[366,347,1,2769.1,221.2,84],"north":[271,412,2,2675.9,457.9,97],"esplanade":[251,452,2,2704.8,1231.4,51],"palmetto":[260,444,2,2671.0,2004.5,56],"beachblvd":[261,444,2,2599.4,2861.1,21],"mori":[197,524,4,2306.1,3677.8,103],"rockaway":[311,286,2.5,2190.1,5703.1,45],"headland":[283,255,2.5,2032.6,6361.1,90],"lindamar":[295,273,4,1475.9,6890.0,72]},ABS=new Set(["funston", "olympic", "thornton", "dalycity", "northridge", "mussel"]);
const S={place:'coast',t:5,goal:5,scen:'mid',mode:'none',drains:true};
const GULLY={2:0,3:5200,4:6100,5:7900}; // cubic yards lost inside the ravine since October 2009
let DR=null,coast,T,playing=0;
const cache={};
async function inflate(b,Type){const u=Uint8Array.from(atob(b),c=>c.charCodeAt(0));return new Type(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer())}
const getJ=async f=>{const r=await fetch(f);if(!r.ok)throw Error(f);return r.json()};

// ---- projection
// coast.proj holds, per sea level, the share of the USGS 2100 retreat reached by each year (m, with lo and hi), and sea level in feet.
// Built from five retreat laws fitted to the USGS results and run on to 2200
const YF=[2023.8,2030,2040,2050,2060,2070,2080,2090,2100,2125,2150,2175,2200];
const along=(q,y)=>{if(y<=YF[0])return q[0];let i=1;while(i<YF.length-1&&YF[i]<y)i++;return q[i-1]+(q[i]-q[i-1])*Math.min(1,(y-YF[i-1])/(YF[i]-YF[i-1]))};
const slrAt=(y,sc=S.scen)=>along([0,...coast.proj[sc].slr.map(v=>v-.35)],y);
const share=(y,sc=S.scen,w='m')=>along(coast.proj[sc][w],y);
const fut=(i,y,m=S.mode,sc=S.scen)=>T.pv[i]?T.u[m][sc][i]*share(y,sc):0;
function avg(a){const b=a.filter(v=>v!=null);return b.length?b.reduce((x,y)=>x+y,0)/b.length:null}
const inPath=(y,m,a=0,b=N)=>{const k=share(y);let n=0;for(const[i,d]of coast.bld)if(i>=a&&i<b&&T.pv[i]&&T.u[m][S.scen][i]*k>=Math.max(d,1))n++;return n};

// ---- scene: one continuous world in metres. The coarse coast is always there; the stretch being looked at gets fine terrain laid into it.
let R,scene,cam,camG,coastM,sea,wall,cdr,cout,V=null,need=true,busy='';
const EPT=[1997.78,1998.3,2009.8,2014.7,2016.35,2023.8,2030,2040,2050,2060,2070,2080,2090,2100,2125,2150,2175,2200];
const hole={value:null},still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const lin=h=>{const c=new THREE.Color(h);return[c.r,c.g,c.b]};
const C={bed:lin('#2f6d70'),beach:lin('#e6d6ab'),cliff:lin('#c98f4e'),top:lin('#a3a886'),hill:lin('#7d8c67'),road:lin('#6b6a66'),town:lin('#c9c4b6')};
const cl=v=>v<0?0:v>1?1:v;
// centre of a site in world coordinates
const mid=id=>{const[w,h,st,x0,y0]=DIM[id];return[x0+w*st/2-coast.x0-coast.w*coast.step/2,y0+h*st/2-coast.y0-coast.h*coast.step/2]};
function initGL(){
  R=new THREE.WebGLRenderer({canvas:$('cv'),antialias:true});R.setPixelRatio(Math.min(devicePixelRatio||1,2));
  hole.value=new THREE.Vector4(1,0,1,0);
  scene=new THREE.Scene();scene.background=new THREE.Color('#d9d5c3');scene.fog=new THREE.Fog('#d9d5c3',16000,48000);
  cam=new THREE.PerspectiveCamera(38,1,10,70000);camG=cam.clone();
  scene.add(new THREE.HemisphereLight('#fff8e8','#6f7a70',.62));
  const s=new THREE.DirectionalLight('#fff1d6',.78);s.position.set(-.8,.75,.55);scene.add(s);
  const c=coast,W=c.w*c.step,H=c.h*c.step,g=gridGeo(c.w,c.h,c.step),k=paint(c.Z,c.w,c.h,c.step,c.CLS,true);
  g.setAttribute('yA',k.y);g.setAttribute('yB',k.y);g.setAttribute('nA',k.n);g.setAttribute('nB',k.n);g.setAttribute('cA',k.c);g.setAttribute('cB',k.c);
  coastM=new THREE.Mesh(g,terrMat({value:0},{value:1},true));coastM.frustumCulled=false;scene.add(coastM);
  sea=new THREE.Mesh(new THREE.PlaneGeometry(W,H),new THREE.MeshLambertMaterial({color:'#2b8a93',transparent:true,opacity:.72,depthWrite:false}));sea.rotation.x=-Math.PI/2;sea.position.y=EX;sea.renderOrder=1;scene.add(sea);
  initWalls();[cdr,cout]=drainMesh(c,c.Z,scene,true);
  const ro=new ResizeObserver(size);ro.observe($('stage'));size();
}
function size(){const w=$('stage').clientWidth,h=$('stage').clientHeight;R.setSize(w,h,false);cam.aspect=w/h;cam.fov=w<h*1.1?50:38;cam.updateProjectionMatrix();need=true}
function gridGeo(w,h,st){const ix=new Uint32Array((w-1)*(h-1)*6),p=new Float32Array(w*h*3);let k=0;for(let r=0,i=0;r<h;r++)for(let c=0;c<w;c++,i++){p[i*3]=(c-w/2)*st;p[i*3+2]=(r-h/2)*st;if(r<h-1&&c<w-1){ix[k++]=i;ix[k++]=i+w;ix[k++]=i+1;ix[k++]=i+1;ix[k++]=i+w;ix[k++]=i+w+1}}
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setIndex(new THREE.BufferAttribute(ix,1));return g}
// Terrain material: the graphics chip blends height, light and colour between two surveys, so sliding costs almost nothing
const PRE='attribute float yA,yB;attribute vec4 nA,nB,cA,cB;uniform float uK;varying vec2 vXZ;\n';
const HOLE='uniform vec4 uHole;uniform float uFade;varying vec2 vXZ;\n';
const CUT='if(vXZ.x>uHole.x&&vXZ.x<uHole.y&&vXZ.y>uHole.z&&vXZ.y<uHole.w)discard;';
function terrMat(k,fade,cut){const m=new THREE.MeshLambertMaterial({vertexColors:true});
  m.onBeforeCompile=s=>{s.uniforms.uK=k;s.uniforms.uFade=fade;s.uniforms.uHole=hole;
    s.vertexShader=PRE+s.vertexShader.replace('#include <color_vertex>','vColor=mix(cA.rgb,cB.rgb,uK);').replace('#include <beginnormal_vertex>','vec3 objectNormal=normalize(mix(nA.xyz,nB.xyz,uK));').replace('#include <begin_vertex>',`vec3 transformed=vec3(position.x,mix(yA,yB,uK)*${EX.toFixed(2)},position.z);vXZ=(modelMatrix*vec4(transformed,1.)).xz;`);
    s.fragmentShader=HOLE+s.fragmentShader.replace('void main() {','void main() {'+(cut?CUT:'if(uFade<1.&&fract(sin(dot(floor(gl_FragCoord.xy),vec2(12.9898,78.233)))*43758.5453)>=uFade)discard;'))};
  m.customProgramCacheKey=()=>cut?'coast':'site';return m}
// Land lost: an older surface, shown only where it stands above the ground of the chosen moment
function ghostMat(k,col,uTop){const m=new THREE.MeshLambertMaterial({color:col,emissive:col,emissiveIntensity:.35,transparent:true,opacity:.5,side:2,depthWrite:false});
  m.onBeforeCompile=s=>{s.uniforms.uK=k;
    s.vertexShader='attribute float yA,yB,yT;attribute vec4 nT;uniform float uK;varying float vD,vT;\n'+s.vertexShader.replace('#include <beginnormal_vertex>','vec3 objectNormal=normalize(nT.xyz);').replace('#include <begin_vertex>',`float cy=mix(yA,yB,uK);vD=yT-cy;vT=yT;vec3 transformed=vec3(position.x,max(yT,cy)*${EX.toFixed(2)}+.25,position.z);`);
    s.fragmentShader='varying float vD,vT;\n'+s.fragmentShader.replace('void main() {','void main() {float gA=smoothstep(1.2,2.,vD)*smoothstep(5.5,6.5,vT);if(gA<.01)discard;').replace('#include <dithering_fragment>','#include <dithering_fragment>\ngl_FragColor.a*=gA;')};
  m.customProgramCacheKey=()=>'ghost';return m}
function paint(z,w,h,st,cls,ov){ // one survey as compact buffers: height, normal, colour
  const Y=new Float32Array(z),Nn=new Int8Array(w*h*4),K=new Uint8Array(w*h*4);let r0,g0,b0;
  const mx=(a,t)=>{r0+=(a[0]-r0)*t;g0+=(a[1]-g0)*t;b0+=(a[2]-b0)*t},set=a=>{r0=a[0];g0=a[1];b0=a[2]};
  for(let r=0,i=0;r<h;r++)for(let c=0;c<w;c++,i++){
    const y=z[i],gx=(z[c<w-1?i+1:i]-z[c>0?i-1:i])/(2*st),gz=(z[r<h-1?i+w:i]-z[r>0?i-w:i])/(2*st),sl=Math.sqrt(gx*gx+gz*gz);
    const a=-gx*EX,b=-gz*EX,q=127/Math.sqrt(a*a+b*b+1);Nn[i*4]=a*q;Nn[i*4+1]=q;Nn[i*4+2]=b*q;
    if(y<1){set(C.beach);mx(C.bed,cl((1-y)/4))}
    else{if(ov&&y<4){set(C.beach);mx(C.top,cl((y-3)/1.5))}else if(!ov&&y<7){set(C.beach);mx(C.top,cl((y-4.5)/2.5))}else{set(C.top);mx(C.hill,cl((y-25)/60))}
      const t=cl((sl-.4)/.5);if(t)mx(C.cliff,t);
      if(cls){const v=cls[i];if(v===200||v===1&&!ov){if(sl<.5&&y>3)mx(C.road,.8)}else if(ov&&v)mx(C.town,cl(v/45))}}
    K[i*4]=r0*255;K[i*4+1]=g0*255;K[i*4+2]=b0*255}
  return{z,y:new THREE.BufferAttribute(Y,1),n:new THREE.BufferAttribute(Nn,4,true),c:new THREE.BufferAttribute(K,4,true)}}
function key(v,i){if(!v.keys[i]){const s=v.s;v.keys[i]=paint(i<6?s.Z[i]:futureZ(s,EPT[i]),s.w,s.h,s.step,s.ROAD)}return v.keys[i]}
function futureZ(s,y){ // slide the 2023 bluff profile inland by the projected retreat
  const z=s.Z[5],{w,h,step:st}=s,o=new Float32Array(z.length),D=new Float32Array(N);
  for(let i=0;i<N;i++)D[i]=fut(i,y);const E=D.map((q,i)=>{let a=0,n=0;const e=3+Math.min(14,Math.floor(q/22));for(let j=Math.max(0,i-e);j<=Math.min(N-1,i+e);j++){a+=D[j];n++}return a/n});
  for(let r=0,i=0;r<h;r++)for(let c=0;c<w;c++,i++){const t=s.TI[i],d=E[t]/st;if(d<.05||(s.x0+c*st-T.x[t])*T.nx[t]+(s.y0+r*st-T.y[t])*T.ny[t]-T.edge[t]>d*st+(s.abs?130:12)){o[i]=z[i];continue}
    const x=Math.min(w-1.001,Math.max(0,c-T.nx[t]*d)),v=Math.min(h-1.001,Math.max(0,r-T.ny[t]*d)),a=x|0,b=v|0,p=x-a,q=v-b,j=b*w+a;
    o[i]=Math.min(z[i],(z[j]*(1-p)+z[j+1]*p)*(1-q)+(z[j+w]*(1-p)+z[j+w+1]*p)*q)}
  return o}
function dropGeo(m){m.geometry.dispose();m.material.dispose()}
function disposeV(v){scene.remove(v.g);v.g.traverse(m=>m.geometry&&dropGeo(m));v.dead=true}
function makeSite(s){
  const v={s,keys:[],g:new THREE.Group(),k:{value:0},kp:{value:0},fade:{value:0},seg:-1},m=mid(s.id);v.g.position.set(m[0],0,m[1]);
  v.gt=gridGeo(s.w,s.h,s.step);v.terr=new THREE.Mesh(v.gt,terrMat(v.k,v.fade,false));
  const sub=()=>{const g=new THREE.BufferGeometry();g.setAttribute('position',v.gt.attributes.position);g.setIndex(v.gt.index);return g};
  v.g1=new THREE.Mesh(sub(),ghostMat(v.kp,'#ff4326'));v.g2=new THREE.Mesh(sub(),ghostMat(v.k,'#ffc400'));v.k2={value:0};v.g2.material=ghostMat(v.k2,'#ffc400');v.g3=new THREE.Mesh(sub(),ghostMat(v.k,'#5a1fff'));v.g1.renderOrder=v.g2.renderOrder=v.g3.renderOrder=2;v.g1.visible=v.g2.visible=v.g3.visible=false;
  for(const x of[v.terr,v.g1,v.g2,v.g3]){x.frustumCulled=false;v.g.add(x)}
  buildings(v);fence(v);v.dr=drainMesh(s,s.Z[5],v.g,false);return v}
function poseSite(v){ // put a site at the moment S.t
  const t=S.t,b0=v.s.id==='ravine'?2:0;let i=Math.min(LAST-1,Math.floor(t)),k=t-i;
  if(v.seg!==i){v.seg=i;const A=key(v,i),B=key(v,i+1),b=key(v,b0),g=v.gt,set=(g,n,a)=>g.setAttribute(n,a);
    set(g,'yA',A.y);set(g,'yB',B.y);set(g,'nA',A.n);set(g,'nB',B.n);set(g,'cA',A.c);set(g,'cB',B.c);
    const p=i<5?[A,B]:[key(v,5),key(v,5)];set(v.g1.geometry,'yA',p[0].y);set(v.g1.geometry,'yB',p[1].y);set(v.g1.geometry,'yT',b.y);set(v.g1.geometry,'nT',b.n);
    const e=key(v,5);const u=i<USGS?[A,B]:[key(v,USGS),key(v,USGS)];set(v.g2.geometry,'yA',u[0].y);set(v.g2.geometry,'yB',u[1].y);if(i>=USGS){set(v.g3.geometry,'yA',A.y);set(v.g3.geometry,'yB',B.y);set(v.g3.geometry,'yT',u[0].y);set(v.g3.geometry,'nT',u[0].n)}set(v.g2.geometry,'yT',e.y);set(v.g2.geometry,'nT',e.n)}
  v.k.value=v.kp.value=v.k2.value=k;v.g1.visible=t>b0;v.g2.visible=t>5;v.g3.visible=t>USGS;tint(v)}
function height(v,x,y){const s=v.s,c=Math.min(s.w-1,Math.max(0,Math.round(x/s.step))),r=Math.min(s.h-1,Math.max(0,Math.round(y/s.step))),i=r*s.w+c,a=key(v,v.seg).z[i],b=key(v,v.seg+1).z[i];return a+(b-a)*v.k.value}
function buildings(v){
  const s=v.s,p=[];v.bs=[];v.bc=[];
  s.bld.forEach(([f,h,y])=>{v.bs.push(p.length/3);const q=[];let cx=0,cy=0;for(let i=0;i<f.length;i+=2){cx+=f[i];cy+=f[i+1];q.push(new THREE.Vector2(f[i]-s.w*s.step/2,f[i+1]-s.h*s.step/2))}v.bc.push([cx/q.length,cy/q.length]);
    const b=y*EX-1,t=(y+h)*EX,L=q.length;
    for(let i=0;i<L;i++){const a=q[i],c=q[(i+1)%L];p.push(a.x,b,a.y,c.x,b,c.y,c.x,t,c.y,a.x,b,a.y,c.x,t,c.y,a.x,t,a.y)}
    for(const f3 of THREE.ShapeUtils.triangulateShape(q,[]))for(const j of f3)p.push(q[j].x,t,q[j].y)});
  v.bs.push(p.length/3);const g=new THREE.BufferGeometry(),col=new Float32Array(p.length);for(let i=0;i<col.length;i++)col[i]=HB[i%3];g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('color',new THREE.BufferAttribute(col,3));
  g.computeVertexNormals();v.by=Float32Array.from({length:p.length/3},(_,i)=>p[i*3+1]);v.bst=new Float32Array(s.bld.length).fill(1);
  v.bm=new THREE.Mesh(g,new THREE.MeshLambertMaterial({vertexColors:true,side:2}));v.bm.frustumCulled=false;v.g.add(v.bm)}
const HB=lin('#f7f2e6'),HR=lin('#f0361a');
function tint(v){const a=v.bm.geometry.attributes,K=a.color.array,P=a.position.array,f=S.t>5,yr=yearAt(S.t);let ch=false;
  v.s.bld.forEach(([,,y,i,d],n)=>{const hit=f&&d<900&&fut(i,yr)>=Math.max(d,1),dy=hit?Math.min(0,height(v,...v.bc[n])-y)*EX:1;
    if(Math.abs(dy-v.bst[n])<.02)return;ch=true;v.bst[n]=dy;const c=hit?HR:HB;for(let j=v.bs[n];j<v.bs[n+1];j++){K[j*3]=c[0];K[j*3+1]=c[1];K[j*3+2]=c[2];P[j*3+1]=v.by[j]+(hit?dy:0)}});
  if(ch)a.color.needsUpdate=a.position.needsUpdate=true}
// 1929 bluff edge from the USGS digitised survey map, drawn as a line of posts and rail
function fence(v){const s=v.s,p=[],W=s.w*s.step/2,H=s.h*s.step/2;for(let i=Math.max(0,s.a-4);i<s.b+4;i++){if(T.e29[i]==null||T.e29[i+1]==null)continue;const q=j=>[T.x[j]+T.nx[j]*T.e29[j]-s.x0-W,T.y[j]+T.ny[j]*T.e29[j]-s.y0-H],a=q(i),b=q(i+1);if(Math.hypot(a[0]-b[0],a[1]-b[1])>30)continue;
    const y=(T.top[i]||18)*EX,z=(T.top[i+1]||18)*EX,t=3.2;p.push(a[0],y,a[1],b[0],z,b[1],b[0],z+t,b[1],a[0],y,a[1],b[0],z+t,b[1],a[0],y+t,a[1]);if(i%2===0)p.push(a[0],0,a[1],a[0],0,a[1]+1.6,a[0],y,a[1]+1.6,a[0],0,a[1],a[0],y,a[1]+1.6,a[0],y,a[1])}
  v.old=!!p.length;if(!p.length)return;const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({color:'#0d5f6e',side:2}));m.frustumCulled=false;v.g.add(m)}
// ---- storm drains: city map lines draped on the 2023 ground, wider for bigger pipes
function drainMesh(s,Z,into,big){
  if(!DR)return[];const W=s.w*s.step,H=s.h*s.step,P=[],K=[],c0=lin('#1d4ed8'),c1=lin('#0ea5b7');
  const hz=(x,y)=>{const c=x/s.step,q=y/s.step,i=c|0,j=q|0;if(c<0||q<0||i>=s.w-1||j>=s.h-1)return null;const u=c-i,v=q-j,k=j*s.w+i;return Math.max(1.2,(Z[k]*(1-u)+Z[k+1]*u)*(1-v)+(Z[k+s.w]*(1-u)+Z[k+s.w+1]*u)*v)*EX};
  for(const[op,dia,l]of DR.p){const w=big?Math.max(5,dia/7):.7+dia/26,lift=big?14:1.6,col=op?c1:c0;
    for(let n=0;n<l.length-3;n+=2){const ax=l[n]-s.x0,ay=l[n+1]-s.y0,bx=l[n+2]-s.x0,by=l[n+3]-s.y0,L=Math.hypot(bx-ax,by-ay);if(!L)continue;const m=Math.ceil(L/(big?30:4)),ox=-(by-ay)/L*w/2,oy=(bx-ax)/L*w/2;
      let x=ax,y=ay,z=hz(ax,ay);for(let j=1;j<=m;j++){const X=ax+(bx-ax)*j/m,Y=ay+(by-ay)*j/m,q=hz(X,Y);if(z!=null&&q!=null){const a=[x-ox-W/2,z+lift,y-oy-H/2],b=[x+ox-W/2,z+lift,y+oy-H/2],c=[X-ox-W/2,q+lift,Y-oy-H/2],d=[X+ox-W/2,q+lift,Y+oy-H/2];P.push(...a,...b,...c,...c,...b,...d);for(let t=0;t<6;t++)K.push(...col)}x=X;y=Y;z=q}}}
  let g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(P,3));g.setAttribute('color',new THREE.Float32BufferAttribute(K,3));
  const mt=new THREE.MeshBasicMaterial({vertexColors:true,side:2});
  if(big){mt.onBeforeCompile=q=>{q.uniforms.uHole=hole;q.vertexShader='varying vec2 vXZ;\n'+q.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvXZ=position.xz;');q.fragmentShader='uniform vec4 uHole;varying vec2 vXZ;\n'+q.fragmentShader.replace('void main() {','void main() {'+CUT)};mt.customProgramCacheKey=()=>'cdr'}
  const a=new THREE.Mesh(g,mt),O=[],rr=big?32:s.id==='ravine'?4:6;a.frustumCulled=false;a.visible=S.drains;into.add(a);
  for(const[x,y]of DR.o){const X=x-s.x0,Y=y-s.y0,z=hz(X,Y);if(z==null)continue;const t=new THREE.OctahedronGeometry(rr).attributes.position.array;for(let i=0;i<t.length;i+=3)O.push(t[i]+X-W/2,t[i+1]+z+rr*1.6,t[i+2]+Y-H/2)}
  g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(O,3));g.computeVertexNormals();const b=new THREE.Mesh(g,new THREE.MeshLambertMaterial({color:'#3b6dff',emissive:'#1d4ed8',emissiveIntensity:.5}));b.frustumCulled=false;b.visible=S.drains;into.add(b);return[a,b]}
// ---- whole-coast walls: height shows feet of cliff edge lost. Buffers are reused so they can follow the slider
let wseg,wsm,wtop;
function initWalls(){const c=coast,at=i=>[T.x[i]+T.nx[i]*(T.edge[i]||0)-c.x0-c.w*c.step/2,T.y[i]+T.ny[i]*(T.edge[i]||0)-c.y0-c.h*c.step/2];
  wsm=T.ret.map(r=>Float32Array.from({length:N},(_,i)=>avg([-2,-1,0,1,2].map(j=>r[i+j]).map(v=>v==null?null:Math.max(0,v)))||0));wtop=Float32Array.from(T.top,v=>Math.min(v||10,60)*EX);wseg=[];
  for(let i=2;i<N-4;i++){if(!T.valid[i]||!T.valid[i+1])continue;const a=at(i),b=at(i+1);if(Math.hypot(a[0]-b[0],a[1]-b[1])<=45)wseg.push([i,a,b])}
  const n=wseg.length*18,p=new Float32Array(n*3),k=new Float32Array(n*3),red=lin('#f0361a'),yel=lin('#ffc400'),own=lin('#a03cff');
  wseg.forEach(([,a,b],s)=>{for(let l=0;l<3;l++)[a,b,b,a,b,a].forEach((q,j)=>{const o=(s*18+l*6+j)*3;p[o]=q[0];p[o+2]=q[1];k.set([red,yel,own][l],o)})});
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(p,3));g.setAttribute('color',new THREE.BufferAttribute(k,3));
  wall=new THREE.Mesh(g,new THREE.MeshBasicMaterial({vertexColors:true,side:2,transparent:true,opacity:.88,fog:false}));wall.frustumCulled=false;scene.add(wall)}
function walls(){const p=wall.geometry.attributes.position.array,t=Math.min(5,S.t),a=Math.min(4,Math.floor(t)),k=t-a,A=wsm[a],B=wsm[a+1],yr=yearAt(S.t),sh=S.t>5?share(Math.min(2100,yr)):0,s2=yr>2100?share(yr)-sh:0,U=T.u[S.mode][S.scen],SC=6;
  const red=i=>(A[i]+(B[i]-A[i])*k)*SC,yel=i=>T.pv[i]?U[i]*sh*SC:0,own=i=>T.pv[i]?U[i]*s2*SC:0;
  wseg.forEach(([i],s)=>{const g0=wtop[i],g1=wtop[i+1],r0=g0+red(i),r1=g1+red(i+1),y0=r0+yel(i),y1=r1+yel(i+1),z0=y0+own(i),z1=y1+own(i+1),o=s*54+1,v=[g0,g1,r1,g0,r1,r0,r0,r1,y1,r0,y1,y0,y0,y1,z1,y0,z1,z0];for(let j=0;j<18;j++)p[o+j*3]=v[j]});
  wall.geometry.attributes.position.needsUpdate=true}
// ---- camera: drag to turn, pinch or scroll to zoom into the point under the fingers or cursor
const MAXD=24000,MIND=45,cur={x:0,y:0,z:0,a:0,p:.5,d:9000},goal={...cur};let fly=null,lastMove=0;
function pose(s,c){const q=Math.cos(s.p)*s.d;c.position.set(s.x+Math.sin(s.a)*q,s.y+Math.sin(s.p)*s.d,s.z+Math.cos(s.a)*q);const g=ground(c.position.x,c.position.z)+5;if(c.position.y<g)c.position.y=g;c.lookAt(s.x,s.y,s.z);c.updateMatrixWorld()}
function ground(X,Z){if(V){const s=V.s,x=(X-V.g.position.x)/s.step+s.w/2,z=(Z-V.g.position.z)/s.step+s.h/2;if(x>0&&z>0&&x<s.w-1&&z<s.h-1){const c=x|0,r=z|0,u=x-c,v=z-r,i=r*s.w+c,q=s.Z[5];return Math.max(1,(q[i]*(1-u)+q[i+1]*u)*(1-v)+(q[i+s.w]*(1-u)+q[i+s.w+1]*u)*v)*EX}}
  const s=coast,x=X/s.step+s.w/2,z=Z/s.step+s.h/2,c=Math.min(s.w-2,Math.max(0,x|0)),r=Math.min(s.h-2,Math.max(0,z|0)),u=cl(x-c),v=cl(z-r),i=r*s.w+c,q=s.Z;return Math.max(1,(q[i]*(1-u)+q[i+1]*u)*(1-v)+(q[i+s.w]*(1-u)+q[i+s.w+1]*u)*v)*EX}
const dirAt=(px,py,c)=>new THREE.Vector3(px/$('stage').clientWidth*2-1,1-py/$('stage').clientHeight*2,.5).unproject(c).sub(c.position).normalize();
function hitAt(px,py,c){const o=c.position,d=dirAt(px,py,c);let t=0,q=0;for(let i=0;i<260;i++){const h=o.y+d.y*t-ground(o.x+d.x*t,o.z+d.z*t);if(h<.4){for(let j=0;j<12;j++){const m=(q+t)/2;o.y+d.y*m-ground(o.x+d.x*m,o.z+d.z*m)<.4?t=m:q=m}return new THREE.Vector3(o.x+d.x*t,o.y+d.y*t,o.z+d.z*t)}q=t;t+=Math.max(3,h*.45);if(t>60000)break}return null}
// make the ground at the centre of the screen the pivot, without moving the picture
function pivot(){fly=null;Object.assign(goal,cur);pose(cur,camG);camG.fov=cam.fov;camG.aspect=cam.aspect;camG.updateProjectionMatrix();const h=hitAt($('stage').clientWidth/2,$('stage').clientHeight/2,camG);
  if(h){const d=camG.position.distanceTo(h);if(d>MIND*.5&&d<MAXD){const v=camG.position.clone().sub(h);Object.assign(goal,{x:h.x,y:h.y,z:h.z,d,p:Math.asin(cl(v.y/d)),a:Math.atan2(v.x,v.z)});Object.assign(cur,goal)}}}
function clampG(){goal.p=Math.min(1.5,Math.max(.06,goal.p));const hx=coast.w*coast.step/2,hz=coast.h*coast.step/2,k=Math.max(.12,Math.min(1,1.25-goal.d/MAXD));goal.x=Math.max(-hx*k,Math.min(hx*k,goal.x));goal.z=Math.max(-hz*k,Math.min(hz*k,goal.z));goal.y=Math.max(0,Math.min(500,goal.y));
  // over open water, keep the shoreline within reach so a loose pinch never ends in empty sea
  if(ground(goal.x,goal.z)<2.5){let b=1e18,j=0;const ox=coast.x0+hx,oz=coast.y0+hz;for(let i=0;i<N;i+=4){const u=T.x[i]-ox-goal.x,v=T.y[i]-oz-goal.z,q=u*u+v*v;if(q<b){b=q;j=i}}b=Math.sqrt(b);const lim=goal.d*.3;if(b>lim){const f=1-lim/b;goal.x+=(T.x[j]-ox-goal.x)*f;goal.z+=(T.y[j]-oz-goal.z)*f}}
  need=true}
const scaleAt=(A,r)=>{const d=Math.max(MIND,Math.min(MAXD,goal.d*r));r=d/goal.d;goal.d=d;goal.x=A.x+(goal.x-A.x)*r;goal.y=A.y+(goal.y-A.y)*r;goal.z=A.z+(goal.z-A.z)*r};
const local=e=>{const b=$('cv').getBoundingClientRect();return[e.clientX-b.left,e.clientY-b.top]};
function slideTo(A,px,py){pose(goal,camG);const d=dirAt(px,py,camG);if(d.y>-.02)return;const t=(A.y-camG.position.y)/d.y,mx=A.x-camG.position.x-d.x*t,mz=A.z-camG.position.z-d.z*t;if(t>0&&Math.hypot(mx,mz)<goal.d*2){goal.x+=mx;goal.z+=mz}}
function controls(){const el=$('stage'),P=new Map();let trav=0,A=null,span=0,ang=0,tap=null,wt=0,wA=null;
  const two=()=>{const[a,b]=[...P.values()];return[(a[0]+b[0])/2,(a[1]+b[1])/2,Math.hypot(a[0]-b[0],a[1]-b[1]),Math.atan2(b[1]-a[1],b[0]-a[0])]};
  const grab=()=>{pivot();const n=P.size;if(n===2){const[x,y,s,g]=two();A=hitAt(x,y,camG)||new THREE.Vector3(goal.x,goal.y,goal.z);span=s;ang=g}};
  el.addEventListener('click',e=>{if(trav>9&&e.target.closest('.pin')){e.stopPropagation();e.preventDefault()}},true);
  el.addEventListener('pointerdown',e=>{if(e.target===$('cv'))$('cv').setPointerCapture(e.pointerId);const p=local(e);if(P.size>1)return;if(!P.size)trav=0;P.set(e.pointerId,p);grab();if(e.button===2||e.shiftKey)A=hitAt(...p,camG);else if(P.size===1)A=null;
    if(P.size===1){const n=performance.now();if(tap&&n-tap[2]<320&&Math.hypot(p[0]-tap[0],p[1]-tap[1])<30){const H=hitAt(...p,camG);if(H)scaleAt(H,.45),clampG();tap=null}else tap=[p[0],p[1],n]}else tap=null});
  el.addEventListener('pointermove',e=>{if(!P.has(e.pointerId))return;const o=P.get(e.pointerId),p=local(e);trav+=Math.hypot(p[0]-o[0],p[1]-o[1]);P.set(e.pointerId,p);
    if(P.size===1){if(A)slideTo(A,...p);else{const k=3.6/$('stage').clientHeight;goal.a-=(p[0]-o[0])*k;goal.p+=(p[1]-o[1])*k*.7}}
    else{const[x,y,s,g]=two();let w=g-ang;w=Math.atan2(Math.sin(w),Math.cos(w));scaleAt(A,span/Math.max(8,s));const c=Math.cos(w),n=Math.sin(w),dx=goal.x-A.x,dz=goal.z-A.z;goal.a+=w;goal.x=A.x+dx*c+dz*n;goal.z=A.z-dx*n+dz*c;span=Math.max(8,s);ang=g;clampG();slideTo(A,x,y)}
    clampG()});
  const up=e=>{if(P.delete(e.pointerId)&&P.size)grab();if(P.size===1)A=null};el.addEventListener('pointerup',up);el.addEventListener('pointercancel',up);
  el.addEventListener('contextmenu',e=>e.preventDefault());
  for(const n of['gesturestart','gesturechange'])el.addEventListener(n,e=>e.preventDefault());
  el.addEventListener('wheel',e=>{if(e.deltaY>0&&goal.d>=MAXD*.99)return;e.preventDefault();const n=performance.now(),p=local(e);if(fly||n-wt>220){if(fly||Math.abs(cur.d/goal.d-1)<.02)pivot();pose(goal,camG);wA=hitAt(...p,camG)}wt=n;const u=e.deltaMode===1?16:e.deltaMode===2?400:1,q=Math.max(-160,Math.min(160,e.deltaY*u));scaleAt(wA||goal,Math.exp(q*(e.ctrlKey?.009:.0016)));clampG()},{passive:false});
  el.addEventListener('keydown',e=>{const m={ArrowLeft:['a',-.12],ArrowRight:['a',.12],ArrowUp:['p',.08],ArrowDown:['p',-.08]}[e.key];if(m||e.key==='+'||e.key==='='||e.key==='-'){e.preventDefault();if(fly)pivot();if(m)goal[m[0]]+=m[1];else scaleAt(goal,e.key==='-'?1.3:.77);clampG()}})}
function flyTo(v,now){if(now||still){Object.assign(cur,v);Object.assign(goal,v);fly=null;need=true;return}
  const f={...cur};let da=v.a-f.a;da=Math.atan2(Math.sin(da),Math.cos(da));const run=Math.hypot(v.x-f.x,v.z-f.z),L=Math.log(v.d/f.d);fly={t0:performance.now(),ms:Math.min(2600,900+run*.18+Math.abs(L)*260),f,v,da,L,bump:Math.min(1.6,run/(2.2*Math.max(v.d,f.d)))}}
function moveCam(now,dt){
  if(fly){const{f,v,da,L,bump,t0,ms}=fly,u=Math.min(1,(now-t0)/ms),k=u*u*u*(u*(u*6-15)+10),b=Math.abs(L)>.7,d0=f.d*Math.exp(L*k),m=b?(d0-f.d)/(v.d-f.d):k;
    cur.x=f.x+(v.x-f.x)*m;cur.y=f.y+(v.y-f.y)*m;cur.z=f.z+(v.z-f.z)*m;cur.a=f.a+da*k;cur.p=f.p+(v.p-f.p)*k;cur.d=Math.min(MAXD,d0*Math.exp((b?0:bump)*Math.sin(Math.PI*k)));if(u>=1){Object.assign(cur,v);fly=null}Object.assign(goal,cur);need=true}
  else{const e=still?1:1-Math.exp(-dt*13);let m=0;for(const k of['x','y','z','a','p','d']){const q=goal[k]-cur[k];if(q){cur[k]+=q*e;m=Math.max(m,Math.abs(q)/(k==='a'||k==='p'?1:cur.d))}}
    if(m>2e-5)need=true;else if(m)Object.assign(cur,goal)}
  if(!need)return;lastMove=now;pose(cur,cam);cam.near=Math.max(2,Math.min(60,cur.d*.02));cam.updateProjectionMatrix();scene.fog.near=Math.max(2600,cur.d*2.2);scene.fog.far=scene.fog.near*3.2;
  const o=cl((cur.d-1900)/2300);wall.visible=o>0;wall.material.opacity=.88*o;if(cout){cout.visible=S.drains&&cur.d>2400;cdr.visible=S.drains&&cur.d>1500}}
// ---- detail follows the camera
const homeV=()=>{const q=cam.aspect<1?[-7000,10500,11500,-200,0,1300]:[-7600,5600,4300,500,0,300];return fromXYZ(...q)};
function fromXYZ(x,y,z,tx,ty,tz){const dx=x-tx,dy=y-ty,dz=z-tz,d=Math.hypot(dx,dy,dz);return{x:tx,y:ty,z:tz,d,p:Math.asin(dy/d),a:Math.atan2(dx,dz)}}
function siteV(id){const[w,h,st,,,t]=DIM[id],W=w*st,H=h*st,p=cam.aspect<1?1.25:1,top=Math.min(260,t*EX),[mx,mz]=mid(id),q=p*(1+top/900);
  const l=id==='ravine'?[-W*.62*p,W*.72*p+top*.4,H*.3*p,W*.1,top*.35,-H*.02]:id==='lindamar'?[-W*.62*p,W*.36*p,-H*.5*p,W*.04,0,H*.04]:ABS.has(id)?[-W*1.05*q-120,W*.4*q+top*.75,H*.36*q,0,top*.42,H*.03]:[-W*.86*p,W*.42*p,H*.4*p,-W*.04,0,H*.04];
  return fromXYZ(l[0]+mx,l[1],l[2]+mz,l[3]+mx,l[4],l[5]+mz)}
function wanted(){ // which close-up covers the ground being looked at
  if(cur.d>(S.place==='coast'?3300:4300))return'coast';let best='coast',bv=1e9;
  for(const id in DIM){const[w,h,st]=DIM[id],[mx,mz]=mid(id),W=w*st/2,H=h*st/2,ox=Math.max(0,Math.abs(cur.x-mx)-W),oz=Math.max(0,Math.abs(cur.z-mz)-H);if(Math.hypot(ox,oz)>260+cur.d*.25)continue;if(id==='ravine'&&(cur.d>820||Math.hypot(cur.x-mx,cur.z-mz)>190))continue;
    let s=Math.hypot(ox,oz)*3+Math.abs(cur.z-mz)/H*200;if(id==='ravine')s-=400;if(id===S.place)s-=60;if(s<bv){bv=s;best=id}}
  return best}
let loading=null,pend=null;
async function loadSite(id){if(cache[id])return cache[id];const s=await getJ(id+'.json');let p=null;s.Z=[];for(const k of EP){const d=await inflate(s.z[k],Int16Array);if(p)for(let i=0;i<d.length;i++)d[i]+=p[i];p=d;s.Z.push(Float32Array.from(d,v=>v<27?v*.05-.7:v*.05))}
  // north of Pacifica, building distance counts from the USGS cliff edge, which sits higher and farther back than the edge tracked here
  if(s.abs)for(const b of s.bld)if(b[4]<900&&b[3]<M)b[4]-=T.toff[b[3]];
  s.ROAD=await inflate(s.road,Uint8Array);s.TI=await inflate(s.ti,Uint16Array);if(!s.abs){for(let i=0;i<s.TI.length;i++)s.TI[i]+=M;for(const b of s.bld)b[3]+=M;s.a+=M;s.b+=M}s.z=null;return cache[id]=s}
const tick=()=>new Promise(r=>setTimeout(r,0));
async function detail(id){ // bring in fine terrain for one stretch, a slice at a time so the picture keeps moving
  if(loading===id||V&&V.s.id===id&&!loading)return;loading=id;
  if(id==='coast'){loading=null;return}
  $('wait').textContent='Loading detail';$('wait').hidden=false;let v=null;
  try{const s=await loadSite(id);if(loading!==id)return;await tick();v=makeSite(s);const i=Math.min(LAST-1,Math.floor(S.t));for(const k of new Set([i,i+1,5,0,...(i>=USGS?[USGS]:[])])){if(loading!==id){disposeV(v);return}key(v,k);await tick()}
    if(loading!==id){disposeV(v);return}
    const o=V;V=v;poseSite(v);scene.add(v.g);$('wait').hidden=true;loading=null;refresh();
    const t0=performance.now();v.fadeIn=now=>{const u=still?1:Math.min(1,(now-t0)/420);v.fade.value=u;need=true;if(u===1){v.fadeIn=null;const[w,h,st]=DIM[id],m=v.g.position;hole.value.set(m.x-w*st/2+st,m.x+(w/2-1.5)*st,m.z-h*st/2+st,m.z+(h/2-1.5)*st);if(o)disposeV(o)}};
    warm(v)}
  catch(e){console.error(e);if(loading===id){loading=null;failed=performance.now();$('wait').textContent='Detail did not load. Move the view to try again.';setTimeout(()=>{if(!loading)$('wait').hidden=true},3000)}}}
let failed=-1e9;
async function warm(v){for(let i=0;i<=LAST;i++){await new Promise(r=>setTimeout(r,30));if(v.dead)return;const gen=v.gen;key(v,i);if(gen!==v.gen)i=5}}
let lastPick=0;
function follow(now){if(fly&&fly.id)return;if(now-lastPick<160)return;lastPick=now;const w=wanted();if(w!==S.place){S.place=w;ui();centre($('places'),$('p-'+w),true);refresh()}
  if(w!=='coast'&&now-failed>3000&&!(V&&V.s.id===w))detail(w)}
function openPlace(id,now){S.place=id;ui();centre($('places'),$('p-'+id),true);if(id==='coast')loading=null;flyTo(id==='coast'?homeV():siteV(id),now);if(fly)fly.id=id;if(id!=='coast')detail(id);refresh()}
// ---- time: S.goal is where the slider is, S.t eases after it
const yearAt=t=>{const i=Math.min(LAST-1,Math.max(0,Math.floor(t)));return EPT[i]+(EPT[i+1]-EPT[i])*(t-i)};
const atStop=()=>Math.abs(S.t-Math.round(S.t))<.004;
const yText=()=>atStop()?STOPS[Math.round(S.t)][2]:''+Math.floor(yearAt(S.t)+.001);
let lastStat=0,dirtyStat=false,drag=false;
function applyT(now){const yr=yearAt(S.t);sea.position.y=(1+slrAt(yr)*.3048)*EX;if(V)poseSite(V);if(cur.d>1900)walls();else wall.stale=true;
  $('yr').textContent=yText();const sl=$('sl'),i=Math.round(S.goal);sl.style.setProperty('--t',S.t/LAST);sl.setAttribute('aria-valuenow',S.goal.toFixed(2));sl.setAttribute('aria-valuetext',Math.floor(yearAt(S.goal)+.001)+(S.goal>USGS+.004?', our own projection beyond USGS':S.goal>5?', projected from USGS':', measured'));dirtyStat=true;need=true}
function loop(now){requestAnimationFrame(loop);const dt=Math.min(.05,(now-(loop.p||now))/1000);loop.p=now;
  if(playing&&!drag){S.goal=Math.min(LAST,S.goal+dt/1.15);if(S.goal>=LAST)stop()}
  if(S.t!==S.goal){const q=S.goal-S.t;S.t=playing&&!drag&&Math.abs(q)<.1||still||Math.abs(q)<.0015?S.goal:S.t+q*(1-Math.exp(-dt*16));applyT(now)}
  if(dirtyStat&&(now-lastStat>140||S.t===S.goal)){lastStat=now;stats();if(S.t===S.goal&&!playing){strip();dirtyStat=false}}
  moveCam(now,dt);follow(now);if(V&&V.fadeIn)V.fadeIn(now);
  if(need){need=false;if(wall.stale&&wall.visible){wall.stale=false;walls()}R.render(scene,cam);placePins();placeLabs()}}
function setT(t,jump){S.goal=Math.max(0,Math.min(LAST,t));if(jump){S.t=S.goal;applyT()}}
function slider(){const el=$('sl');let was=false;const at=e=>{const b=$('track').getBoundingClientRect();return Math.max(0,Math.min(LAST,(e.clientX-b.left)/b.width*LAST))};
  el.addEventListener('pointerdown',e=>{el.setPointerCapture(e.pointerId);drag=true;el.classList.add('on');setT(at(e))});
  el.addEventListener('pointermove',e=>{if(drag)setT(at(e))});
  const up=()=>{if(!drag)return;drag=false;el.classList.remove('on');const r=Math.round(S.goal);if(Math.abs(S.goal-r)<.14)setT(r);if(S.goal>=LAST)stop()};
  el.addEventListener('pointerup',up);el.addEventListener('pointercancel',up);
  el.addEventListener('keydown',e=>{const k={ArrowRight:1,ArrowUp:1,ArrowLeft:-1,ArrowDown:-1}[e.key];let t=k?(k>0?Math.floor(S.goal+1.001):Math.ceil(S.goal-1.001)):e.key==='Home'?0:e.key==='End'?LAST:null;if(t==null)return;e.preventDefault();stop();setT(t)})}
const LABS=[[2970,403,'Flagged spot'],[3013.8,379,'48-inch drain ends']];
function placeLabs(){const on=V&&V.s.id==='ravine'&&S.place==='ravine'&&cur.d<900;$('labs').hidden=!on;if(!on)return;const s=V.s,v=new THREE.Vector3(),w=$('stage').clientWidth,h=$('stage').clientHeight;
  [...$('labs').children].forEach((b,n)=>{const[x,y]=LABS[n],c=Math.round(x-s.x0),q=Math.round(y-s.y0);v.set(c-s.w/2+V.g.position.x,s.Z[5][q*s.w+c]*EX+(n?12:2),q-s.h/2+V.g.position.z).project(cam);const X=(v.x+1)/2*w,Y=(1-v.y)/2*h;b.style.transform=`translate(${Math.min(w-b.offsetWidth-6,Math.max(6,X-b.offsetWidth/2))}px,${Y-34-(n?26:0)}px)`;b.style.visibility=v.z<1&&Y>60&&Y<h&&(n===0||S.drains)?'visible':'hidden'})}
const PINS=[['funston',100],['dalycity',480],['mussel',680],['esplanade',M+172],['beachblvd',M+335],['rockaway',M+648],['lindamar',M+835]];
function placePins(){const on=S.place==='coast'&&cur.d>3000;$('pins').hidden=!on;if(!on)return;const v=new THREE.Vector3(),w=$('stage').clientWidth,h=$('stage').clientHeight,used=[];
  [...$('pins').children].forEach((b,n)=>{const i=PINS[n][1];v.set(T.x[i]+500-coast.x0-coast.w*coast.step/2,250,T.y[i]-coast.y0-coast.h*coast.step/2).project(cam);let x=(v.x+1)/2*w,y=(1-v.y)/2*h;x=Math.min(w-b.offsetWidth-8,Math.max(8,x));
    for(const u of used)if(Math.abs(y-u[1])<40&&x<u[0]+u[2]+6&&u[0]<x+b.offsetWidth+6)y=u[1]+40;if(w>600||[0,2,4,6].includes(n))used.push([x,y,b.offsetWidth]);b.style.transform=`translate(${x}px,${y}px)`;b.style.visibility=(w>600||[0,2,4,6].includes(n))&&v.z<1&&y>90&&y<h-44?'visible':'hidden'})}

// ---- page
const press=(el,v)=>el.setAttribute('aria-pressed',v);
function ui(){
  [...$('places').children].forEach((b,i)=>press(b,PLACES[i][0]===S.place));
  [...$('scen').children].forEach((b,i)=>press(b,Object.keys(SLR)[i]===S.scen));
  [...$('mode').children].forEach((b,i)=>press(b,Object.keys(MODE)[i]===S.mode));press($('dr'),S.drains);$('dr').parentNode.parentNode.hidden=!hasD()}
const ft=m=>Math.round(m*FT);
const hasD=()=>S.place==='coast'||RANGE[S.place][1]>M||S.place==='mussel';
function refresh(){if(!coast)return;if(R)applyT();stats();dirtyStat=false;strip();bars();ui()}
function stats(){
  const t=S.t,f=t>5.004,y=Math.floor(yearAt(t)+.001),[a,b]=RANGE[S.place],zone=S.place==='coast'?PAC:[a,b],lab=f?'2023':yText();
  $('src').textContent=t>USGS+.004?'Our own projection. USGS stops at 2100':f?'Projection based on USGS':!atStop()?'Blended between two surveys':S.place==='coast'?'Measured loss since 1997':'Measured by aerial laser';
  const lo=Math.min(4,Math.floor(Math.min(t,5))),kf=Math.min(t,5)-lo,E=kf<.004?T.ret[lo]:kf>.996?T.ret[lo+1]:T.ret[lo].map((v,i)=>v==null||T.ret[lo+1][i]==null?null:v+(T.ret[lo+1][i]-v)*kf),old=V&&V.old,yF=f?yearAt(t):0;
  const kk=[];if(S.place==='coast'){if(t>=.004)kk.push(['#f0361a','Edge lost since 1997']);if(f)kk.push(['#ffc400','Projected loss to '+Math.min(y,2100)]);if(t>USGS+.004)kk.push(['#a03cff','Our own projection'])}
  else{if(old)kk.push(['#0d5f6e;box-shadow:0 0 0 1px #fff','Bluff edge in 1929']);if(t>(S.place==='ravine'?2:0))kk.push(['#ff6a4d',`Land lost since ${S.place==='ravine'?2009:1997}`]);if(f)kk.push(['#ffd23f','Projected loss to '+Math.min(y,2100)]);if(t>USGS+.004)kk.push(['#a03cff','Our own projection']);if(f)kk.push(['#f0361a','Building in path'])}
  if(S.drains&&hasD())kk.push(['#1d4ed8','Storm drain'],['#0ea5b7','Gutter or open channel'],['#3b6dff;border-radius:50%','Drain outlet']);
  if(t<.004&&S.place!=='ravine')kk.push(['#c98f4e','Starting point, before the 1997–98 storms']);
  $('key').innerHTML=kk.map(k=>`<span><i style="background:${k[0]}"></i>${k[1]}</span>`).join('');
  const low=S.place==='rockaway'||S.place==='lindamar',nm=S.place==='coast'?'Pacifica’s northern bluffs':PLACES.find(p=>p[0]===S.place)[1],st=[],gt=Math.max(2,Math.min(t,5)),g0=Math.min(4,Math.floor(gt));
  const rr=E.slice(zone[0],zone[1]).filter(v=>v!=null),m=avg(rr)||0,mx=Math.max(...rr,0);
  const cst=S.place==='coast',sum=(z,t)=>avg(E.slice(z[0],z[1]))||0,fz=(z,m)=>avg([...Array(z[1]-z[0])].map((_,i)=>T.pv[z[0]+i]?fut(z[0]+i,yF,m):null))||0;
  if(cst&&t>=.004){st.push([`${ft(sum(FAST))} ft`,'',`average edge lost at north Fort Funston, 1997 to ${lab}.`],[`${ft(sum(PAC))} ft`,'',`average edge lost at Pacifica’s northern bluffs in the same years.`]);
    if(f)st.push([`${ft(fz(FAST))} ft`,'n',`further average loss at north Fort Funston by ${y}.`],[`${ft(fz(PAC))} ft`,'n',`further average loss at Pacifica’s northern bluffs by ${y}.`],[''+inPath(yF,S.mode),'n','of today’s buildings in the path along the whole coast.'])}
  else if(S.place==='ravine'){if(t<1.996)st.push(['No data yet','','The 1997 and 1998 flights covered only the ocean end of this ravine. Its record starts in 2009.']);
    else if(t<2.004)st.push(['Oct 2009','','First survey of the whole ravine. Step forward to see what fell in.']);
    else st.push([(Math.round((GULLY[g0]+(GULLY[g0+1]-GULLY[g0])*(gt-g0))/100)*100).toLocaleString('en-US')+' yd³','',`of ground lost inside the ravine, 2009 to ${lab}.`],[(gt<2.996+0?Math.round(35*(gt-2)):gt<4?Math.round(35+3*(gt-3)):38)+' ft','','deepest drop, on the slope beside the flagged spot.'],['1 in 5','','parts of the steep ground near the drain fell more than 3 ft by 2023. On steep slopes elsewhere it was about 1 in 100.']);
    if(f)st.push(['Not projected','n','The USGS model covers wave erosion only, so future growth of the ravine itself is not shown.'])}
  else if(low){st.push(['Low shore','','Sand comes and goes here, so there is no steady cliff edge to track.']);if(f)st.push([`+${slrAt(yF).toFixed(1)} ft`,'n',`sea level above today by ${y}, the main change shown here.`])}
  else if(t<.004)st.push(['0 ft','','October 1997, just before the El Niño storms.']);
  else if(m*FT<-4)st.push([`${ft(-m)} ft`,'o',`seaward, on average, along ${nm} since 1997. Rock added to the old landfill’s revetment and an active landslide both sit on this shore.`]);
  else{const near=Math.abs(m*FT)<4;st.push([near?'Little change':`${ft(m)} ft`,'',near?`in the average edge along ${nm} since 1997. This is within survey error.`:`average edge lost along ${nm}, 1997 to ${lab}.`]);if(mx*FT>8)st.push([`${ft(mx)} ft`,'','lost at the worst single spot.']);const o9=avg(T.e29.slice(zone[0],zone[1]).map((v,i)=>v==null?null:T.edge[zone[0]+i]-v));if(o9&&t>4.004)st.push([`${ft(o9)} ft`,'o','average since the 1929 survey map.'])}
  if(f&&!low&&!cst&&S.place!=='ravine'){const L=[],o=S.mode==='none'?'hold':'none',L0=[];for(let i=zone[0];i<zone[1];i++)if(T.pv[i]){L.push(fut(i,yF));L0.push(fut(i,yF,o))}
    st.push([`${ft(avg(L)||0)} ft`,'n',`further average loss by ${y}, or ${ft(avg(L0)||0)} ft ${o==='hold'?'if today’s protection holds':'with no protection'}.`]);const n=inPath(yF,S.mode,a,b);st.push([''+n,'n',`of today’s buildings in the path.`])}
  if(t>USGS+.004&&!low&&S.place!=='ravine'){const q=w=>avg([...Array(zone[1]-zone[0])].map((_,i)=>T.pv[zone[0]+i]?T.u[S.mode][S.scen][zone[0]+i]*share(yF,S.scen,w):null))||0,R5=m=>Math.round(m*FT/10)*10;st.push([`${R5(q('lo'))} to ${R5(q('hi')).toLocaleString('en-US')} ft`,'p',`is the range of our models for ${cst?'Pacifica’s northern bluffs':'this stretch'} by ${y}, at this sea level.`])}
  const late=t>USGS+.004?1:0;if($('slh').textContent.endsWith(late?'2100':'2200')){$('slh').textContent='Sea level by '+(late?2200:2100);[...$('scen').children].forEach((b,i)=>b.textContent=Object.values(SLR)[i][late])}
  $('stats').innerHTML=st.map(s=>`<div><div class="big ${s[1]}">${s[0]}</div><p>${s[2]}</p></div>`).join('');
  $('opts').classList.toggle('off',!f);}
function strip(){
  const sv=$('strip'),W=sv.clientWidth,H=300,B=H-46,f=S.t>5.004,y=Math.floor(yearAt(S.t)+.001),X=i=>i/(N-1)*W;
  const ms=i=>{const v=avg([-3,-2,-1,0,1,2,3].map(j=>T.ret[5][i+j]));return T.valid[i]&&v?Math.max(0,v)*FT:0},yy=f?y:2050;
  const yq=f?yearAt(S.t):2050,A=[],P=[],Q=[];for(let i=0;i<N;i++){A.push(ms(i));P.push(fut(i,yq)*FT);Q.push(fut(i,Math.min(yq,2100))*FT)}
  const mx=Math.max(...A.map((v,i)=>v+P[i]))*1.12,Y=v=>B-v/mx*(B-22),path=(lo,hi)=>'M'+hi.map((v,i)=>`${X(i).toFixed(1)},${Y(v).toFixed(1)}`).join('L')+'L'+lo.map((v,i)=>`${X(i).toFixed(1)},${Y(v).toFixed(1)}`).reverse().join('L')+'Z',z=A.map(()=>0),su=A.map((v,i)=>v+P[i]),s1=A.map((v,i)=>v+Q[i]);
  const tick=mx>1300?500:mx>450?200:mx>220?100:50;let g='';for(let t=tick;t<mx;t+=tick)g+=`<path d="M0 ${Y(t)}H${W}" stroke="#2f7480"/><text x="${W}" y="${Y(t)-5}" text-anchor="end">${t} ft</text>`;
  const nar=W<640,L=nar?[[70,'Fort Funston'],[480,'Daly City'],[M+130,'N. Pacifica'],[M+648,'Rockaway']]:[[70,'Fort Funston'],[260,'Olympic Club'],[480,'Daly City cliffs'],[680,'Mussel Rock'],[M+130,'Pacifica northern bluffs'],[M+335,'Beach Boulevard'],[M+540,'Mori Point'],[M+648,'Rockaway'],[M+835,'Linda Mar'],[M+1080,'San Pedro headland']];
  const anc=i=>X(i)<40?'start':'middle';
  sv.innerHTML=g+`${yy>2100?`<path d="${path(s1,su)}" fill="#c58bff"/>`:""}<path d="${path(A,s1)}" fill="#ffd23f"/><path d="${path(z,A)}" fill="#ff6a4d"/><path d="M0 ${B}H${W}" stroke="#f6f1e4"/>`+L.map(([i,t],n)=>`<path d="M${X(i)} ${B}v6" stroke="#f6f1e4"/><text x="${Math.max(nar&&!n?0:X(i),0)}" y="${B+(n%2?40:22)}" text-anchor="${nar&&!n?'start':anc(i)}">${t}</text>`).join('');
  $('stripnote').innerHTML=`North is on the left, and the strip covers about 12 miles of shoreline. <span style="color:var(--lost)">■</span> Feet of cliff edge lost from 1997 to 2023. <span style="color:var(--next)">■</span> Projected further loss by ${Math.min(yy,2100)}.${yy>2100?` <span style="color:var(--own)">■</span> Our own projection from 2100 to ${yy}.`:''} Low beaches have no projection, and places where the edge moved seaward show as zero.`}
function bars(){const Q=[2030,2050,2075,2100,2125,2150,2200].map(y=>[y,inPath(y,'hold'),inPath(y,'none')]),mx=Math.max(...Q.map(q=>q[2]),1);
  $('bars').innerHTML=Q.map(q=>`${q[0]===2125?'<p class="note split">After 2100, our own projection</p>':''}<div class="bar"><span style="padding:0;font-size:17px">${q[0]}</span><div>${[[q[1],'next'],[q[2],'lost']].map(([v,c])=>`<div><div style="width:${v/mx*84}%;background:var(--${c})"></div><span>${v}</span></div>`).join('')}</div></div>`).join('')}
function centre(p,b,smooth){p.scrollTo({left:b.getBoundingClientRect().left-p.getBoundingClientRect().left+p.scrollLeft-p.clientWidth/2+b.offsetWidth/2,behavior:smooth&&!still?'smooth':'auto'})}
function stop(){playing=0;$('pi').setAttribute('d','M5 2l13 8-13 8z');$('play').setAttribute('aria-label','Play through the years')}
$('play').onclick=()=>{if(playing)return stop();$('pi').setAttribute('d','M4 2h4v16H4zM12 2h4v16h-4z');$('play').setAttribute('aria-label','Pause');if(S.goal>=LAST)setT(0,true);playing=1};
const redo=()=>{stop();if(V){V.keys.length=Math.min(V.keys.length,6);V.gen=(V.gen||0)+1;V.seg=-1}if(S.goal<=5.004)setT(8);refresh();if(V)warm(V)};
$('places').innerHTML=PLACES.map(p=>`<button class="chip" id="p-${p[0]}">${p[1]}</button>`).join('');[...$('places').children].forEach((b,i)=>b.onclick=()=>openPlace(PLACES[i][0]));
const pc=i=>i/LAST*100+'%';
$('track').innerHTML=[['m',0,5,'Measured'],['u',5,USGS,'USGS projection'],['o',USGS,LAST,'Our own']].map(([c,p,q,t])=>`<span class="seg ${c}" style="left:${pc(p)};width:${pc(q-p)}"><em>${t}</em></span>`).join('')+STOPS.map((s,i)=>`<i class="${[0,5,8,13,17].includes(i)?'k':''}${i===USGS?' end':''}" style="left:${pc(i)}"><b>${s[2]}</b></i>`).join('');
$('scen').innerHTML=Object.entries(SLR).map(([k,v])=>`<button class="chip" id="c-${k}">${v[0]}</button>`).join('');[...$('scen').children].forEach((b,i)=>b.onclick=()=>{S.scen=Object.keys(SLR)[i];redo()});
$('mode').innerHTML=Object.entries(MODE).map(([k,v])=>`<button class="chip" id="m-${k}">${v}</button>`).join('');[...$('mode').children].forEach((b,i)=>b.onclick=()=>{S.mode=Object.keys(MODE)[i];redo()});
$('dr').onclick=()=>{S.drains=!S.drains;for(const m of[cdr,...(V?V.dr:[])])if(m)m.visible=S.drains;refresh()};
$('labs').innerHTML=LABS.map(l=>`<span class="pin lab">${l[2]}</span>`).join('');
$('pins').innerHTML=PINS.map(p=>`<button class="pin">${PLACES.find(q=>q[0]===p[0])[1]}</button>`).join('');[...$('pins').children].forEach((b,i)=>b.onclick=()=>openPlace(PINS[i][0]));
const A=(u,t)=>`<a href="${u}">${t}</a>`;
$('ev').innerHTML=[['1929','Surveyors map the bluff edge. The northern bluffs stood about 230 feet farther seaward than in 2023. '+A('https://pubs.usgs.gov/of/2007/1112/','USGS')],['1998','El Niño storms undermined seven of the twelve bluff-top homes built on Esplanade in 1949. Ten were condemned and torn down. '+A('https://www.usgs.gov/publications/sea-cliff-erosion-pacifica-california-caused-1997-98-el-nino-storms','USGS')],
['2002–10','The largest slide near Fort Funston sent nearly 15,000 cubic yards onto the beach. '+A('https://www.usgs.gov/media/images/and-after-images-landslide-fort-funston-cliff','USGS')],
['2003, 2007','The bluff west of Northridge Drive in Daly City slid twice. Debris ran up to 950 feet downhill and 300 feet into the ocean. '+A('https://www.usgs.gov/publications/terrestrial-lidar-investigation-december-2003-and-january-2007-activations-northridge','USGS')],
['2009–10','The upper bluff at 360 Esplanade lost 15 to 25 feet in under two months. '+A('https://documents.coastal.ca.gov/reports/2017/3/w12b-3-2017.pdf','Coastal Commission')],
['Jan 2016','Bluff failures at 380 Esplanade cut the edge back about 17 feet. '+A('https://documents.coastal.ca.gov/reports/2017/3/w12b-3-2017.pdf','Coastal Commission')],
['Jan 2017','The condemned 20-unit building at 310 Esplanade was demolished, the last of three. '+A('https://abc7news.com/post/crews-demolish-condemned-pacifica-apartment-complex/1728963/','ABC7')],
['2019','Storms broke the drain pipe hung over the bluff at 200 to 224 Palmetto Avenue. A ravine formed below the break. '+A('https://documents.coastal.ca.gov/reports/2022/3/F12a/F12a-3-2022-report.pdf','Coastal Commission')],
['Nov 2026','Storm waves and king tides undercut the ViewPointe at Seaside mobile home park off Palmetto Avenue. Fourteen homes were red-tagged. '+A('https://sfist.com/2026/11/30/pacifica-orders-14-homes-evacuated-as-king-tides-erode-coastal-bluffs/','SFist')]].map(e=>`<li><b>${e[0]}</b><span>${e[1]}</span></li>`).join('');
ui();
(async()=>{try{coast=await getJ('coast.json');T=coast.tr;DR=await getJ('drains.json').catch(()=>null);const z=await inflate(coast.z,Int16Array);coast.Z=Float32Array.from(z,v=>v/20);coast.CLS=await inflate(coast.cls,Uint8Array);
  initGL();controls();slider();const ro2=new ResizeObserver(strip);ro2.observe($('strip'));const h=location.hash.slice(1);$('wait').hidden=true;openPlace(RANGE[h]?h:'coast',true);requestAnimationFrame(loop)}
  catch(e){console.error(e);$('wait').textContent=coast?'This browser could not start 3D graphics. The charts below still work.':'The terrain did not load. Reload the page to try again.';if(coast)refresh()}})();
}
