shader_type spatial;
render_mode cull_disabled;
uniform float thin=0.;
void vertex(){NORMAL=normalize(NORMAL);}
void fragment(){ALBEDO=COLOR.rgb;ROUGHNESS=mix(.9,.3,COLOR.a);EMISSION=COLOR.rgb*max(0.,max(COLOR.r,COLOR.g)-1.)*.6;SPECULAR=.4;BACKLIGHT=vec3(thin*.3);}
