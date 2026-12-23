shader_type spatial;
render_mode cull_disabled,alpha_to_coverage;
uniform sampler2D map : filter_linear_mipmap_anisotropic;
uniform float stone=0.; uniform float flash=0.; uniform float turn=1.; uniform float dmg=0.; uniform vec2 yr=vec2(0.); varying vec3 T; varying float sr;
uniform vec3 hd[7]; uniform vec3 hl[7]; uniform float sg=1.; uniform float ht=0.; uniform mat4 ci; uniform mat4 cf; uniform vec4 el=vec4(-99.,0.,1.,1.);
void vertex(){float l=UV2.x*12.,r=UV2.y;if(l>.01){float t=clamp(l*(.92+.16*r)/sg,0.,5.999),a=r*6.2832;int i=int(t);
	vec3 o=mix(mix(hd[i],hd[i+1],fract(t)),mix(hl[i],hl[i+1],fract(t)),r*.8);float w=min(l,5.)*.012*(1.-min(stone,1.));o+=vec3(sin(ht*2.1+a+l*.8),0.,cos(ht*1.7+a*3.+l*.6))*w;VERTEX+=o;
	if(COLOR.a>.5){vec3 c=(ci*vec4(VERTEX,1.)).xyz;float u=clamp(c.y-el.x+1.,0.,1.),R=sqrt(max(0.,1.-u*u));vec2 e=vec2(c.x/el.z,(c.z-el.y)/el.w);float n=length(e);if(n<R&&n>.01&&c.y>el.x-7.){e*=(R+(r-.3)*.12)/n;c.xz=vec2(e.x*el.z,e.y*el.w+el.y);VERTEX=(cf*vec4(c,1.)).xyz;}}}}
void fragment(){vec4 s=texture(map,UV);float a=s.a*smoothstep(0.,.05,UV.y+.03);vec3 N=normalize(NORMAL);if(dot(N,VIEW)<0.)N=mix(N,-N,.65);NORMAL=normalize(N);
	vec3 t=dFdy(VERTEX)*dFdx(UV.x)-dFdx(VERTEX)*dFdy(UV.x);T=normalize(normalize(t+vec3(1e-6))+N*(s.r-.5)*.35);sr=s.r;
	vec3 c=pow(clamp(COLOR.rgb,0.,1.),vec3(2.2))*.8*(.45+.9*s.r)*(.42+.58*smoothstep(0.,.5,UV.y));if(stone>.5&&turn>.86)c=(stone>2.5?vec3(.95,.6,.2):stone>1.5?vec3(.36,.19,.09):vec3(.56,.545,.51))*(.55+.5*s.r);
	c=mix(c,c*.6+vec3(.03,.025,.02),dmg*.5);ALBEDO=c;ROUGHNESS=.75;SPECULAR=.15;ALPHA=smoothstep(.3,.62,a);ALPHA_SCISSOR_THRESHOLD=.4;ALPHA_ANTIALIASING_EDGE=.25;ALPHA_TEXTURE_COORDINATE=UV*vec2(256.,512.);EMISSION=vec3(1.,.86,.66)*flash*.12;}
float kk(vec3 t,vec3 h,float e){float d=dot(t,h);return pow(sqrt(max(0.,1.-d*d)),e);}
void light(){float w=clamp(dot(NORMAL,LIGHT)*.55+.45,0.,1.)*mix(.35,1.,ATTENUATION);DIFFUSE_LIGHT+=LIGHT_COLOR*w*.32;vec3 H=normalize(LIGHT+VIEW);float m=clamp(w*1.4-.2,0.,1.)*ATTENUATION*(1.-stone);SPECULAR_LIGHT+=LIGHT_COLOR*m*(.4+sr)*(kk(normalize(T-NORMAL*.1),H,110.)*.03+kk(normalize(T+NORMAL*.12),H,18.)*ALBEDO*.35);}
