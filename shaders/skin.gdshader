shader_type spatial;
uniform sampler2D map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D nm : hint_normal, filter_linear_mipmap;
uniform sampler2DArray det : filter_linear_mipmap, repeat_enable;
uniform float stone=0.; uniform float flash=0.; uniform vec3 ro; uniform float rs=1.; varying vec3 rest; varying vec3 rn;
uniform float turn=1.; uniform float dmg=0.; uniform vec2 yr=vec2(-12.,14.);
float nz3(vec3 q){q+=.9*sin(q.yzx*1.7+vec3(1.3,4.1,.7));q+=.45*sin(q.zxy*3.1+vec3(2.2,.4,5.1));return .5+.25*sin(q.x*1.3+q.y*.7)+.25*sin(q.z*1.9-q.y*1.1);}

void vertex(){rest=ro+CUSTOM0.xyz*rs;rn=CUSTOM1.xyz;}
float dh(float sc,float L){vec3 w=pow(abs(normalize(rn)),vec3(5.));w/=w.x+w.y+w.z;vec3 p=rest*sc;return texture(det,vec3(p.zy,L)).b*w.x+texture(det,vec3(p.xz,L)).b*w.y+texture(det,vec3(p.xy,L)).b*w.z;}
void fragment(){float ao=COLOR.r,d=dh(1.4,0.);ALBEDO=texture(map,UV).rgb*(.95+.1*d);NORMAL_MAP=texture(nm,UV).rgb;NORMAL_MAP_DEPTH=.9;ROUGHNESS=clamp(.5-.22*(d-.5),.2,1.);SPECULAR=.42;
	if(dmg>.01){float g=nz3(rest*.85),g2=nz3(rest*2.6+7.);float m=smoothstep(1.02-dmg*.55,1.12-dmg*.4,g*.75+g2*.35);ALBEDO=mix(ALBEDO,ALBEDO*vec3(.52,.42,.36)+vec3(.02,.016,.012),m*.8);float br=smoothstep(.74,.92,nz3(rest*1.25+vec3(3.,9.,1.)))*smoothstep(.45,1.,dmg);ALBEDO*=mix(vec3(1.),vec3(.8,.5,.52),br*.8);ROUGHNESS=mix(ROUGHNESS-.13*dmg,.75,m);}
#include "stone.gdshaderinc"
	else{BACKLIGHT=ALBEDO*vec3(.2,.045,.025)*ao;SSS_STRENGTH=.22;RIM=.18;RIM_TINT=.6;}
	AO=clamp(ao,0.,1.);AO_LIGHT_AFFECT=.4;float nv=clamp(dot(NORMAL,VIEW),0.,1.);EMISSION=ge+vec3(1.,.86,.66)*flash*(.03+1.5*pow(1.-nv,3.));}
