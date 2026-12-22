shader_type spatial;
render_mode unshaded,cull_disabled,depth_draw_always,shadows_disabled,fog_disabled;
uniform vec3 c; uniform vec3 d; varying vec3 w;
void vertex(){w=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;}
void fragment(){vec3 n=normalize(NORMAL);float e=pow(1.-abs(dot(n,normalize(VIEW))),1.5);float l=clamp(dot(n,normalize(vec3(.4,.8,.5))),0.,1.);ALBEDO=(c*(.16+.5*l)+d*e*2.6)*(.85+.15*sin(w.y*5.-TIME*9.));ALPHA=.5+.5*e;}
