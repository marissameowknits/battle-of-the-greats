shader_type spatial;
render_mode unshaded,blend_add,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled;
varying float k;
float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.2)))*43758.5);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
void vertex(){k=MODEL_MATRIX[3].x;float sx=length(MODEL_MATRIX[0].xyz),sy=length(MODEL_MATRIX[1].xyz);vec4 c=VIEW_MATRIX*vec4(MODEL_MATRIX[3].xyz,1.);c.xy+=VERTEX.xy*vec2(sx,sy);POSITION=PROJECTION_MATRIX*c;}
void fragment(){vec2 p=vec2(UV.x,1.-UV.y);float t=TIME*1.7+k;float q=n(vec2(p.x*5.,p.y*4.-t*2.))*.6+n(vec2(p.x*11.,p.y*8.-t*3.4))*.4;float x=abs(p.x-.5+(q-.5)*.28*p.y)*2.;float f=(1.-smoothstep(0.,1.,x/(.75-.62*p.y+.05)))*smoothstep(0.,.08,p.y)*(1.-smoothstep(.35,1.,p.y+q*.35));f*=.6+q;ALBEDO=vec3(3.4,1.25,.22)*f+vec3(1.6,1.2,.6)*f*f*f;}
