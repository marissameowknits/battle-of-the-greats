shader_type sky;
render_mode use_quarter_res_pass;
uniform sampler2D pan : filter_linear, repeat_enable;
uniform vec3 gnd; uniform vec3 kd; uniform vec3 kc; uniform vec3 rd; uniform vec3 rc;
void sky(){
	vec3 d=EYEDIR;
	vec3 q=texture(pan,vec2(atan(d.x,-d.z)/6.2831853+.5,acos(clamp(d.y,-1.,1.))/3.14159265)).rgb;
	q=q*q*6.;
	if(AT_CUBEMAP_PASS){
		q=min(q,vec3(3.));
		q=mix(q,gnd,smoothstep(.0,-.12,d.y));
		q+=kc*5.*smoothstep(.985,.995,dot(d,kd))+rc*3.2*smoothstep(.985,.995,dot(d,rd));
	}
	COLOR=q;
}
