shader_type spatial;
render_mode unshaded,blend_add,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled;
// crescents and rings of light. UV.x along, UV.y across (1 = outer edge)
uniform float tm=0.;uniform vec4 ca:source_color=vec4(1.);uniform vec4 cb:source_color=vec4(1.);uniform float pw=1.;uniform float rib=0.;
float h2(vec2 p){p=fract(p*vec2(.1031,.103));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*7.3);}
float n2(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
void fragment(){float e=sin(UV.x*PI);float y=UV.y;float s=n2(vec2(UV.x*7.-tm*2.,y*13.))*.6+n2(vec2(UV.x*22.-tm*5.,y*40.))*.4;float core=smoothstep(.8,.97,y)*smoothstep(1.,.985,y);float tail=pow(y,2.6)*(.25+1.1*s*s)*mix(1.,.5+.5*sin(y*60.-tm*30.),rib);
ALBEDO=(ca.rgb*core*4.5+cb.rgb*tail*1.7)*pow(e,.7)*pw;}
