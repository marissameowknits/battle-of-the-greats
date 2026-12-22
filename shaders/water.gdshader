shader_type spatial;
render_mode cull_disabled;
uniform vec3 c; varying vec3 wp;
float h(vec2 p){return fract(sin(dot(p,vec2(12.98,78.2)))*43758.5);}
float nn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
float wv(vec2 p){return nn(p+TIME*.7)+.5*nn(p*2.1-TIME*.9)+.25*nn(p*4.3+TIME*1.3);}
void vertex(){wp=VERTEX;VERTEX.y+=.3*(sin(VERTEX.x*.09+TIME*1.1)+.7*sin(VERTEX.z*.13+TIME*.8+VERTEX.x*.04));}
void fragment(){vec2 p=wp.xz*vec2(.16,.34);float e=.12,a=wv(p),b=wv(p+vec2(e,0.)),d=wv(p+vec2(0.,e));vec3 g=normalize(vec3((a-b)*1.6,1.,(a-d)*1.6));NORMAL=normalize((VIEW_MATRIX*vec4(g,0.)).xyz);ALBEDO=c+vec3(.5)*smoothstep(1.32,1.6,a)*.25;ROUGHNESS=.12;METALLIC=.1;}
