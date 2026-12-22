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
uniform mat4 B[23];attribute vec3 bi;attribute vec3 bw;
mat4 skinM(){return B[int(bi.x+.5)]*bw.x+B[int(bi.y+.5)]*bw.y+B[int(bi.z+.5)]*bw.z;}`;
const GU={uSun:{value:V3(0,1,0)},uSunC:{value:V3(1,1,1)},uRim:{value:V3(0,1,0)},uRimC:{value:V3(1,1,1)},uAmb:{value:new THREE.Color(.3,.3,.3)},uAmb2:{value:new THREE.Color(.1,.1,.1)},det:{value:null},uT:{value:0}};
function patch(m,o){m.onBeforeCompile=s=>{Object.assign(s.uniforms,{B:{value:o.B},det:GU.det,uSun:GU.uSun,uSunC:GU.uSunC,uStone:o.stone,uFlash:o.flash,uGhost:o.ghost||{value:0}});
  s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+SKIN_V+`
attribute float ao;varying float vAo;varying vec3 vRest;varying vec3 vRn;varying mat3 vRM;${o.cloth?'attribute vec3 am;varying vec3 vAm;':''}`)
   .replace('#include <beginnormal_vertex>','mat4 SM=skinM();vec3 objectNormal=mat3(SM)*normal;vRn=normal;vRM=normalMatrix*mat3(SM);vRest=position;vAo=ao;'+(o.cloth?'vAm=am;':''))
   .replace('#include <begin_vertex>','vec3 transformed=(SM*vec4(position,1.)).xyz;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
uniform mediump sampler2DArray det;uniform vec3 uSun,uSunC;uniform float uStone,uFlash,uGhost;varying float vAo;varying vec3 vRest;varying vec3 vRn;varying mat3 vRM;${o.cloth?'varying vec3 vAm;':''}
float dH;vec3 triD(float sc,float L){vec3 w=pow(abs(normalize(vRn)),vec3(5.));w/=w.x+w.y+w.z;vec3 p=vRest*sc;vec3 a=texture(det,vec3(p.zy,L)).rgb,b=texture(det,vec3(p.xz,L)).rgb,c=texture(det,vec3(p.xy,L)).rgb;dH=a.b*w.x+b.b*w.y+c.b*w.z;a=a*2.-1.;b=b*2.-1.;c=c*2.-1.;return vec3(0.,a.y,a.x)*w.x+vec3(b.x,0.,b.y)*w.y+vec3(c.x,c.y,0.)*w.z;}`)
   .replace('#include <color_fragment>',o.cloth?'diffuseColor.rgb*=pow(clamp(vColor,0.,1.),vec3(2.2));':'')
   .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
 {vec3 rn=normalize(vRn);float L=${o.cloth?'floor(vAm.z*255./32.+.5)':'0.'};vec3 g=triD(${o.cloth?'(L>6.5?.5:L>5.5?.5:L>4.5?.8:L>3.5?.3:L>2.5?.85:1.35)':'1.4'},L);if(uStone>.5)g=triD(1.6,0.)*.35+triD(.2,0.)*.25;g-=dot(g,rn)*rn;normal=normalize(normal+vRM*g*${o.cloth?'(L>7.5?0.:L>3.5&&L<4.5?.35:L<1.5?.6:.9)':'.3'});}`)
   .replace('#include <roughnessmap_fragment>',o.cloth?'float roughnessFactor=clamp(vAm.x,.03,1.);':'float roughnessFactor=roughness;')
   .replace('#include <metalnessmap_fragment>',o.cloth?'float metalnessFactor=clamp(vAm.y,0.,1.);':'float metalnessFactor=0.;')
   .replace('#include <lights_physical_fragment>',`${o.cloth?`{float L=floor(vAm.z*255./32.+.5);float cv=.62+.76*dH;if(L<7.5)diffuseColor.rgb*=mix(1.,cv,L>3.5&&L<4.5?.35:.8);roughnessFactor=clamp(roughnessFactor+(dH-.5)*(L>3.5&&L<4.5?.5:-.18),.04,1.);diffuseColor.rgb*=mix(.62,1.,smoothstep(.15,.75,vAo));}`:`roughnessFactor=clamp(.5-.16*(dH-.5)+.0,.2,1.);diffuseColor.rgb*=.93+.14*dH;`}
 if(uStone>.5){diffuseColor.rgb=vec3(.60,.57,.52)*(.6+.55*dH)*mix(.45,1.,vAo);roughnessFactor=.72;metalnessFactor=0.;}
 #include <lights_physical_fragment>`)
   .replace('#include <aomap_fragment>','float vao=clamp(vAo,0.,1.);reflectedLight.indirectDiffuse*=vao;reflectedLight.indirectSpecular*=vAo*vAo;reflectedLight.directDiffuse*=mix(.55,1.,vAo);reflectedLight.directSpecular=min(reflectedLight.directSpecular*vAo,vec3(2.6));')
   .replace('#include <opaque_fragment>',`{float nv=clamp(dot(normal,normalize(vViewPosition)),0.,1.);
 ${o.cloth?`float L=floor(vAm.z*255./32.+.5);if(L>.5&&L<2.5||L>5.5&&L<6.5)outgoingLight+=diffuseColor.rgb*pow(1.-nv,3.)*(uSunC*.16+.12)*vAo;`:`if(uStone<.5){float w=dot(normal,uSun);outgoingLight+=diffuseColor.rgb*vec3(1.,.24,.12)*uSunC*smoothstep(-.4,.1,w)*(1.-smoothstep(.05,.6,w))*.13*vAo;}`}
 outgoingLight+=vec3(1.,.86,.66)*uFlash*(.25+1.6*pow(1.-nv,2.));
 if(uGhost>.5){float e=pow(1.-nv,1.6);outgoingLight=mix(vec3(.1,.5,.62),vec3(1.,.78,.4),uGhost-1.)*(e*2.6+.12);diffuseColor.a=.25+.7*e;}}
 #include <opaque_fragment>`)};
 m.customProgramCacheKey=()=>'p'+(o.cloth?1:0)+(m.transparent?1:0);return m}
const HAIR_V=`uniform mat4 Bh,Bt;attribute vec3 tan;attribute vec3 col;attribute float wt;varying vec3 vT,vN,vP,vC;varying vec2 vUv;
#include <common>
#include <logdepthbuf_pars_vertex>
void main(){mat4 M=Bh*(1.-wt)+Bt*wt;vec4 p=M*vec4(position,1.);vec4 mv=modelViewMatrix*p;vP=mv.xyz;vT=normalize(normalMatrix*mat3(M)*tan);vN=normalize(normalMatrix*mat3(M)*normal);vC=col;vUv=uv;gl_Position=projectionMatrix*mv;}`;
const HAIR_F=`precision highp float;uniform sampler2D map;uniform vec3 uSun,uSunC,uRim,uRimC,uAmb,uAmb2;uniform float uStone,uFlash;varying vec3 vT,vN,vP,vC;varying vec2 vUv;
float kk(vec3 T,vec3 H,float e){float d=dot(T,H);return smoothstep(-1.,0.,d)*pow(sqrt(max(0.,1.-d*d)),e);}
void main(){vec4 s=texture2D(map,vUv);float a=s.a*smoothstep(0.,.05,vUv.y+.03);if(a<.32)discard;vec3 V=normalize(-vP),N=normalize(vN);if(dot(N,V)<0.)N=mix(N,-N,.65);N=normalize(N);vec3 T=normalize(vT+N*(s.r-.5)*.35);
vec3 c=pow(clamp(vC,0.,1.),vec3(2.2))*.8*(.45+.9*s.r)*(.42+.58*smoothstep(0.,.5,vUv.y));if(uStone>.5)c=vec3(.55,.52,.47)*(.5+.6*s.r);
float dl=clamp(dot(N,uSun)*.55+.45,0.,1.);vec3 o=c*(mix(uAmb2,uAmb,N.y*.5+.5)+uSunC*dl*.34+uRimC*clamp(dot(N,uRim)*.5+.35,0.,1.)*.2);
if(uStone<.5){vec3 H=normalize(uSun+V),H2=normalize(uRim+V);float m=clamp(dl*1.4-.2,0.,1.);o+=uSunC*m*(kk(normalize(T-N*.1),H,90.)*.055*vec3(1.)+kk(normalize(T+N*.12),H,24.)*c*.55)*(.4+s.r);o+=uRimC*(kk(T,H2,30.)*(.05+c*.5))*(.4+s.r);}
o+=vec3(1.,.86,.66)*uFlash*.6;gl_FragColor=vec4(o,smoothstep(.3,.62,a));}`;
function hairTex(){const w=128,h=256,c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d');x.lineCap='round';let s=5;const r=()=>(s=(s*16807)%2147483647)/2147483647;for(let i=0;i<46;i++){const a=6+r()*(w-12),l=h*(.6+.4*r()),v=70+r()*185|0;x.strokeStyle=`rgba(${v},${v},${v},1)`;x.lineWidth=1.6+r()*3.2;x.beginPath();x.moveTo(a,h+4);x.bezierCurveTo(a+(r()-.5)*18,h-l*.4,a+(r()-.5)*26,h-l*.7,w/2+(a-w/2)*(.35+.5*r()),h-l);x.stroke()}const t=new THREE.CanvasTexture(c);t.anisotropy=4;return t}
/* ---------- fighters ---------- */
const BN=['pelvis','spine','chest','neck','head','uaR','faR','haR','uaL','faL','haL','thR','shR','ftR','thL','shL','ftL','tail1','tail2','jaw','wep','off','ht'],BI={};BN.forEach((n,i)=>BI[n]=i);
const FILES={};
async function loadFile(id,base,prog){return FILES[id]||(FILES[id]=(async()=>{const r=await fetch(base+id+'.txt');if(!r.ok)throw Error(id);let s;if(r.body&&prog){const rd=r.body.getReader(),dc=new TextDecoder();let n=0;s='';for(;;){const{done,value}=await rd.read();if(done)break;n+=value.length;s+=dc.decode(value,{stream:true});prog(n)}}else s=await r.text();
 const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);const n=new DataView(u.buffer).getUint32(0,true),h=JSON.parse(new TextDecoder().decode(u.subarray(4,4+n))),o=4+n,T={i2:Int16Array,i1:Int8Array,u1:Uint8Array,u2:Uint16Array,u4:Uint32Array},g=k=>{const[a,c,t]=h.idx[k],Y=T[t];return new Y(u.buffer.slice(o+a,o+a+c*Y.BYTES_PER_ELEMENT))};
 const img=x=>new Promise((y,z)=>{const i=new Image;i.onload=()=>y(i);i.onerror=z;i.src=base+x});const[m1,m2]=await Promise.all([img(id+'.jpg'),img(id+'n.jpg')]);
 const F3=k=>{const a=g(k),f=new Float32Array(a.length);for(let i=0;i<f.length;i++)f[i]=a[i]/2000;return new THREE.BufferAttribute(f,3)};
 const A=(k,n,nz=true)=>new THREE.BufferAttribute(g(k),n,nz);
 const mkG=(p,extra)=>{const G=new THREE.BufferGeometry;G.setAttribute('position',F3(p+'p'));G.setAttribute('normal',A(p+'n',3));G.setAttribute('ao',A(p+'a',1));G.setAttribute('bi',A(p+'b',3,false));G.setAttribute('bw',A(p+'w',3));extra(G);G.setIndex(new THREE.BufferAttribute(g(p+'i'),1));return G};
 const sk=mkG('s',G=>G.setAttribute('uv',A('su',2))),cl=mkG('c',G=>{G.setAttribute('color',A('cc',3));G.setAttribute('am',A('cm',3))});
 // hair cards
 let nv=0,ni=0;for(const q of h.hair){nv+=q.n*q.s*2;ni+=q.n*(q.s-1)*6}const hp=new Float32Array(nv*3),hn=new Float32Array(nv*3),ht=new Float32Array(nv*3),hc=new Float32Array(nv*3),hu=new Float32Array(nv*2),hw=new Float32Array(nv),hi=new Uint32Array(ni);let v=0,ix=0;const C=V3(0,h.e[1]+.1,h.e[2]-.9);
 h.hair.forEach((q,k)=>{const P=g(`h${k}p`),cc=g(`h${k}c`),ww=g(`h${k}w`),tt=g(`h${k}t`);for(let i=0;i<q.n;i++){const at=j=>{j=Math.max(0,Math.min(q.s-1,j));const z=(i*q.s+j)*3;return[P[z]/2000,P[z+1]/2000,P[z+2]/2000]},w=ww[i]/500,rl=(H3[(i*7+k*991)&65535]-.5)*1.1;for(let j=0;j<q.s;j++){const p=at(j),a=at(j-1),b=at(j+1);let T=V3(b[0]-a[0],b[1]-a[1],b[2]-a[2]).normalize(),N=V3(p[0]-C.x,(p[1]-C.y)*.8,p[2]-C.z).normalize();const S=T.clone().cross(N).normalize();S.applyAxisAngle(T,rl);const N2=S.clone().cross(T).normalize(),u=j/(q.s-1),W=w*.5*(1-.55*u*u);for(const e of[-1,1]){const y=v*3;hp[y]=p[0]+S.x*e*W;hp[y+1]=p[1]+S.y*e*W;hp[y+2]=p[2]+S.z*e*W;const m=N.clone().multiplyScalar(.75).addScaledVector(N2,.3).addScaledVector(S,e*.35).normalize();hn.set([m.x,m.y,m.z],y);ht.set([T.x,T.y,T.z],y);hc.set([cc[i*3]/255,cc[i*3+1]/255,cc[i*3+2]/255],y);hu[v*2]=(e+1)/2;hu[v*2+1]=u*.94+.0;hw[v]=tt[i*q.s+j]/255;v++}if(j<q.s-1){const z=v-2;hi.set([z,z+1,z+2,z+1,z+3,z+2],ix);ix+=6}}}});
 const hg=new THREE.BufferGeometry;for(const[k,a,n]of[['position',hp,3],['normal',hn,3],['tan',ht,3],['col',hc,3],['uv',hu,2],['wt',hw,1]])hg.setAttribute(k,new THREE.BufferAttribute(a,n));hg.setIndex(new THREE.BufferAttribute(hi,1));
 const T1=(i,s)=>{const t=new THREE.Texture(i);if(s)t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;t.needsUpdate=true;return t};
 return{id,h,sk,cl,hg,map:T1(m1,1),nm:T1(m2)}})())}
let hairMap=null;
class Fighter3{
 constructor(D,cape){this.D=D;this.J={};for(const k in D.h.j)this.J[k]=V3(...D.h.j[k]);this.cape=cape;const B=this.B=BN.map(()=>new THREE.Matrix4),st=this.stone={value:0},fl=this.flash={value:0};this.root=new THREE.Group;this.root.matrixAutoUpdate=false;
  const o={B,stone:st,flash:fl};this.mats=[patch(new THREE.MeshStandardMaterial({map:D.map,normalMap:D.nm,normalScale:new THREE.Vector2(.9,.9),roughness:.5}),{...o}),patch(new THREE.MeshStandardMaterial({vertexColors:true}),{...o,cloth:1})];
  const dm=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking});dm.onBeforeCompile=s=>{s.uniforms.B={value:B};s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\n'+SKIN_V).replace('#include <begin_vertex>','vec3 transformed=(skinM()*vec4(position,1.)).xyz;')};dm.side=THREE.DoubleSide;
  [D.sk,D.cl].forEach((g,i)=>{const m=new THREE.Mesh(g,this.mats[i]);m.castShadow=m.receiveShadow=true;m.customDepthMaterial=dm;m.frustumCulled=false;this.root.add(m)});
  hairMap=hairMap||hairTex();this.hm=new THREE.ShaderMaterial({vertexShader:HAIR_V,fragmentShader:HAIR_F,side:THREE.DoubleSide,uniforms:{Bh:{value:B[BI.head]},Bt:{value:B[BI.ht]},map:{value:hairMap},uStone:st,uFlash:fl,...GU}});this.hm.alphaToCoverage=true;
  const hh=new THREE.Mesh(D.hg,this.hm);hh.frustumCulled=false;this.root.add(hh);this.sw=[0,0,0];this.sv=[0,0,0];this.Q=BN.map(()=>new THREE.Quaternion);this.W=BN.map(()=>V3());this.px=null}
 dispose(){for(const m of[...this.mats,this.hm])m.dispose()}
 /* p: angles in degrees from the pose table. rot 0..1 = falling on the back */
 pose(p,o={}){const J=this.J,Q=this.Q,W=this.W,X=V3(1,0,0),Y=V3(0,1,0),q1=new THREE.Quaternion,ry=a=>new THREE.Quaternion().setFromAxisAngle(Y,a*D2R),rx=a=>new THREE.Quaternion().setFromAxisAngle(X,a*D2R),rz=a=>new THREE.Quaternion().setFromAxisAngle(V3(0,0,1),a*D2R);
  const tw=p[11]??0,S=(n,q,par,jp)=>{const i=BI[n];Q[i].copy(q);if(par!=null){const k=BI[par];W[i].copy(jp).sub(this.R[k]).applyQuaternion(Q[k]).add(W[k])}};
  if(!this.R){this.R=BN.map(()=>V3());for(const n of BN)if(J[n])this.R[BI[n]].copy(J[n]);this.R[BI.tail1].copy(this.cape?V3(0,J.uaR.y+.3,-.7):V3(0,J.thR.y+.3,-.7));this.R[BI.tail2].copy(this.cape?V3(0,J.uaR.y-4.3,-1.3):V3(0,J.thR.y-2.2,-1));this.R[BI.ht].set(0,J.head.y+.3,J.head.z-1.1)}
  const R=this.R,ln=p[0],br=o.breath||0;W[0].set(0,0,0);
  S('pelvis',ry(-26+tw*.35).multiply(rx(ln*.35)));
  S('spine',ry(-30+tw*.65).multiply(rx(ln*.75)),'pelvis',R[1]);S('chest',ry(-34+tw).multiply(rx(ln*1.05-br*1.2)),'spine',R[2]);
  S('neck',ry(-34+tw*.4).multiply(rx(ln*.6+p[1]*.4+8)),'chest',R[3]);S('head',ry(-36+tw*.1+(o.look||0)).multiply(rx(ln*.22+p[1]+(o.nod||0)+4)),'neck',R[4]);
  S('jaw',Q[4].clone().multiply(rx((o.jaw||0)*16)),'head',R[BI.jaw]);
  const aim=(n,a,b,yaw,side,ang)=>{const r=b.clone().sub(a).normalize().applyQuaternion(q1.copy(ry(yaw))),d=V3(side,-Math.cos(ang*D2R),Math.sin(ang*D2R)).normalize();return new THREE.Quaternion().setFromUnitVectors(r,d).multiply(ry(yaw))};
  const legs=[['R',p[4],p[5],-1],['L',p[2],p[3],1]];for(const[s,a,b,x]of legs){const up=Math.max(0,Math.sin(Math.max(0,a-45)*D2R));S('th'+s,aim('',J['th'+s],J['sh'+s],-22,x*(.2-.16*up),a),'pelvis',J['th'+s]);S('sh'+s,aim('',J['sh'+s],J['ft'+s],-22,x*(.05),b),'th'+s,J['sh'+s]);const k=.3+.7*THREE.MathUtils.smoothstep(Math.abs(b),45,85);S('ft'+s,ry(s==='R'?-22:-48).multiply(rx(-b*k+(b<-15&&k<.6?6:0))),'sh'+s,J['ft'+s])}
  const arms=[['R',p[8],p[9],-1],['L',p[6],p[7],1]];for(const[s,a,b,x]of arms){const c=Math.abs(Math.cos(a*D2R));const ex=Math.max(0,Math.sin(a*D2R)*Math.sin(b*D2R));S('ua'+s,aim('',J['ua'+s],J['fa'+s],-30+tw,x*(.46*c+.12-.2*ex*(s==='R'?1:.3)),a),'chest',J['ua'+s]);S('fa'+s,aim('',J['fa'+s],J['ha'+s],-30+tw,-x*(.42*(1-ex)-.06)+(s==='R'?-.1:0),b),'ua'+s,J['fa'+s]);S('ha'+s,Q[BI['fa'+s]].clone(),'fa'+s,J['ha'+s])}
  // the weapon sits in the right fist, the shield on the left forearm
  const gr=(s,n)=>{const i=BI['ha'+s];W[BI[n]].copy(J['gr'+s]).sub(R[i]).applyQuaternion(Q[i]).add(W[i])};gr('R','wep');const wa=p[10]??(p[9]+26);Q[BI.wep].setFromUnitVectors(Y,V3(-.16,-Math.cos(wa*D2R),Math.sin(wa*D2R)).normalize());if(o.wq)Q[BI.wep].multiply(o.wq);gr('L','off');Q[BI.off].copy(ry(-14)).multiply(rx(ln*.5-6));
  // cloth and hair follow with a spring
  const par=this.cape?'chest':'pelvis';const sw=this.sw;Q[BI.tail1].copy(ry(this.cape?-32+tw*.8:-26)).multiply(rx(ln*(this.cape?.55:.2)+sw[0]));W[BI.tail1].copy(R[BI.tail1]).sub(R[BI[par]]).applyQuaternion(Q[BI[par]]).add(W[BI[par]]);S('tail2',Q[BI.tail1].clone().multiply(rx(sw[1]).multiply(rz(sw[2]))),'tail1',R[BI.tail2]);S('ht',ry(-24).multiply(rx(sw[1]*.7-4)).multiply(rz(sw[2])),'head',R[BI.ht]);
  // stand on the floor
  let lo=0;for(const s of'RL'){const i=BI['ft'+s];for(const z of[-.45,1.7]){const v=V3(0,this.D.h.floor-R[i].y-.05,z).applyQuaternion(Q[i]).add(W[i]);lo=Math.min(lo,v.y)}}
  const rot=o.rot||0,h=-lo*(1-rot)+1.15*rot,T=new THREE.Matrix4().makeRotationX(-90*D2R*rot);T.setPosition(0,h,0);const m=new THREE.Matrix4,z=new THREE.Matrix4;
  for(let i=0;i<BN.length;i++){m.makeRotationFromQuaternion(Q[i]).setPosition(W[i]);z.makeTranslation(-R[i].x,-R[i].y,-R[i].z);if(i===BI.wep||i===BI.off)z.identity();this.B[i].multiplyMatrices(T,m).multiply(z)}
  this.T=T;return this}
 place(x,y,f,k=1){this.root.matrix.makeScale(f*k,k,k).setPosition(x/U,y/U,0).multiply(new THREE.Matrix4().makeRotationY(Math.PI/2));this.root.matrixWorldNeedsUpdate=true}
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
c=mix(c,texture2D(b,v).rgb*.17+c,bl);c*=ex*(1.-r*.95)*(1.-dark*.72);c=aces(c*.82);float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,1.12);c=mix(c,c*mix(tint*.75,vec3(1.04,1.,.95),smoothstep(0.,.7,l)),.28);c=pow(c,vec3(1./2.2));c+=(fract(sin(dot(v*937.+T,vec2(12.98,78.23)))*43758.5)-.5)*.022;gl_FragColor=vec4(c,1.);}`,{t:{value:null},b:{value:null},T:{value:0},bl:{value:1},ex:{value:1},dark:{value:0},tint:{value:new THREE.Color(1,1,1)},px:{value:new THREE.Vector2}})}
 size(w,h,aa){for(const x of this.rt||[])x.dispose();const o={type:THREE.HalfFloatType,depthBuffer:false};this.main=new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,samples:aa});this.b=[];this.w=w;this.h=h;for(let i=0;i<5;i++){w=Math.max(2,w>>1);h=Math.max(2,h>>1);this.b.push([new THREE.WebGLRenderTarget(w,h,o),new THREE.WebGLRenderTarget(w,h,o)])}this.rt=[this.main,...this.b.flat()]}
 pass(m,to){this.q.material=m;this.r.setRenderTarget(to);this.r.render(this.s,this.cam)}
 render(sc,cam,to=null){const r=this.r;r.setRenderTarget(this.main);r.clear();r.render(sc,cam);let s=this.main;this.b.forEach(([a],i)=>{this.down.uniforms.t.value=s.texture;this.down.uniforms.p.value.set(1/s.width,1/s.height);this.down.uniforms.k.value=i?0:1;this.pass(this.down,a);s=a});
  for(let i=this.b.length-2;i>=0;i--){const u=this.up.uniforms,x=i===this.b.length-2?this.b[i+1][0]:this.b[i+1][1];u.t.value=x.texture;u.b.value=this.b[i][0].texture;u.p.value.set(1/x.width,1/x.height);this.pass(this.up,this.b[i][1])}
  const f=this.fin.uniforms;f.t.value=this.main.texture;f.b.value=this.b[0][1].texture;f.T.value=GU.uT.value%60;f.px.value.set(1/this.w,1/this.h);this.pass(this.fin,to)}}
