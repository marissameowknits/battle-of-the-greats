shader_type spatial;
render_mode cull_back,diffuse_burley,specular_schlick_ggx;
// one model with its movement baked in a small picture: every joint, every frame
uniform sampler2D bones:filter_nearest,repeat_disable;
uniform float fr=0.;uniform float nf=1.;uniform float tm=0.;
uniform float born=1.;uniform float grow=1.;
uniform vec3 tint=vec3(1.);uniform vec3 edge=vec3(3.,1.6,.5);uniform vec3 rim=vec3(0.);uniform float wind=.35;uniform float ghost=0.;uniform float gild=0.;uniform float fine=0.;
varying vec3 rp;varying vec4 mt;varying vec3 wv;
mat4 bn(int b,int f){vec4 a=texelFetch(bones,ivec2(b*3,f),0),c=texelFetch(bones,ivec2(b*3+1,f),0),d=texelFetch(bones,ivec2(b*3+2,f),0);return mat4(vec4(a.x,c.x,d.x,0.),vec4(a.y,c.y,d.y,0.),vec4(a.z,c.z,d.z,0.),vec4(a.w,c.w,d.w,1.));}
void vertex(){
int n=int(nf);int f0=int(floor(fr))%n;int f1=(f0+1)%n;float u=fract(fr);ivec4 j=ivec4(CUSTOM0*255.+.5);vec4 w=CUSTOM1;
mat4 m=mat4(0.);for(int i=0;i<4;i++){if(w[i]>.002)m+=(bn(j[i],f0)*(1.-u)+bn(j[i],f1)*u)*w[i];}
rp=VERTEX;mt=CUSTOM2;vec3 p=(m*vec4(VERTEX,1.)).xyz;NORMAL=normalize(mat3(m)*NORMAL);
float s=mt.z*wind;p+=vec3(sin(tm*9.+rp.x*.5+rp.y*.7)*.5,cos(tm*7.+rp.z+rp.x*.6)*.4,sin(tm*8.+rp.x*.8)*.7)*s;
float g=clamp(grow*1.35-length(rp.xz)*.012-rp.y*.018,0.,1.);g=grow>=1.?1.:g*g*(3.-2.*g);p.y*=mix(.02,1.,g);p.xz*=mix(.35,1.,g);
VERTEX=p;wv=p;}
float h3(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
void fragment(){
vec3 c=pow(COLOR.rgb,vec3(2.2));float ao=COLOR.a;float a=n3(rp*1.3),b=n3(rp*vec3(5.,8.,8.));
float grit=mix(1.,.72+.36*a+.22*b,1.-mt.y*.6);c*=grit*tint*mix(1.45,1.1,mt.y);
if(born<1.){float d=n3(wv*.9)*.7+n3(wv*2.7)*.3;d=d*.8+.1;if(d>born*1.05)discard;EMISSION=edge*smoothstep(.12,0.,born*1.05-d);}
if(gild>0.){float L=dot(c,vec3(.3,.6,.1));float q=gild*mix(.35,1.,smoothstep(.2,.6,mt.y));vec3 g=gild>.9?vec3(1.,.66,.2)*(.32+1.5*L):vec3(.8,.88,1.)*(.2+1.35*L);c=mix(c,g,q);}
ALBEDO=c;ROUGHNESS=clamp(mt.x*(.82+.36*b),.05,1.);METALLIC=max(mt.y,gild*.55);SPECULAR=.42;AO=ao*.75+.25;AO_LIGHT_AFFECT=.45;
float fz=pow(1.-clamp(dot(NORMAL,VIEW),0.,1.),3.);
EMISSION+=c*.07;EMISSION+=pow(COLOR.rgb,vec3(2.2))*mt.w*3.4*(.85+.15*sin(tm*17.+rp.x))+rim*fz;
if(fine>0.){float v=n3(rp*1.4-vec3(0.,tm*2.2,0.));EMISSION+=fine*vec3(.25,.95,1.25)*(smoothstep(.55,.78,v)*1.6+fz*.8);}
if(ghost>0.){ALBEDO*=mix(1.,.35,ghost);EMISSION+=ghost*(vec3(.12,.3,.55)*(.25+1.6*fz)*(.6+.8*n3(wv*.35-vec3(tm*3.,0.,0.))));}
}
