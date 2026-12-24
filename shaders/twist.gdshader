shader_type spatial;
render_mode unshaded,blend_mix,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled;
// dust wound round a funnel. several shells, one inside the other
uniform float tm=0.;uniform float shell=0.;uniform vec4 col:source_color=vec4(.35,.28,.2,1.);uniform vec4 lit:source_color=vec4(.8,.68,.5,1.);uniform float up=1.;
varying float y;varying vec3 vn;
float h2(vec2 p){p=fract(p*vec2(.1031,.103));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*7.3);}
float n2(vec2 x,float w){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);vec2 a=vec2(mod(i.x,w),i.y),b=vec2(mod(i.x+1.,w),i.y);return mix(mix(h2(a),h2(b),f.x),mix(h2(a+vec2(0,1)),h2(b+vec2(0,1)),f.x),f.y);}
void vertex(){y=UV.y;float a=UV.x*TAU;float r=(1.1+pow(y,1.55)*7.6)*(1.-shell*.26)*(.9+.12*sin(y*9.-tm*6.));vec2 o=vec2(sin(y*3.6-tm*2.7),cos(y*3.1-tm*2.1))*1.6*y+vec2(sin(tm*3.),0.)*(1.-y)*.4;VERTEX=vec3(cos(a)*r+o.x,y*30.*up,sin(a)*r*.8+o.y);vn=vec3(cos(a),-.35,sin(a));NORMAL=vn;}
void fragment(){float a=UV.x,s=tm*(1.25-y*.45)+shell*.37;
float w=y*5.5;float n=n2(vec2(a*6.+s*6.+w,y*4.5-tm*.8),6.)*.5+n2(vec2(a*14.+s*14.+w*2.4,y*8.-tm*1.6),14.)*.3+n2(vec2(a*34.+s*34.+w*6.,y*13.-tm*2.4),34.)*.2;
float v=n2(vec2(a*3.+s*3.+y*7.,y*2.2+shell*5.),3.);float d=smoothstep(.38,.78,n*.75+v*.38);
float f=abs(dot(normalize(NORMAL),VIEW));float e=smoothstep(.0,.45,f);float l=.5+.5*dot(normalize(vn),normalize(vec3(.5,.7,.6)));
ALBEDO=mix(col.rgb*.55,lit.rgb,l*.65+n*.5-.15)*(.55+.6*n);ALPHA=clamp(d*(.45+.5*e)*smoothstep(0.,.05,y)*smoothstep(1.,.72,y)*up*.8,0.,.8);}
