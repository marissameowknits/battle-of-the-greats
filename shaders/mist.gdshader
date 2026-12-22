shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled;
uniform vec3 c=vec3(1.); uniform float op=.2; uniform float sp=1.;
void vertex(){float sx=length(MODEL_MATRIX[0].xyz),sy=length(MODEL_MATRIX[1].xyz);vec3 w=MODEL_MATRIX[3].xyz;w.x=52.4-140.+mod(w.x-52.4+140.+TIME*sp,280.);vec4 p=VIEW_MATRIX*vec4(w,1.);p.xy+=VERTEX.xy*vec2(sx,sy);POSITION=PROJECTION_MATRIX*p;}
void fragment(){float d=length(UV-.5)*2.;float a=d<.2?mix(1.,.55,d/.2):d<.5?mix(.55,.14,(d-.2)/.3):mix(.14,0.,clamp((d-.5)/.5,0.,1.));ALBEDO=c;ALPHA=a*op;}
