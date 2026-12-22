shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled;
uniform vec3 c; uniform vec3 v; uniform float s=1.; uniform float f=0.; uniform float pet=0.;
varying float a; varying vec4 q;
void vertex(){vec4 r=INSTANCE_CUSTOM;vec3 p=MODEL_MATRIX[3].xyz;float t=TIME;p+=v*t*(.5+r.x);p.x+=sin(t*(.5+r.y)+r.z*6.)*2.5;p.z+=cos(t*(.4+r.z)+r.y*6.)*2.;p.y+=f*sin(t*.7+r.x*6.)*3.;p.x=mod(p.x+23.,150.)-23.;p.y=mod(p.y,60.)*(1.-.75*f);q=r;a=f>.5?pow(max(0.,sin(t*(1.+r.y)+r.x*20.)),3.):.55+.45*r.w;vec4 e=VIEW_MATRIX*vec4(p,1.);e.xy+=VERTEX.xy*s*(.5+r.w);POSITION=PROJECTION_MATRIX*e;}
void fragment(){vec2 p=UV-.5;float t=TIME*(1.+q.x*2.)+q.y*9.;if(pet>.5){p=mat2(vec2(cos(t),-sin(t)),vec2(sin(t),cos(t)))*p;p.y*=1.6+1.2*sin(t*1.7);}float d=length(p);float k=pet>.5?1.-smoothstep(.3,.36,d):1.-smoothstep(0.,.5,d);k*=pet>.5?1.:k;ALBEDO=c*(pet>.5?.7+.5*q.z:1.);ALPHA=k*a;}
