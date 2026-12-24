shader_type spatial;
render_mode unshaded,blend_add,cull_back,depth_draw_never,shadows_disabled,fog_disabled;
uniform float tm=0.;uniform float pw=1.;uniform vec4 ca:source_color=vec4(.3,1.,.6,1.);uniform vec4 cb:source_color=vec4(.2,.6,1.,1.);varying vec3 p;
float h3(vec3 q){q=fract(q*.3183+.1);q*=17.;return fract(q.x*q.y*q.z*(q.x+q.y+q.z));}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
void vertex(){p=VERTEX;VERTEX*=1.+.05*sin(tm*20.+VERTEX.y*4.);}
void fragment(){float f=1.-abs(dot(NORMAL,VIEW));float n=abs(n3(p*2.4+vec3(0.,-tm*3.,tm))*2.-1.),m=abs(n3(p*5.+vec3(tm*2.,-tm*5.,0.))*2.-1.);float v=pow(1.-n,7.)+.6*pow(1.-m,9.);ALBEDO=(ca.rgb*(pow(f,2.6)*1.5+v*1.7)+cb.rgb*(.10+.35*f))*pw;}
