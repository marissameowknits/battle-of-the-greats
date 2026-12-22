shader_type spatial;
render_mode cull_disabled,alpha_to_coverage;
uniform sampler2D map : filter_linear_mipmap_anisotropic;
uniform float stone=0.; uniform float flash=0.; uniform float turn=1.; uniform float dmg=0.; uniform vec2 yr=vec2(0.); varying vec3 T; varying float sr;
void fragment(){vec4 s=texture(map,UV);float a=s.a*smoothstep(0.,.05,UV.y+.03);vec3 N=normalize(NORMAL);if(dot(N,VIEW)<0.)N=mix(N,-N,.65);NORMAL=normalize(N);
	vec3 t=dFdy(VERTEX)*dFdx(UV.x)-dFdx(VERTEX)*dFdy(UV.x);T=normalize(normalize(t+vec3(1e-6))+N*(s.r-.5)*.35);sr=s.r;
	vec3 c=pow(clamp(COLOR.rgb,0.,1.),vec3(2.2))*.8*(.45+.9*s.r)*(.42+.58*smoothstep(0.,.5,UV.y));if(stone>.5&&turn>.86)c=(stone>2.5?vec3(.95,.6,.2):stone>1.5?vec3(.36,.19,.09):vec3(.56,.545,.51))*(.55+.5*s.r);
	c=mix(c,c*.6+vec3(.03,.025,.02),dmg*.5);ALBEDO=c;ROUGHNESS=.75;SPECULAR=.15;ALPHA=smoothstep(.3,.62,a);ALPHA_SCISSOR_THRESHOLD=.4;ALPHA_ANTIALIASING_EDGE=.25;ALPHA_TEXTURE_COORDINATE=UV*vec2(256.,512.);EMISSION=vec3(1.,.86,.66)*flash*.12;}
float kk(vec3 t,vec3 h,float e){float d=dot(t,h);return pow(sqrt(max(0.,1.-d*d)),e);}
void light(){float w=clamp(dot(NORMAL,LIGHT)*.55+.45,0.,1.)*mix(.35,1.,ATTENUATION);DIFFUSE_LIGHT+=LIGHT_COLOR*w*.32;vec3 H=normalize(LIGHT+VIEW);float m=clamp(w*1.4-.2,0.,1.)*ATTENUATION*(1.-stone);SPECULAR_LIGHT+=LIGHT_COLOR*m*(.4+sr)*(kk(normalize(T-NORMAL*.1),H,110.)*.03+kk(normalize(T+NORMAL*.12),H,18.)*ALBEDO*.35);}
