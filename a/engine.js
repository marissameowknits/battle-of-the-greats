/* 3D engine: materials, fighters, lighting and the camera look. Needs THREE. */
const U=12.4; // game units per decimetre of model
const D2R=Math.PI/180,V3=(x,y,z)=>new THREE.Vector3(x,y,z);
const ENG={q:1,ready:false};
/* ---------- small procedural texture tools ---------- */
const H3=(()=>{const p=new Float32Array(65536);let s=1234567;for(let i=0;i<65536;i++){s=(s*16807)%2147483647;p[i]=s/2147483647}return p})();
function tnoise(x,y,n){const X=Math.floor(x),Y=Math.floor(y),f=x-X,g=y-Y,u=f*f*(3-2*f),v=g*g*(3-2*g),h=(a,b)=>H3[(((a%n+n)%n)*131+((b%n+n)%n)*7919+n*17)&65535];return (h(X,Y)*(1-u)+h(X+1,Y)*u)*(1-v)+(h(X,Y+1)*(1-u)+h(X+1,Y+1)*u)*v}
const tfbm=(u,v,n,o=4)=>{let a=.5,r=0;for(let i=0;i<o;i++){r+=a*tnoise(u*n,v*n,n);n*=2;a*=.5}return r};
function heightTex(N,h){const H=new Float32Array(N*N);for(let y=0;y<N;y++)for(let x=0;x<N;x++)H[y*N+x]=h(x/N,y/N);return H}
/* normal in rg, height in b */
function packN(H,N,s,out,o=0){for(let y=0;y<N;y++)for(let x=0;x<N;x++){const i=y*N+x,dx=(H[y*N+(x+1)%N]-H[y*N+(x+N-1)%N])*s,dy=(H[((y+1)%N)*N+x]-H[((y+N-1)%N)*N+x])*s,k=o+i*4;out[k]=128-Math.max(-1,Math.min(1,dx))*127;out[k+1]=128-Math.max(-1,Math.min(1,dy))*127;out[k+2]=Math.max(0,Math.min(255,H[i]*255));out[k+3]=255}}
function detailArray(){const N=256,L=9,d=new Uint8Array(N*N*4*L),S=Math.sin,P=Math.PI*2,A=Math.abs;
 const f=[(u,v)=>{const c=tfbm(u,v,48,2),p=tnoise(u*90,v*90,90);return .5+.3*c-.4*(p>.72?p-.72:0)*3+.12*tnoise(u*24,v*24,24)}, // skin
 (u,v)=>{const a=S(u*P*32+S(v*P*32)*.6),b=S((u+v)*P*32);return .5+.2*a*b+.24*(tfbm(u,v,64,2)-.4)}, // wool
 (u,v)=>{const k=40,x=u*k,y=v*k,o=(Math.floor(x)+Math.floor(y))%2;return .35+.4*(o?A(S(x*Math.PI)):A(S(y*Math.PI)))+.3*(tnoise(u*k,v*6,k)-.5)}, // linen
 (u,v)=>{let m=9,m2=9;const k=26,X=Math.floor(u*k),Y=Math.floor(v*k);for(let i=-1;i<2;i++)for(let j=-1;j<2;j++){const a=X+i,b=Y+j,q=((a%k+k)%k)*31+((b%k+k)%k)*977,px=a+H3[q&65535],py=b+H3[(q+5)&65535],r=Math.hypot(u*k-px,v*k-py);if(r<m){m2=m;m=r}else if(r<m2)m2=r}return .3+.6*Math.min(1,(m2-m)*1.8)+.15*tfbm(u,v,8,3)}, // leather
 (u,v)=>.5+.28*(tnoise(u*4,v*200,200)-.5)+.3*(tfbm(u,v,10,3)-.45)-(tnoise(u*30,v*30,30)>.86?.12:0), // brushed metal
 (u,v)=>{const k=18,y=v*k,r=Math.floor(y),x=u*k+(r%2)*.5,fx=x-Math.floor(x)-.5,fy=y-r;const q=Math.hypot(fx*1.7,fy-.25);return q<.8?.95-q*.75:.12}, // scales
 (u,v)=>{const w=S(u*P*90)*.06,a=S(u*P*4)*S(v*P*4),b=A(S((u+v)*P*4))*A(S((u-v)*P*4));return .5+w+(a*b>.18?.22:0)+.05*S(v*P*60)}, // brocade silk
 (u,v)=>{const g=tnoise(u*8,v*2,8)*5+u*22;return .5+.35*(g-Math.floor(g)-.5)+.2*(tnoise(u*120,v*8,120)-.5)}, // wood
 ()=>.5],st=[2.2,2.6,2.2,2.4,2.2,3.4,2.4,1.8,0];
 for(let i=0;i<L;i++)packN(heightTex(N,f[i]),N,st[i],d,N*N*4*i);
 const t=new THREE.DataArrayTexture(d,N,N,L);t.format=THREE.RGBAFormat;t.wrapS=t.wrapT=THREE.RepeatWrapping;t.minFilter=THREE.LinearMipmapLinearFilter;t.magFilter=THREE.LinearFilter;t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;return t}
/* ---------- shaders ---------- */
const SKIN_V=`
uniform mat4 B[25];attribute vec3 bi;attribute vec3 bw;
mat4 skinM(){return B[int(bi.x+.5)]*bw.x+B[int(bi.y+.5)]*bw.y+B[int(bi.z+.5)]*bw.z;}`;
/* cloth: a small net of points is simulated for each skirt, coat and cape; the vertices ride on it */
const CL_V=`
uniform highp sampler2D uCl;attribute vec3 ck;vec3 clO,clR;
void drape(){clO=clR=vec3(0.);if(ck.x>.5){ivec2 a=ivec2(ck.yz);vec2 f=fract(ck.yz);ivec2 h=ivec2(0,${'CLH'});
#define CLM(o) mix(mix(texelFetch(uCl,a+o,0),texelFetch(uCl,a+o+ivec2(1,0),0),f.x),mix(texelFetch(uCl,a+o+ivec2(0,1),0),texelFetch(uCl,a+o+ivec2(1,1),0),f.x),f.y).xyz
clO=CLM(ivec2(0));clR=CLM(h);}}`.replace('CLH','17');
const GU={uSun:{value:V3(0,1,0)},uSunC:{value:V3(1,1,1)},uRim:{value:V3(0,1,0)},uRimC:{value:V3(1,1,1)},uAmb:{value:new THREE.Color(.3,.3,.3)},uAmb2:{value:new THREE.Color(.1,.1,.1)},det:{value:null},uT:{value:0}};
function patch(m,o){m.onBeforeCompile=s=>{Object.assign(s.uniforms,{B:{value:o.B},det:GU.det,uSun:GU.uSun,uSunC:GU.uSunC,uStone:o.stone,uFlash:o.flash,uMo:o.mo,uGhost:o.ghost||{value:0}});if(o.cloth)s.uniforms.uCl=o.cl;
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+SKIN_V+(o.cloth?CL_V:'')+`
attribute float ao;uniform vec4 uMo;${o.cloth?'attribute vec3 mb;':'attribute vec3 mb,mr,mp,ms;'}varying float vAo;varying vec3 vRest;varying vec3 vRn;varying mat3 vRM;${o.cloth?'attribute vec3 am;varying vec3 vAm;':''}`)
   .replace('#include <beginnormal_vertex>','mat4 SM=skinM();vec3 objectNormal=mat3(SM)*normal;'+(o.cloth?'drape();objectNormal+=cross(clR,objectNormal);':'')+'vRn=normal;vRM=normalMatrix*mat3(SM);vRest=position;vAo=ao;'+(o.cloth?'vAm=am;':''))
   .replace('#include <begin_vertex>','vec3 transformed=(SM*vec4(position+'+(o.cloth?'mb*uMo.x*.4':'(mb*uMo.x+mr*uMo.y+mp*uMo.z+ms*uMo.w)*.4')+',1.)).xyz'+(o.cloth?'+clO':'')+';');
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
uniform mediump sampler2DArray det;uniform vec3 uSun,uSunC;uniform float uStone,uFlash,uGhost;varying float vAo;varying vec3 vRest;varying vec3 vRn;varying mat3 vRM;${o.cloth?'varying vec3 vAm;':''}
float dH;vec3 triD(float sc,float L){vec3 w=pow(abs(normalize(vRn)),vec3(5.));w/=w.x+w.y+w.z;vec3 p=vRest*sc;vec3 a=texture(det,vec3(p.zy,L)).rgb,b=texture(det,vec3(p.xz,L)).rgb,c=texture(det,vec3(p.xy,L)).rgb;dH=a.b*w.x+b.b*w.y+c.b*w.z;a=a*2.-1.;b=b*2.-1.;c=c*2.-1.;return vec3(0.,a.y,a.x)*w.x+vec3(b.x,0.,b.y)*w.y+vec3(c.x,c.y,0.)*w.z;}`)
   .replace('#include <color_fragment>',o.cloth?'diffuseColor.rgb*=pow(clamp(vColor,0.,1.),vec3(2.2));':'')
   .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
 {vec3 rn=normalize(vRn);float L=${o.cloth?'floor(vAm.z*255./32.+.5)':'0.'};vec3 g=triD(${o.cloth?'(L>6.5?.5:L>5.5?.62:L>4.5?.8:L>3.5?.3:L>2.5?1.1:2.9)':'1.4'},L);if(uStone>.5)g=uStone>1.5?triD(1.6,0.)*.35+triD(.2,0.)*.25:triD(1.9,0.)*.12;g-=dot(g,rn)*rn;normal=normalize(normal+vRM*g*${o.cloth?'(L>7.5?0.:L>3.5&&L<4.5?.35:L<1.5?.6:.9)':'.3'});}`)
   .replace('#include <roughnessmap_fragment>',o.cloth?'float roughnessFactor=clamp(vAm.x,.03,1.);':'float roughnessFactor=roughness;')
   .replace('#include <metalnessmap_fragment>',o.cloth?'float metalnessFactor=clamp(vAm.y,0.,1.);':'float metalnessFactor=0.;')
   .replace('#include <lights_physical_fragment>',`${o.cloth?`{float L=floor(vAm.z*255./32.+.5);float cv=.62+.76*dH;if(L<7.5)diffuseColor.rgb*=mix(1.,cv,L>3.5&&L<4.5?.35:.8);roughnessFactor=clamp(roughnessFactor+(dH-.5)*(L>3.5&&L<4.5?.5:-.18),.04,1.);diffuseColor.rgb*=mix(.5,1.,smoothstep(.12,.8,vAo));if(L<7.5&&uStone<.5){vec3 wq=vRest*.55;wq+=.7*sin(wq.yzx*1.9+vec3(.4,2.,4.));wq+=.35*sin(wq.zxy*4.1);float wr=.5+.25*sin(wq.x*1.7+wq.y)+.25*sin(wq.z*2.3-wq.y*1.4);float lu=dot(diffuseColor.rgb,vec3(.3,.59,.11));if(L<3.5||L>4.5){diffuseColor.rgb=mix(vec3(lu),diffuseColor.rgb,.80)*mix(.80,1.04,wr);roughnessFactor=clamp(roughnessFactor+.10*(wr-.4),.04,1.);}else{diffuseColor.rgb*=mix(.66,1.,wr);roughnessFactor=clamp(roughnessFactor+.22*(1.-wr),.04,1.);}}}`:`roughnessFactor=clamp(.47-.22*(dH-.5),.2,1.);diffuseColor.rgb*=.95+.10*dH;`}
 if(uStone>.5){float d0=dH;vec3 vq=vRest*.42;vq+=.9*sin(vq.yzx*1.7+vec3(1.3,4.1,.7));vq+=.45*sin(vq.zxy*3.1+vec3(2.2,.4,5.1));vq+=.2*sin(vq.yzx*6.7);float vn=abs(sin(vq.x*1.1+vq.y*1.9+vq.z*.8)),vs=abs(sin(vq.x*2.7-vq.y*1.3+vq.z*2.2+1.));float vein=mix(.62,1.,smoothstep(0.,.16,vn))*mix(.86,1.,smoothstep(0.,.09,vs));diffuseColor.rgb=mix(vec3(.27,.28,.32),vec3(.60,.58,.545),smoothstep(.45,1.,vein))*(.95+.08*d0)*mix(.4,1.,vAo);roughnessFactor=.36+.12*(1.-vein);metalnessFactor=0.;if(uStone>1.5){diffuseColor.rgb=(uStone>2.5?vec3(1.,.6,.18):vec3(.46,.23,.1))*(.75+.4*dH)*mix(.45,1.,vAo);roughnessFactor=(uStone>2.5?.27:.36)+.12*(dH-.5);metalnessFactor=1.;}}
 #include <lights_physical_fragment>`)
   .replace('#include <aomap_fragment>','float vao=clamp(vAo,0.,1.);reflectedLight.indirectDiffuse*=vao;reflectedLight.indirectSpecular*=vAo*vAo;reflectedLight.directDiffuse*=mix(.55,1.,vAo);reflectedLight.directSpecular=min(reflectedLight.directSpecular*vAo,vec3(2.6));')
   .replace('#include <opaque_fragment>',`{float nv=clamp(dot(normal,normalize(vViewPosition)),0.,1.);
 ${o.cloth?`float L=floor(vAm.z*255./32.+.5);if(L>.5&&L<2.5||L>5.5&&L<6.5)outgoingLight+=diffuseColor.rgb*pow(1.-nv,3.)*(uSunC*.16+.12)*vAo;`:`if(uStone<.5){float w=dot(normal,uSun);outgoingLight+=diffuseColor.rgb*vec3(1.,.24,.12)*uSunC*smoothstep(-.4,.1,w)*(1.-smoothstep(.05,.7,w))*.17*vAo;}`}
 outgoingLight+=vec3(1.,.86,.66)*uFlash*(.25+1.6*pow(1.-nv,2.));
 if(uGhost>.5){float e=pow(1.-nv,1.6);outgoingLight=mix(vec3(.1,.5,.62),vec3(1.,.78,.4),uGhost-1.)*(e*2.6+.12);diffuseColor.a=.25+.7*e;}}
 #include <opaque_fragment>`)};
 m.customProgramCacheKey=()=>'p'+(o.cloth?1:0)+(m.transparent?1:0);return m}
const HAIR_V=`uniform mat4 Bh,Bt;attribute vec3 tan;attribute vec3 col;attribute float wt;attribute float br;uniform vec2 uBrow;varying vec3 vT,vN,vP,vC;varying vec2 vUv;
#include <common>
#include <logdepthbuf_pars_vertex>
void main(){mat4 M=Bh*(1.-wt)+Bt*wt;vec3 q=position;q.y+=br*(uBrow.x+uBrow.y*(1.-smoothstep(.08,.5,abs(q.x))));vec4 p=M*vec4(q,1.);vec4 mv=modelViewMatrix*p;vP=mv.xyz;vT=normalize(normalMatrix*mat3(M)*tan);vN=normalize(normalMatrix*mat3(M)*normal);vC=col;vUv=uv;gl_Position=projectionMatrix*mv;}`;
const HAIR_F=`precision highp float;uniform sampler2D map;uniform vec3 uSun,uSunC,uRim,uRimC,uAmb,uAmb2;uniform float uStone,uFlash;varying vec3 vT,vN,vP,vC;varying vec2 vUv;
float kk(vec3 T,vec3 H,float e){float d=dot(T,H);return smoothstep(-1.,0.,d)*pow(sqrt(max(0.,1.-d*d)),e);}
void main(){vec4 s=texture2D(map,vUv);float a=s.a*smoothstep(0.,.05,vUv.y+.03);if(a<.32)discard;vec3 V=normalize(-vP),N=normalize(vN);if(dot(N,V)<0.)N=mix(N,-N,.65);N=normalize(N);vec3 T=normalize(vT+N*(s.r-.5)*.35);
vec3 c=pow(clamp(vC,0.,1.),vec3(2.2))*.8*(.45+.9*s.r)*(.42+.58*smoothstep(0.,.5,vUv.y));if(uStone>.5)c=(uStone>2.5?vec3(.8,.46,.12):uStone>1.5?vec3(.3,.15,.07):vec3(.56,.545,.51))*(.55+.5*s.r);
float dl=clamp(dot(N,uSun)*.55+.45,0.,1.);vec3 o=c*(mix(uAmb2,uAmb,N.y*.5+.5)+uSunC*dl*.34+uRimC*clamp(dot(N,uRim)*.5+.35,0.,1.)*.2);
if(uStone<.5){vec3 H=normalize(uSun+V),H2=normalize(uRim+V);float m=clamp(dl*1.4-.2,0.,1.);o+=uSunC*m*(kk(normalize(T-N*.1),H,110.)*.03*vec3(1.)+kk(normalize(T+N*.12),H,18.)*c*.5)*(.4+s.r);o+=uRimC*(kk(T,H2,30.)*(.05+c*.5))*(.4+s.r);}
o+=vec3(1.,.86,.66)*uFlash*.6;gl_FragColor=vec4(o,smoothstep(.3,.62,a));}`;
function hairTex(){const w=256,h=512,c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');x.lineCap='round';let s=5;const r=()=>(s=(s*16807)%2147483647)/2147483647;for(let i=0;i<120;i++){const a=14+r()*(w-28),l=h*(.55+.45*Math.sqrt(r())),v=95+r()*135|0,e=w/2+(a-w/2)*(.3+.6*r());x.strokeStyle=`rgba(${v},${v},${v},1)`;x.lineWidth=1.4+r()*3.4;x.beginPath();x.moveTo(a,h+8);x.bezierCurveTo(a+(r()-.5)*22,h-l*.35,a+(r()-.5)*30,h-l*.7,e,h-l);x.stroke()}const t=new THREE.CanvasTexture(c);t.anisotropy=8;return t}
/* ---------- fighters ---------- */
const BN=['pelvis','spine','chest','neck','head','uaR','faR','haR','uaL','faL','haL','thR','shR','ftR','thL','shL','ftL','tail1','tail2','jaw','wep','off','ht','eL','eR'],BI={};BN.forEach((n,i)=>BI[n]=i);
const FILES={},NC=24,NR=9,CC=11,CR=8,CW=25; // skirt net 24 round by 9 down, cape net 11 across by 8 down
function net(G,k){const p=G.attributes.position.array,bi=G.attributes.bi.array,bw=G.attributes.bw.array,n=k.length,ck=new Float32Array(n*3),nets=[];
 for(const c of[1,2]){let y0=-1e9,y1=1e9,any=0;for(let i=0;i<n;i++)if(k[i]===c){any=1;const y=p[i*3+1];y0=Math.max(y0,y);y1=Math.min(y1,y)}if(!any)continue;
  const sk=c===1,C=sk?NC:CC,R=sk?NR:CR,M=C*R,ws=new Float32Array(M),pos=new Float32Array(M*3),wb=new Float32Array(M*25),L=y0-y1;
  let hw=[];if(!sk){hw=new Float32Array(R);for(let i=0;i<n;i++)if(k[i]===2){const r=Math.round((y0-p[i*3+1])/L*(R-1));hw[r]=Math.max(hw[r],Math.abs(p[i*3]))}}
  for(let i=0;i<n;i++)if(k[i]===c){const x=p[i*3],y=p[i*3+1],z=p[i*3+2],v=Math.min(R-1.001,(y0-y)/L*(R-1));const r0=v|0,h=sk?0:hw[r0]+(hw[r0+1]-hw[r0])*(v-r0),u=sk?((Math.atan2(x,z)/6.2831853+1)%1)*NC:Math.max(0,Math.min(CC-1.001,(x/h*.5+.5)*(CC-1)));
   ck[i*3]=c;ck[i*3+1]=Math.min(u,sk?NC-.001:u);ck[i*3+2]=v+(sk?0:NR);const u0=u|0,fu=u-u0,fv=v-r0;
   for(const[a,b,w]of[[0,0,(1-fu)*(1-fv)],[1,0,fu*(1-fv)],[0,1,(1-fu)*fv],[1,1,fu*fv]]){const j=(r0+b)*C+(u0+a)%C;ws[j]+=w;pos[j*3]+=w*(sk?Math.hypot(x,z):0);pos[j*3+2]+=w*z;for(let q=0;q<3;q++)wb[j*25+bi[i*3+q]]+=w*bw[i*3+q]/255}}
  const ok=new Uint8Array(M),from=new Int16Array(M),bones=[];
  for(let j=0;j<M;j++){const r=j/C|0,q=j%C,w=ws[j];ok[j]=w>.6?1:0;if(ok[j]){const m=pos[j*3]/w,a=q/NC*6.2831853;pos[j*3+1]=y0-r/(R-1)*L;if(sk){pos[j*3]=Math.sin(a)*m;pos[j*3+2]=Math.cos(a)*m}else{pos[j*3]=(q/(C-1)*2-1)*hw[r];pos[j*3+2]/=w}}
   const o=[];for(let b=0;b<25;b++)if(wb[j*25+b]>0)o.push([b,wb[j*25+b]]);o.sort((a,b)=>b[1]-a[1]);o.length=Math.min(4,o.length);const s=o.reduce((a,b)=>a+b[1],0)||1;bones.push(o.map(([b,w])=>[b,w/s]))}
  for(let j=0;j<M;j++){let b=j,bd=1e9;if(!ok[j])for(let i=0;i<M;i++)if(ok[i]){let dc=Math.abs(i%C-j%C);if(sk)dc=Math.min(dc,C-dc);const d=dc*1.01+Math.abs((i/C|0)-(j/C|0));if(d<bd){bd=d;b=i}}from[j]=b}
  nets.push({sk,C,R,M,pos,ok,from,bones,L})}
 G.setAttribute('ck',new THREE.BufferAttribute(ck,3));return nets}
async function unzip(u){if(self.DecompressionStream)return new Uint8Array(await new Response(new Blob([u]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer());if(!self.fflate)await new Promise((y,n)=>{const e=document.createElement('script');e.src='https://cdn.jsdelivr.net/npm/fflate@0.8.1/umd/index.js';e.onload=y;e.onerror=n;document.head.append(e)});return fflate.unzlibSync(u)}
async function loadFile(id,base,prog){return FILES[id]||(FILES[id]=(async()=>{const r=await fetch(base+id+'.txt'+(window.V||''));if(!r.ok)throw Error(id);let s;if(r.body&&prog){const rd=r.body.getReader(),dc=new TextDecoder();let n=0;s='';for(;;){const{done,value}=await rd.read();if(done)break;n+=value.length;s+=dc.decode(value,{stream:true});prog(n)}}else s=await r.text();
 const b=atob(s);let u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);u=await unzip(u);const n=new DataView(u.buffer).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(u.subarray(4,4+n))),o=4+n,T={i2:Int16Array,i1:Int8Array,u1:Uint8Array,u2:Uint16Array,u4:Uint32Array},g=k=>{const[a,c,t,st]=h.idx[k],Y=T[t],w=Y.BYTES_PER_ELEMENT,U0=[0,Uint8Array,Uint16Array,0,Uint32Array][w],v=new U0(c),p=o+a;for(let i=0;i<c;i++){let q=0;for(let j=0;j<w;j++)q|=u[p+j*c+i]<<(8*j);v[i]=i<st?q:q+v[i-st]}return new Y(v.buffer)};
 const img=x=>new Promise((y,z)=>{const i=new Image;i.onload=()=>y(i);i.onerror=z;i.src=base+x+(window.V||'')});const[m1,m2]=await Promise.all([img(id+(ENG.hi?'_2':'')+'.jpg'),img(id+'n'+(ENG.hi?'_2':'')+'.jpg')]);
 const F3=k=>{const a=g(k),f=new Float32Array(a.length);for(let i=0;i<f.length;i++)f[i]=a[i]/2000;return new THREE.BufferAttribute(f,3)};
 const A=(k,n,nz=true)=>new THREE.BufferAttribute(g(k),n,nz);
 const mkG=(p,extra)=>{const G=new THREE.BufferGeometry;G.setAttribute('position',F3(p+'p'));G.setAttribute('normal',A(p+'n',3));G.setAttribute('ao',A(p+'a',1));G.setAttribute('bi',A(p+'b',3,false));G.setAttribute('bw',A(p+'w',3));extra(G);G.setIndex(new THREE.BufferAttribute(g(p+'i'),1));return G};
 const sk=mkG('s',G=>{G.setAttribute('uv',A('su',2));for(const m of['mb','mr','mp','ms'])G.setAttribute(m,A('s'+m,3))}),cl=mkG('c',G=>{G.setAttribute('color',A('cc',3));G.setAttribute('am',A('cm',3));G.setAttribute('mb',A('cmb',3))}),clo=net(cl,g('ck'));
 // hair cards
 const SB=ENG.hi?3:2;let nv=0,ni=0;for(const q of h.hair){q.o=q.s;q.s=q.brow?q.s:(q.s-1)*SB+1;nv+=q.n*q.s*2;ni+=q.n*(q.s-1)*6}const hp=new Float32Array(nv*3),hn=new Float32Array(nv*3),ht=new Float32Array(nv*3),hc=new Float32Array(nv*3),hu=new Float32Array(nv*2),hw=new Float32Array(nv),hbw=new Float32Array(nv),hi=new Uint32Array(ni);let v=0,ix=0;const C=V3(0,h.e[1]+.1,h.e[2]-.9);
 h.hair.forEach((q,k)=>{const P=g(`h${k}p`),cc=g(`h${k}c`),ww=g(`h${k}w`),tt=g(`h${k}t`);for(let i=0;i<q.n;i++){const raw=j=>{j=Math.max(0,Math.min(q.o-1,j));const z=(i*q.o+j)*3;return[P[z]/2000,P[z+1]/2000,P[z+2]/2000]},at=q.brow?raw:j=>{j=Math.max(0,Math.min(q.s-1,j));const k=Math.min(q.o-2,Math.floor(j/SB)),f=j/SB-k,a=raw(k-1),b=raw(k),c=raw(k+1),d=raw(k+2);return[0,1,2].map(e=>.5*(2*b[e]+(c[e]-a[e])*f+(2*a[e]-5*b[e]+4*c[e]-d[e])*f*f+(3*b[e]-a[e]-3*c[e]+d[e])*f*f*f))},w=ww[i]/500,rl=(H3[(i*7+k*991)&65535]-.5)*1.1;for(let j=0;j<q.s;j++){const p=at(j),a=at(j-1),b=at(j+1);let T=V3(b[0]-a[0],b[1]-a[1],b[2]-a[2]).normalize(),N=V3(p[0]-C.x,(p[1]-C.y)*.8,p[2]-C.z).normalize();const S=T.clone().cross(N).normalize();S.applyAxisAngle(T,rl);const N2=S.clone().cross(T).normalize(),u=j/(q.s-1),W=w*.5*(1-.55*u*u);for(const e of[-1,1]){const y=v*3;hp[y]=p[0]+S.x*e*W;hp[y+1]=p[1]+S.y*e*W;hp[y+2]=p[2]+S.z*e*W;const m=N.clone().multiplyScalar(.75).addScaledVector(N2,.3).addScaledVector(S,e*.35).normalize();hn.set([m.x,m.y,m.z],y);ht.set([T.x,T.y,T.z],y);hc.set([cc[i*3]/255,cc[i*3+1]/255,cc[i*3+2]/255],y);hu[v*2]=(e+1)/2;hu[v*2+1]=u*.94+.0;hw[v]=tt[i*q.o+Math.round(j*(q.o-1)/(q.s-1))]/255;hbw[v]=q.brow;v++}if(j<q.s-1){const z=v-2;hi.set([z,z+1,z+2,z+1,z+3,z+2],ix);ix+=6}}}});
 const hg=new THREE.BufferGeometry;for(const[k,a,n]of[['position',hp,3],['normal',hn,3],['tan',ht,3],['col',hc,3],['uv',hu,2],['wt',hw,1],['br',hbw,1]])hg.setAttribute(k,new THREE.BufferAttribute(a,n));hg.setIndex(new THREE.BufferAttribute(hi,1));
 const T1=(i,s)=>{const t=new THREE.Texture(i);if(s)t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;t.needsUpdate=true;return t};
 return{id,h,sk,cl,hg,clo,map:T1(m1,1),nm:T1(m2)}})())}
let hairMap=null;
class Fighter3{
 constructor(D,cape){this.D=D;this.J={};for(const k in D.h.j)this.J[k]=V3(...D.h.j[k]);this.cape=cape;const B=this.B=BN.map(()=>new THREE.Matrix4),st=this.stone={value:0},fl=this.flash={value:0},mo=this.mo={value:new THREE.Vector4},cl=this.ct={value:new THREE.DataTexture(new Float32Array(CW*34*4),CW,34,THREE.RGBAFormat,THREE.FloatType)},bw=this.brow={value:new THREE.Vector2};this.root=new THREE.Group;this.root.matrixAutoUpdate=false;
  cl.value.needsUpdate=true;this.nets=D.clo.map(n=>({n,P:new Float32Array(n.M*3),O:new Float32Array(n.M*3),T:new Float32Array(n.M*3)}));const o={B,stone:st,flash:fl,mo,cl};this.mats=[patch(new THREE.MeshStandardMaterial({map:D.map,normalMap:D.nm,normalScale:new THREE.Vector2(.9,.9),roughness:.5}),{...o}),patch(new THREE.MeshStandardMaterial({vertexColors:true}),{...o,cloth:1})];
  const dms=[0,1].map(c=>{const dm=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking});dm.onBeforeCompile=s=>{s.uniforms.B={value:B};if(c)s.uniforms.uCl=cl;s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+SKIN_V+(c?CL_V:'')).replace('#include <begin_vertex>',(c?'drape();':'')+'vec3 transformed=(skinM()*vec4(position,1.)).xyz'+(c?'+clO':'')+';')};dm.customProgramCacheKey=()=>'d'+c;dm.side=THREE.DoubleSide;return dm});
  [D.sk,D.cl].forEach((g,i)=>{const m=new THREE.Mesh(g,this.mats[i]);m.castShadow=m.receiveShadow=true;m.customDepthMaterial=dms[i];m.frustumCulled=false;this.root.add(m)});
  hairMap=hairMap||hairTex();this.hm=new THREE.ShaderMaterial({vertexShader:HAIR_V,fragmentShader:HAIR_F,side:THREE.DoubleSide,uniforms:{Bh:{value:B[BI.head]},Bt:{value:B[BI.ht]},map:{value:hairMap},uStone:st,uFlash:fl,uBrow:bw,...GU}});this.hm.alphaToCoverage=true;
  const hh=new THREE.Mesh(D.hg,this.hm);hh.frustumCulled=false;this.root.add(hh);this.sw=[0,0,0];this.sv=[0,0,0];this.Q=BN.map(()=>new THREE.Quaternion);this.W=BN.map(()=>V3());this.px=null;this.ft=[null,null];this.blink=60;this.gz=[0,0]}
 dispose(){this.ct.value.dispose();for(const m of[...this.mats,this.hm])m.dispose()}
 /* p: angles in degrees from the pose table. rot 0..1 = falling on the back */
 pose(p,o={}){const J=this.J,Q=this.Q,W=this.W,X=V3(1,0,0),Y=V3(0,1,0),q1=new THREE.Quaternion,ry=a=>new THREE.Quaternion().setFromAxisAngle(Y,a*D2R),rx=a=>new THREE.Quaternion().setFromAxisAngle(X,a*D2R),rz=a=>new THREE.Quaternion().setFromAxisAngle(V3(0,0,1),a*D2R);
  const tw=p[11]??0,S=(n,q,par,jp)=>{const i=BI[n];Q[i].copy(q);if(par!=null){const k=BI[par];W[i].copy(jp).sub(this.R[k]).applyQuaternion(Q[k]).add(W[k])}};
  if(!this.R){this.R=BN.map(()=>V3());for(const n of BN)if(J[n])this.R[BI[n]].copy(J[n]);this.R[BI.tail1].copy(this.cape?V3(0,J.uaR.y+.3,-.7):V3(0,J.thR.y+.3,-.7));this.R[BI.tail2].copy(this.cape?V3(0,J.uaR.y-4.3,-1.3):V3(0,J.thR.y-2.2,-1));for(const e of'LR')this.R[BI['e'+e]].copy(J['e'+e]);this.R[BI.ht].set(0,J.head.y+.3,J.head.z-1.1)}
  const R=this.R,ln=p[0],br=o.breath||0;W[0].set(o.sx||0,0,o.sz||0);
  S('pelvis',ry(-26+tw*.35).multiply(rx(ln*.35)));
  S('spine',ry(-30+tw*.65).multiply(rx(ln*.75)),'pelvis',R[1]);S('chest',ry(-34+tw).multiply(rx(ln*1.05-br*1.2)),'spine',R[2]);
  S('neck',ry(-34+tw*.4).multiply(rx(ln*.6+p[1]*.4+8)),'chest',R[3]);{const cy=-34+tw,hy=Math.max(cy-30,Math.min(cy+30,-36+tw*.1+(o.look||0))),np=ln*.6+p[1]*.4+8,hp=Math.max(np-20,Math.min(np+22,ln*.22+p[1]+(o.nod||0)+4));S('head',ry(hy).multiply(rx(hp)),'neck',R[4])}
  S('jaw',Q[4].clone().multiply(rx((o.jaw||0)*16)),'head',R[BI.jaw]);
  const aim=(n,a,b,yaw,side,ang)=>{const r=b.clone().sub(a).normalize().applyQuaternion(q1.copy(ry(yaw))),d=V3(side,-Math.cos(ang*D2R),Math.sin(ang*D2R)).normalize();return new THREE.Quaternion().setFromUnitVectors(r,d).multiply(ry(yaw))};
  const legs=[['R',p[4],p[5],-1],['L',p[2],p[3],1]];for(const[s,a,b,x]of legs){const up=Math.max(0,Math.sin(Math.max(0,a-45)*D2R));S('th'+s,aim('',J['th'+s],J['sh'+s],-22,x*(.2-.16*up)+(s==='R'?(p[12]||0):0),a),'pelvis',J['th'+s]);S('sh'+s,aim('',J['sh'+s],J['ft'+s],-22,x*(.05),b),'th'+s,J['sh'+s]);const k=.3+.7*THREE.MathUtils.smoothstep(Math.abs(b),45,85);S('ft'+s,ry(s==='R'?-22:-48).multiply(rx(-b*k+(b<-15&&k<.6?6:0))),'sh'+s,J['ft'+s])}
  const arms=[['R',p[8],p[9],-1],['L',p[6],p[7],1]];for(const[s,a,b,x]of arms){const c=Math.abs(Math.cos(a*D2R));const ex=Math.max(0,Math.sin(a*D2R)*Math.sin(b*D2R));S('ua'+s,aim('',J['ua'+s],J['fa'+s],-30+tw,x*(.46*c+.12-.2*ex*(s==='R'?1:.3)),a),'chest',J['ua'+s]);S('fa'+s,aim('',J['fa'+s],J['ha'+s],-30+tw,-x*(.42*(1-ex)-.06)+(s==='R'?-.1:0),b),'ua'+s,J['fa'+s]);S('ha'+s,Q[BI['fa'+s]].clone(),'fa'+s,J['ha'+s])}
  const gz=this.gz,ey=Q[4].clone().multiply(ry(gz[0])).multiply(rx(gz[1]));S('eL',ey,'head',J.eL);S('eR',ey,'head',J.eR);
  // the weapon sits in the right fist, the shield on the left forearm
  const gr=(s,n)=>{const i=BI['ha'+s];W[BI[n]].copy(J['gr'+s]).sub(R[i]).applyQuaternion(Q[i]).add(W[i])};gr('R','wep');const wa=p[10]??(p[9]+26);Q[BI.wep].setFromUnitVectors(Y,V3(-.16,-Math.cos(wa*D2R),Math.sin(wa*D2R)).normalize());if(o.wq)Q[BI.wep].multiply(o.wq);gr('L','off');Q[BI.off].copy(ry(-14)).multiply(rx(ln*.5-6));
  // cloth and hair follow with a spring
  const par=this.cape?'chest':'pelvis';const sw=this.sw;Q[BI.tail1].copy(ry(this.cape?-32+tw*.8:-26)).multiply(rx(ln*(this.cape?.55:.2)+5));W[BI.tail1].copy(R[BI.tail1]).sub(R[BI[par]]).applyQuaternion(Q[BI[par]]).add(W[BI[par]]);S('tail2',Q[BI.tail1].clone().multiply(rx(3)),'tail1',R[BI.tail2]);S('ht',ry(-24).multiply(rx(sw[1]*.7-4)).multiply(rz(sw[2])),'head',R[BI.ht]);{const h=Q[BI.ht],a=h.angleTo(Q[4]);if(a>.42)h.slerp(Q[4],1-.42/a)}
  // stand on the floor: find the lowest foot, then keep each foot where it was planted
  const low=()=>{let lo=0;for(const s of'RL'){const i=BI['ft'+s];for(const z of[-.45,1.7]){const v=V3(0,this.D.h.floor-R[i].y-.05,z).applyQuaternion(Q[i]).add(W[i]);lo=Math.min(lo,v.y)}}return lo};
  const rot=o.rot||0,k=o.plant||0,lo=low();this.fk=[W[BI.ftR].z,W[BI.ftL].z];let h=-lo*(1-rot)+1.15*rot;
  if(k>0){h-=(o.dip||0);const side=['R','L'];
   side.forEach((s,i)=>{const F=this.ft[i],w=W[BI['ft'+s]];if(!F)return;const T=V3(w.x,w.y,w.z).lerp(V3(w.x,(-lo+w.y)+F.lift-h,F.z),k),a=W[BI['th'+s]],l1=J['sh'+s].distanceTo(J['th'+s]),l2=J['ft'+s].distanceTo(J['sh'+s]),d=T.clone().sub(a);let L=d.length();const mxl=(l1+l2)*.995;if(L>mxl){d.multiplyScalar(mxl/L);L=mxl}
    const n=d.clone().normalize(),ca=(l1*l1+L*L-l2*l2)/(2*l1*L),an=Math.acos(Math.max(-1,Math.min(1,ca)));const pole=V3((s==='R'?-1:1)*.28,.15,1).normalize();pole.addScaledVector(n,-pole.dot(n)).normalize();const kd=n.clone().multiplyScalar(Math.cos(an)).addScaledVector(pole,Math.sin(an)),kn=a.clone().addScaledVector(kd,l1),sd=a.clone().add(d).sub(kn).normalize();
    const turn=(m,c,dir,yaw)=>{const r=J[c].clone().sub(J[m]).normalize().applyQuaternion(ry(yaw));return new THREE.Quaternion().setFromUnitVectors(r,dir).multiply(ry(yaw))};
    S('th'+s,turn('th'+s,'sh'+s,kd,-22),'pelvis',J['th'+s]);S('sh'+s,turn('sh'+s,'ft'+s,sd,-22),'th'+s,J['sh'+s]);const fq=Q[BI['ft'+s]].clone();if(F.lift>.02)fq.multiply(rx(Math.min(26,F.lift*16)));S('ft'+s,fq,'sh'+s,J['ft'+s])})}
  const T=new THREE.Matrix4().makeRotationX(-90*D2R*rot);T.setPosition(0,h,0);const m=new THREE.Matrix4,z=new THREE.Matrix4;
  for(let i=0;i<BN.length;i++){m.makeRotationFromQuaternion(Q[i]).setPosition(W[i]);z.makeTranslation(-R[i].x,-R[i].y,-R[i].z);if(i===BI.wep||i===BI.off)z.identity();this.B[i].multiplyMatrices(T,m).multiply(z)}
  this.T=T;return this}
 place(x,y,f,k=1){this.root.matrix.makeScale(f*k,k,k).setPosition(x/U,y/U,0).multiply(new THREE.Matrix4().makeRotationY(Math.PI/2));this.root.matrixWorldNeedsUpdate=true;if(this.nets.length)this.drape(x/U,y/U,f)}
 /* one or more steps of the cloth nets, in the fighter's own space. this.n = steps to run (undefined = 1, 0 = hold still) */
 drape(x,y,f){const J=this.J,B=this.B,v=V3(),SG=[['thR','thR','shR',1.2],['thL','thL','shL',1.2],['shR','shR','ftR',.85],['shL','shL','ftL',.85],['chest','pelvis','neck',1.5]];let N=this.n??1,dz=0,dy=0;
  if(this.cx!=null){dz=(x-this.cx)*(this.cf===f?f:0);dy=y-this.cy}const jump=this.cx==null||Math.abs(x-this.cx)>7||Math.abs(dy)>7;this.cx=x;this.cy=y;this.cf=f;if(!N&&!jump)return;if(jump)N=50;
  const seg=SG.map(([b,a,c,r])=>{const A=J[a],E=J[c],m=B[BI[b]];return{r,A,E,a:A.clone().applyMatrix4(b==='chest'?B[0]:m),e:E.clone().applyMatrix4(m)}});this.wt=(this.wt||0)+N;const tex=this.ct.value.image.data;
  for(const S of this.nets){const n=S.n,{C,R,M,pos,ok,bones,from,sk}=n,P=S.P,O=S.O,T=S.T;
   if(!n.rad){n.rad=new Float32Array(M*5);n.free=new Float32Array(M);n.lh=new Float32Array(M);n.lv=new Float32Array(M);for(let j=0;j<M;j++){const p=V3(pos[j*3],pos[j*3+1],pos[j*3+2]),r=j/C|0;n.free[j]=Math.min(1,r/(R-1)*n.L/(sk?3.2:4));
     seg.forEach((s,k)=>{const d=s.E.clone().sub(s.A),t=Math.max(0,Math.min(1,p.clone().sub(s.A).dot(d)/d.lengthSq()));n.rad[j*5+k]=Math.min(s.r,p.distanceTo(s.A.clone().addScaledVector(d,t))*.97)});
     const D=i=>Math.hypot(pos[j*3]-pos[i*3],pos[j*3+1]-pos[i*3+1],pos[j*3+2]-pos[i*3+2]),q=j%C,h=q+1<C?j+1:sk?j+1-C:-1;n.lh[j]=h>=0&&ok[j]&&ok[h]?D(h):0;n.lv[j]=r&&ok[j]&&ok[j-C]?D(j-C):0}}
   for(let j=0;j<M;j++)if(ok[j]){let a=0,b=0,c=0;const X=pos[j*3],Y=pos[j*3+1],Z=pos[j*3+2];for(const[i,w]of bones[j]){const e=B[i].elements;a+=w*(e[0]*X+e[4]*Y+e[8]*Z+e[12]);b+=w*(e[1]*X+e[5]*Y+e[9]*Z+e[13]);c+=w*(e[2]*X+e[6]*Y+e[10]*Z+e[14])}T[j*3]=a;T[j*3+1]=b;T[j*3+2]=c}
   if(jump){P.set(T);O.set(T)}
   for(let s=0;s<N;s++){const wx=Math.sin((this.wt+s)*.031)*.0022,wz=(Math.sin((this.wt+s)*.023+1)+Math.sin((this.wt+s)*.057))*.0022,iz=jump?0:dz/N,iy=jump?0:dy/N,mz=jump?0:Math.max(-.5,Math.min(.5,iz-this.vz))+iz*.05,my=jump?0:Math.max(-.5,Math.min(.5,iy-this.vy))+iy*.05;
    for(let j=0;j<M;j++)if(ok[j]){const i=j*3,F=n.free[j];if(j<C){P[i]=O[i]=T[i];P[i+1]=O[i+1]=T[i+1];P[i+2]=O[i+2]=T[i+2];continue}
     const st=.42*(1-F)*(1-F)+(sk?.035:.012),dm=.955;for(let k=0;k<3;k++){let vv=(P[i+k]-O[i+k])*dm;vv=Math.max(-.9,Math.min(.9,vv));O[i+k]=P[i+k];P[i+k]+=vv+(k===0?wx:k===1?-.024:wz)*F}
     P[i+2]-=mz*F*(s?.05*iz/(mz||1):1);P[i+1]-=my*F*(s?.05*iy/(my||1):1);for(let k=0;k<3;k++)P[i+k]+=(T[i+k]-P[i+k])*st}
    for(let it=0;it<3;it++){for(let j=C;j<M;j++){const L=n.lv[j];if(L){const a=(j-C)*3,b=j*3,x=P[b]-P[a],y=P[b+1]-P[a+1],z=P[b+2]-P[a+2],d=Math.hypot(x,y,z)||1e-6,m=(L-d)/d,wa=j<2*C?0:.25,k=1-wa;P[b]+=x*m*k;P[b+1]+=y*m*k;P[b+2]+=z*m*k;P[a]-=x*m*wa;P[a+1]-=y*m*wa;P[a+2]-=z*m*wa}
      const H=n.lh[j];if(H){const a=j*3,b=((j%C)+1<C?j+1:j+1-C)*3,x=P[b]-P[a],y=P[b+1]-P[a+1],z=P[b+2]-P[a+2],d=Math.hypot(x,y,z)||1e-6,g=d<H*.72?H*.72:d>H*1.3?H*1.3:d,m=(g-d)/d*.4;if(m){P[b]+=x*m;P[b+1]+=y*m;P[b+2]+=z*m;P[a]-=x*m;P[a+1]-=y*m;P[a+2]-=z*m}}}
     for(let j=C;j<M;j++)if(ok[j]){const i=j*3;for(let k=0;k<5;k++){if(sk&&k===4)continue;const g=seg[k],r=n.rad[j*5+k],ax=g.a.x,ay=g.a.y,az=g.a.z,ex=g.e.x-ax,ey=g.e.y-ay,ez=g.e.z-az,t=Math.max(0,Math.min(1,((P[i]-ax)*ex+(P[i+1]-ay)*ey+(P[i+2]-az)*ez)/(ex*ex+ey*ey+ez*ez))),x=P[i]-ax-ex*t,y=P[i+1]-ay-ey*t,z=P[i+2]-az-ez*t,d=Math.hypot(x,y,z);if(d<r&&d>1e-4){const m=r/d-1;P[i]+=x*m;P[i+1]+=y*m;P[i+2]+=z*m;O[i]+=(P[i]-O[i])*.3;O[i+1]+=(P[i+1]-O[i+1])*.3;O[i+2]+=(P[i+2]-O[i+2])*.3}}
      if(P[i+1]<.12)P[i+1]=.12}}}
   // hand offsets and turned normals to the shader
   const row=sk?0:NR,at=(A,j,k)=>A[j*3+k],nm=(A,j,out)=>{const q=j%C,r=j/C|0;let a=q+1<C?j+1:sk?j+1-C:j,b=q?j-1:sk?j-1+C:j,c=r+1<R?j+C:j,d=r?j-C:j;if(!ok[a])a=j;if(!ok[b])b=j;if(!ok[c])c=j;if(!ok[d])d=j;const ux=at(A,a,0)-at(A,b,0),uy=at(A,a,1)-at(A,b,1),uz=at(A,a,2)-at(A,b,2),vx=at(A,c,0)-at(A,d,0),vy=at(A,c,1)-at(A,d,1),vz=at(A,c,2)-at(A,d,2),x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx,l=Math.hypot(x,y,z)||1e9;out[0]=x/l;out[1]=y/l;out[2]=z/l},p=[0,0,0],t=[0,0,0];
   for(let r=0;r<R;r++)for(let q=0;q<=C&&q<CW;q++){const j=from[r*C+(sk?q%C:Math.min(q,C-1))],i=((row+r)*CW+q)*4,h=((row+r+17)*CW+q)*4;for(let k=0;k<3;k++){const d=P[j*3+k]-T[j*3+k];if(!isFinite(d)){this.cx=null;return}tex[i+k]=d}nm(P,j,p);nm(T,j,t);tex[h]=t[1]*p[2]-t[2]*p[1];tex[h+1]=t[2]*p[0]-t[0]*p[2];tex[h+2]=t[0]*p[1]-t[1]*p[0]}}
  this.vz=dz/N;this.vy=dy/N;if(jump)this.vz=this.vy=0;this.ct.value.needsUpdate=true}
 /* feet stay put until the body has moved far enough, then one foot at a time takes a step */
 steps(x,f,vx,p,on){const X=x/U,want=(this.fk||[2,-2]).map(z=>z+Math.max(-2.6,Math.min(2.6,vx*f/U*7))),F=this.ft;
  if(!on||!F[0]||this.sf!==f||Math.abs(X-this.sx)>6){this.sf=f;this.ft=want.map(w=>({w:X+w*f,z:w,lift:0,t:1,a:0,b:0}));this.sx=X;return}this.sx=X;
  const mv=F.some(q=>q.t<1),sp=Math.abs(vx)>.4?.13:.085,er=F.map((q,i)=>Math.abs((q.w-X)*f-want[i]));if(!mv||Math.max(...er)>6.5){const i=er[0]>er[1]?0:1;if(er[i]>(Math.abs(vx)>.4?1.5:1.15)&&F[i].t>=1){F[i].t=0;F[i].a=F[i].w}}
  F.forEach((q,i)=>{if(q.t<1){q.t=Math.min(1,q.t+sp);const e=q.t*q.t*(3-2*q.t);q.w=q.a+((X+want[i]*f)-q.a)*e;q.lift=Math.sin(q.t*Math.PI)*Math.min(1.1,.25+Math.abs(want[i]*f+X-q.a)*.22)}else q.lift=0;q.z=(q.w-X)*f})}
 /* blinking, looking at the rival, and expression: rage, pain, smile from 0 to 1 */
 face(e,look){const m=this.mo.value,b=this;if(--b.blink<0)b.blink=70+Math.random()*190;const bl=b.blink<7?Math.sin((7-b.blink)/7*Math.PI):0,k=.22;b.f0=b.f0||[0,0,0];e.forEach((v,i)=>b.f0[i]+=(v-b.f0[i])*k);m.set(Math.max(0,Math.min(1,bl*(1-b.f0[1]*.7))),b.f0[0],b.f0[1],b.f0[2]);b.brow.value.set(b.f0[1]*.02-bl*.012+b.f0[2]*.02-b.f0[0]*.03,b.f0[1]*.06-b.f0[0]*.05);b.gz[0]+=(look[0]-b.gz[0])*.2;b.gz[1]+=(look[1]-b.gz[1])*.2}
 spring(vx,t){const w=[16+Math.min(60,Math.max(-14,vx*7))+4*Math.sin(t/13),Math.min(50,Math.max(-10,vx*6))+7*Math.sin(t/9+1),5*Math.sin(t/17)];for(let i=0;i<3;i++){this.sv[i]=(this.sv[i]+(w[i]-this.sw[i])*.05)*.86;this.sw[i]+=this.sv[i]}}
 at(n,off=V3(0,0,0)){const i=BI[n];return off.clone().applyQuaternion(this.Q[i]).add(this.W[i]).applyMatrix4(this.T).applyMatrix4(this.root.matrix)}
}
/* ---------- picture: bloom, tone and lens ---------- */
const QV='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
class Post{constructor(r){this.r=r;this.cam=new THREE.OrthographicCamera(-1,1,1,-1,0,1);this.q=new THREE.Mesh(new THREE.PlaneGeometry(2,2));this.s=new THREE.Scene;this.s.add(this.q);const M=(f,u)=>new THREE.ShaderMaterial({vertexShader:QV,fragmentShader:'precision highp float;varying vec2 v;'+f,uniforms:u,depthTest:false,depthWrite:false});
  this.down=M('uniform sampler2D t;uniform vec2 p;uniform float k;void main(){vec3 c=vec3(0.);for(int i=-1;i<2;i++)for(int j=-1;j<2;j++){vec3 s=min(texture2D(t,v+vec2(i,j)*p).rgb,vec3(24.));float w=(i==0?2.:1.)*(j==0?2.:1.)/16.;c+=s*w;}if(k>.5){float l=max(c.r,max(c.g,c.b));c*=smoothstep(1.1,3.2,l);}gl_FragColor=vec4(c,1.);}',{t:{value:null},p:{value:new THREE.Vector2},k:{value:0}});
  this.up=M('uniform sampler2D t,b;uniform vec2 p;void main(){vec3 c=vec3(0.);for(int i=-1;i<2;i++)for(int j=-1;j<2;j++){float w=(i==0?2.:1.)*(j==0?2.:1.)/16.;c+=texture2D(t,v+vec2(i,j)*p).rgb*w;}gl_FragColor=vec4(c+texture2D(b,v).rgb,1.);}',{t:{value:null},b:{value:null},p:{value:new THREE.Vector2}});
  this.fin=M(`uniform sampler2D t,b;uniform float T,bl,ex,dark;uniform vec3 tint;uniform vec2 px;vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec2 d=v-.5;float r=dot(d,d);vec3 c=texture2D(t,v).rgb;vec3 n=texture2D(t,v+vec2(0.,px.y)).rgb+texture2D(t,v-vec2(0.,px.y)).rgb+texture2D(t,v+vec2(px.x,0.)).rgb+texture2D(t,v-vec2(px.x,0.)).rgb;c=max(vec3(0.),min(c,vec3(30.))*1.+clamp(c-n*.25,-.25,.25)*.35);
c=mix(c,texture2D(b,v).rgb*.12+c,bl);c*=ex*(1.-r*.95)*(1.-dark*.72);c=aces(c*.82);float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,.90);c=mix(c,c*mix(tint*.75,vec3(1.04,1.,.95),smoothstep(0.,.7,l)),.28);c=pow(c,vec3(1./2.2));c+=(fract(sin(dot(v*937.+T,vec2(12.98,78.23)))*43758.5)-.5)*.022;gl_FragColor=vec4(c,1.);}`,{t:{value:null},b:{value:null},T:{value:0},bl:{value:1},ex:{value:1},dark:{value:0},tint:{value:new THREE.Color(1,1,1)},px:{value:new THREE.Vector2}})}
 size(w,h,aa){for(const x of this.rt||[])x.dispose();const o={type:THREE.HalfFloatType,depthBuffer:false};this.main=new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,samples:aa});if(ENG.hq){const d=this.main.depthTexture=new THREE.DepthTexture(w,h);d.type=THREE.UnsignedIntType}this.lens=ENG.hq?new THREE.WebGLRenderTarget(w,h,o):null;this.b=[];this.w=w;this.h=h;for(let i=0;i<5;i++){w=Math.max(2,w>>1);h=Math.max(2,h>>1);this.b.push([new THREE.WebGLRenderTarget(w,h,o),new THREE.WebGLRenderTarget(w,h,o)])}this.rt=[this.main,...this.b.flat(),...(this.lens?[this.lens]:[])]}
 lensM(){return this.lm=this.lm||new THREE.ShaderMaterial({vertexShader:QV,depthTest:false,depthWrite:false,uniforms:{t:{value:null},d:{value:null},px:{value:new THREE.Vector2},nf:{value:new THREE.Vector2},f:{value:60},w:{value:1}},fragmentShader:`precision highp float;varying vec2 v;uniform sampler2D t,d;uniform vec2 px,nf;uniform float f,w;float z(vec2 p){float q=texture2D(d,p).r*2.-1.;return 2.*nf.x*nf.y/(nf.y+nf.x-q*(nf.y-nf.x));}
void main(){float c=z(v),ao=0.,R=1.5*w/c;float a0=fract(sin(dot(gl_FragCoord.xy,vec2(12.98,78.23)))*43758.5)*6.283;vec2 asp=vec2(1.,px.y/px.x);for(int i=0;i<14;i++){float r=(float(i)+.5)/14.,a=a0+float(i)*2.4;vec2 o=vec2(cos(a),sin(a))*r*R*asp;float q=c-z(v+o);ao+=smoothstep(.06,.5,q)*(1.-smoothstep(1.2,4.5,q));}ao=1.-ao/14.*.95;
float coc=smoothstep(f+16.,f+150.,c)*4.2+smoothstep(f-8.,f-26.,c)*3.;vec3 s=texture2D(t,v).rgb;float n=1.;if(coc>.3)for(int i=0;i<22;i++){float r=sqrt((float(i)+.5)/22.),a=float(i)*2.4+a0*.12;vec2 q=v+vec2(cos(a),sin(a))*r*coc*px*1.7;float e=z(q);float k=step(f+6.,e)+step(e,f-6.);k=min(k,1.);s+=min(texture2D(t,q).rgb,vec3(9.))*k;n+=k;}
gl_FragColor=vec4(s/n*mix(1.,ao,smoothstep(f+260.,f+80.,c)),1.);}`})}
 pass(m,to){this.q.material=m;this.r.setRenderTarget(to);this.r.render(this.s,this.cam)}
 render(sc,cam,to=null,foc=60){const r=this.r;r.setRenderTarget(this.main);r.clear();r.render(sc,cam);let s=this.main;if(this.lens){const u=this.lensM().uniforms;u.t.value=s.texture;u.d.value=s.depthTexture;u.px.value.set(1/s.width,1/s.height);u.nf.value.set(cam.near,cam.far);u.f.value=foc;u.w.value=cam.projectionMatrix.elements[0]*.5;this.pass(this.lm,this.lens);s=this.lens}const src=s;this.b.forEach(([a],i)=>{this.down.uniforms.t.value=s.texture;this.down.uniforms.p.value.set(1/s.width,1/s.height);this.down.uniforms.k.value=i?0:1;this.pass(this.down,a);s=a});
  for(let i=this.b.length-2;i>=0;i--){const u=this.up.uniforms,x=i===this.b.length-2?this.b[i+1][0]:this.b[i+1][1];u.t.value=x.texture;u.b.value=this.b[i][0].texture;u.p.value.set(1/x.width,1/x.height);this.pass(this.up,this.b[i][1])}
  const f=this.fin.uniforms;f.t.value=src.texture;f.b.value=this.b[0][1].texture;f.T.value=GU.uT.value%60;f.px.value.set(1/this.w,1/this.h);this.pass(this.fin,to)}}
