shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled;
float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.2)))*43758.5);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
void fragment(){vec2 u=UV;float e=abs(dot(normalize(NORMAL),normalize(VIEW)));vec2 p=vec2(u.x*14.+TIME*9.+u.y*7.,u.y*13.);float k=n(p)*.6+n(p*vec2(2.1,1.7))*.4;ALBEDO=mix(vec3(.22,.3,.42),vec3(1.3,1.5,1.8),k*k*1.3);ALPHA=.9*smoothstep(.34,.75,k)*(.35+.65*e)*smoothstep(0.,.06,u.y)*(1.-smoothstep(.86,1.,u.y));}
