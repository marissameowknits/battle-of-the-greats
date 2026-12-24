shader_type spatial;
render_mode unshaded,blend_premul_alpha,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled;
// smoke that carries fire: custom = heat, turn, picture, wear
uniform sampler2D tex:filter_linear_mipmap,repeat_disable;
varying flat vec4 k;varying flat vec4 co;
void vertex(){k=INSTANCE_CUSTOM;co=COLOR;float sx=length(MODEL_MATRIX[0].xyz);vec4 p=VIEW_MATRIX*vec4(MODEL_MATRIX[3].xyz,1.);float c=cos(k.y),s=sin(k.y);p.xy+=mat2(vec2(c,s),vec2(-s,c))*VERTEX.xy*sx;POSITION=PROJECTION_MATRIX*p;}
void fragment(){int v=int(k.z+.5);vec2 u=UV*.5*.98+.005+vec2(float(v%2),float(v/2))*.5;vec3 t=texture(tex,u).rgb;float d=smoothstep(k.w,k.w+.38+.5*(1.-min(k.x,1.)),t.r)*co.a;
float h=k.x*(.35+1.1*t.r)*(.55+.75*t.b);vec3 f=vec3(2.3,.55,.07)*pow(h,1.5)+vec3(1.5,1.35,.5)*pow(max(0.,h-.62),2.)*2.2;
float s=clamp(k.x*1.3,0.,1.);ALBEDO=(co.rgb*mix(.42,1.25,t.g)*(1.-s*.85)+f)*d;ALPHA=d*(1.-s*.72);PREMUL_ALPHA_FACTOR=1.;}
