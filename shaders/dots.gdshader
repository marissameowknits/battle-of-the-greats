shader_type spatial;
render_mode unshaded,blend_add,cull_disabled,depth_draw_never,shadows_disabled,fog_disabled;
void vertex(){float sx=length(MODEL_MATRIX[0].xyz);vec4 p=VIEW_MATRIX*vec4(MODEL_MATRIX[3].xyz,1.);p.xy+=VERTEX.xy*sx;POSITION=PROJECTION_MATRIX*p;}
void fragment(){float d=length(UV-.5)*2.;float a=d<.2?mix(1.,.55,d/.2):d<.5?mix(.55,.14,(d-.2)/.3):mix(.14,0.,clamp((d-.5)/.5,0.,1.));ALBEDO=COLOR.rgb*COLOR.a*a;}
