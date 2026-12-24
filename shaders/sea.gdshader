shader_type spatial;
render_mode cull_disabled,depth_draw_always;
// UV.x runs over the wave, UV.y along it. mode 0: a breaker, 1: rough water round a ship
uniform float mode=0.;uniform float tm=0.;uniform float up=1.;uniform float seed=0.;uniform float dirt=0.;
varying float fo;varying float th;varying vec3 wp;
float h2(vec2 p){p=fract(p*vec2(.1031,.103));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*7.3);}
float n2(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return n2(p)*.5+n2(p*2.1+7.)*.27+n2(p*4.3+3.)*.15+n2(p*9.1)*.08;}
vec3 brk(vec2 u){float t=u.x,z=(u.y-.5)*30.;float e=smoothstep(1.02,.66,u.y)*smoothstep(-.05,.12,u.y);float H=12.5*up*e*(.88+.16*sin(z*.33+seed+tm*1.4)+.07*sin(z*.9-tm*3.));
// back slope, crest, then a hollow curling face
vec2 a;if(t<.5){float q=t/.5;a=vec2(-15.*(1.-q)*(1.-q*.25),pow(q,2.1));a.x+=2.6*q;}else if(t<.72){float q=(t-.5)/.22;float w=q*2.5;a=vec2(2.6+2.5*sin(w),1.-.17*(1.-cos(w)));}else{float q=(t-.72)/.28;a=mix(vec2(4.1,.70),vec2(1.0,.42),q*(2.-q))+vec2(3.6*q*q,-.42*q*q);}
return vec3((a.x*1.25+(1.-e)*-3.+1.4*sin(z*.21+seed))*mix(.6,1.,up),a.y*H,z);}
vec3 sw(vec2 u){vec2 p=(u-.5)*vec2(74.,30.);float e=smoothstep(1.,.55,length((u-.5)*2.));float y=(sin(p.x*.33-tm*5.+p.y*.2)*.7+sin(p.x*.71+p.y*.5-tm*7.)*.35+fb(p*.35+vec2(-tm*3.,0.))*2.2-.6)*e;return vec3(p.x,y*up-1.6*(1.-e*up),p.y);}
vec3 P(vec2 u){vec3 q=mode<.5?brk(u):sw(u);q+=vec3(0.,(fb(q.xz*.5+vec2(tm*4.,seed))-.5)*1.3*up,0.)*(mode<.5?1.:.4);return q;}
void vertex(){vec3 a=P(UV),b=P(UV+vec2(.012,0.)),c=P(UV+vec2(0.,.012));VERTEX=a;NORMAL=normalize(cross(c-a,b-a)+vec3(0.,1e-5,0.));wp=a;
if(mode<.5){fo=smoothstep(.40,.50,UV.x)*smoothstep(.70,.54,UV.x)*.95+smoothstep(.88,1.,UV.x)*1.0;th=smoothstep(.5,.62,UV.x)*smoothstep(1.02,.8,UV.x);}else{fo=.18+smoothstep(.2,1.4,a.y)*.6+smoothstep(.62,1.,length((UV-.5)*2.))*.7;th=0.;}}
void fragment(){vec2 q=vec2(UV.x*(mode<.5?26.:60.),UV.y*30.);float a=fb(q*vec2(.5,.62)+vec2(-tm*7.,seed)),b=fb(q*1.7+vec2(-tm*11.,3.)),s=fb(vec2(q.x*.5-tm*9.,q.y*2.2+sin(q.x*.5)*.6));
float foam=smoothstep(.50,.30,a+b*.4-fo*.42)*.95+smoothstep(.6,.8,s)*th*.4;foam=clamp(foam,0.,1.);
vec3 deep=mix(vec3(.004,.045,.06),vec3(.07,.055,.025),dirt),lit=mix(vec3(.01,.26,.27),vec3(.2,.16,.07),dirt);
ALBEDO=mix(mix(deep,lit,th*.55+.25*b),vec3(.6,.8,.86),foam);ROUGHNESS=mix(.07,.75,foam);SPECULAR=.6;METALLIC=0.;
vec3 nn=NORMAL;float dx=fb(q*1.3+vec2(.3-tm*8.,0.))-fb(q*1.3+vec2(-.3-tm*8.,0.)),dz=fb(q*1.3+vec2(-tm*8.,.3))-fb(q*1.3+vec2(-tm*8.,-.3));NORMAL=normalize(nn+(VIEW_MATRIX*vec4(dx,0.,dz,0.)).xyz*1.5*(1.-foam*.5));
EMISSION=lit*(.10+.35*th*(1.-foam))+vec3(.05,.09,.1)*foam;
float ed=mode<.5?smoothstep(0.,.12,UV.x)*smoothstep(0.,.1,UV.y)*smoothstep(1.,.93,UV.y):smoothstep(1.,.75,length((UV-.5)*2.)+.25*(a-.5));if(ed<.25+.5*b)discard;}
