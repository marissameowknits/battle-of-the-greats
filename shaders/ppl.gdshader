shader_type spatial;
render_mode cull_disabled;
// real people as pictures: 4 people by 10 poses, always turned to the camera
uniform sampler2D dt : filter_nearest; uniform int rows=1; uniform float uCh=0.; uniform float uW=0.;
uniform sampler2D map : source_color, filter_linear_mipmap; uniform sampler2D mk : filter_linear_mipmap;
varying flat vec3 vC; varying flat vec4 vR; varying vec2 q; varying flat vec2 cell;
void vertex(){
	ivec2 id=ivec2(INSTANCE_ID%128,INSTANCE_ID/128);
	vR=texelFetch(dt,id+ivec2(0,rows*4),0); vC=texelFetch(dt,id+ivec2(0,rows),0).rgb;
	float ph=vR.x, on=clamp(uCh*2.4-vR.y*.7,0.,1.), idl=smoothstep(.95,1.,sin(TIME*.23+ph*7.));
	float e=max(on,idl*.7), who=floor(fract(vR.z*7.31+vR.w*3.7)*3.999), fr;
	float b=step(.5,fract(TIME*(1.7+vR.w*.9)+ph));
	if(e<.35){ float s=fract(TIME*.05+ph); fr=s<.45?0.:(s<.8?1.:9.); }
	else fr=(vR.y<.36?2.:(vR.y<.68?4.:6.))+b;
	cell=vec2(fr,who); q=UV; if(vR.w>.5)q.x=1.-q.x;
	vec3 p=VERTEX;
	float up=p.y+3.5;
	p.x+=up*(.018*sin(TIME*(.7+vR.y)+ph)+.03*e*sin(TIME*(3.+vR.y)+ph));
	p.y+=e*abs(sin(TIME*(4.+vR.w*2.)+ph))*.42*step(.35,e);
	vec3 o=MODEL_MATRIX[3].xyz, d=CAMERA_POSITION_WORLD-o; d.y=0.; d=normalize(d);
	float s=length(MODEL_MATRIX[1].xyz)*(.93+.12*vR.x*.16);
	vec3 w=o+vec3(d.z,0.,-d.x)*p.x*s+vec3(0.,p.y*s,0.);
	POSITION=PROJECTION_MATRIX*VIEW_MATRIX*vec4(w,1.); VERTEX=(VIEW_MATRIX*vec4(w,1.)).xyz;
	NORMAL=normalize(VIEW_MATRIX*vec4(d+vec3(0.,.45,0.),0.)).xyz;
}
void fragment(){
	vec2 uv=(cell+clamp(q,vec2(.004),vec2(.996)))/vec2(10.,4.);
	vec4 t=texture(map,uv);
	vec2 px=fwidth(uv*vec2(1600.,1280.)); float lod=max(0.,log2(max(px.x,px.y)));
	if(t.a*(1.+lod*.25)<.5)discard;
	float m=texture(mk,uv).r, l=dot(t.rgb,vec3(.3,.59,.11));
	float k=(uW>1.5&&uW<2.5?.3:.72)*step(.3,fract(vR.y*5.3));
	vec3 c=mix(t.rgb,vC*vC*(l*3.2+.06)+vC*l*.8,m*k);
	ALBEDO=pow(c,vec3(1.12))*(uW>2.5?1.55:(uW>.5?.86:1.1)); ROUGHNESS=.9; SPECULAR=.15;
}
