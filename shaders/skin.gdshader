shader_type spatial;
uniform sampler2D map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D nm : hint_normal, filter_linear_mipmap;
uniform sampler2DArray det : filter_linear_mipmap, repeat_enable;
uniform float stone=0.; uniform float flash=0.; uniform vec3 ro; uniform float rs=1.; varying vec3 rest; varying vec3 rn;
void vertex(){rest=ro+CUSTOM0.xyz*rs;rn=CUSTOM1.xyz;}
float dh(float sc,float L){vec3 w=pow(abs(normalize(rn)),vec3(5.));w/=w.x+w.y+w.z;vec3 p=rest*sc;return texture(det,vec3(p.zy,L)).b*w.x+texture(det,vec3(p.xz,L)).b*w.y+texture(det,vec3(p.xy,L)).b*w.z;}
void fragment(){float ao=COLOR.r,d=dh(1.4,0.);ALBEDO=texture(map,UV).rgb*(.95+.1*d);NORMAL_MAP=texture(nm,UV).rgb;NORMAL_MAP_DEPTH=.9;ROUGHNESS=clamp(.47-.22*(d-.5),.2,1.);SPECULAR=.42;
#include "stone.gdshaderinc"
	else BACKLIGHT=ALBEDO*vec3(.16,.035,.02)*ao;
	AO=clamp(ao,0.,1.);AO_LIGHT_AFFECT=.4;float nv=clamp(dot(NORMAL,VIEW),0.,1.);EMISSION=vec3(1.,.86,.66)*flash*(.25+1.6*pow(1.-nv,2.));}
