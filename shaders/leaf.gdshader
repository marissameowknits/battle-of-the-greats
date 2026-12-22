shader_type spatial;
render_mode cull_disabled;
uniform sampler2D map : source_color, filter_linear_mipmap; uniform vec4 tint : source_color = vec4(1.); uniform float cut=.45; uniform float wind=1.;
void vertex(){float ph=MODEL_MATRIX[3].x*.31+MODEL_MATRIX[3].y*.2;VERTEX.x+=wind*.05*sin(TIME*1.6+ph)*(1.-UV.y);VERTEX.y+=wind*.03*sin(TIME*2.3+ph*1.7)*(1.-UV.y);}
void fragment(){vec4 t=texture(map,UV);if(t.a<cut)discard;ALBEDO=t.rgb*tint.rgb*COLOR.rgb;ROUGHNESS=.8;SPECULAR=.25;BACKLIGHT=ALBEDO*.35;}
