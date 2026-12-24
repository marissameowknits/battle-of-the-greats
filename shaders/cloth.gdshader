shader_type spatial;
render_mode cull_disabled;
uniform sampler2DArray det : filter_linear_mipmap, repeat_enable;
uniform float stone=0.; uniform float flash=0.; uniform vec3 ro; uniform float rs=1.; varying vec3 rest; varying vec3 rn; varying float code;varying float pf;uniform sampler2D pat : source_color,filter_linear_mipmap_anisotropic,repeat_enable;uniform vec4 pr[3];
uniform float fit=0.;uniform vec4 dye=vec4(1.);uniform float turn=1.; uniform float dmg=0.; uniform vec2 yr=vec2(-12.,14.);
float nz3(vec3 q){q+=.9*sin(q.yzx*1.7+vec3(1.3,4.1,.7));q+=.45*sin(q.zxy*3.1+vec3(2.2,.4,5.1));return .5+.25*sin(q.x*1.3+q.y*.7)+.25*sin(q.z*1.9-q.y*1.1);}

void vertex(){rest=ro+CUSTOM0.xyz*rs;rn=CUSTOM1.xyz;code=UV2.x*255./28.;pf=UV2.y*255./60.;}
void fragment(){float ao=COLOR.a,L=floor(code+.5);float sc=L>6.5?.5:L>5.5?.62:L>4.5?.8:L>3.5?.3:L>2.5?1.1:2.9;
	vec3 r=normalize(rn),w=pow(abs(r),vec3(5.));w/=w.x+w.y+w.z;vec3 p=rest*sc;vec3 a=texture(det,vec3(p.zy,L)).rgb,b=texture(det,vec3(p.xz,L)).rgb,c=texture(det,vec3(p.xy,L)).rgb;float d=a.b*w.x+b.b*w.y+c.b*w.z;
	// weave bump from the height in the picture
	vec3 dx=dFdx(VERTEX),dy=dFdy(VERTEX);vec3 N=normalize(NORMAL);if(dot(N,VIEW)<-.12)N=-N;a.rg=a.rg*2.-1.004;b.rg=b.rg*2.-1.004;c.rg=c.rg*2.-1.004;vec3 G=(vec3(0.,a.g,a.r)*w.x+vec3(b.r,0.,b.g)*w.y+vec3(c.r,c.g,0.)*w.z)*64.*sc;float hx=dot(G,dFdx(rest)),hy=dot(G,dFdy(rest));vec3 R1=cross(dy,N),R2=cross(N,dx);float D=dot(dx,R1);vec3 g=sign(D)*(hx*R1+hy*R2);float bs=L>7.5?0.:L>6.5?.03:L>5.5?.012:L>4.5?.05:L>3.5?.01:L>2.5?.012:L>1.5?.007:.009;NORMAL=normalize(abs(D)*N-g*bs);
	ALBEDO=pow(clamp(COLOR.rgb,0.,1.),vec3(2.2))*.86;float gold=0.;
	if(pf>.5){vec4 q=pr[int(clamp(pf-.5,0.,2.))];vec3 rx=dFdx(rest),ry=dFdy(rest);float rr=max(dot(rest.xz,rest.xz),.02),vs=(q.w-q.z)/(q.y-q.x);vec2 pu=vec2(atan(rest.x,rest.z)/6.2831853+.5,q.z+(q.y-rest.y)*vs);vec4 t=textureGrad(pat,pu,vec2((rest.z*rx.x-rest.x*rx.z)/rr/6.2831853,-rx.y*vs),vec2((rest.z*ry.x-rest.x*ry.z)/rr/6.2831853,-ry.y*vs));gold=clamp((1.-t.a)*1.35,0.,1.);ALBEDO=t.rgb*mix(.86,1.,gold);}
	float gb=0.;if(fit>.5&&L<7.5&&!(L>3.5&&L<4.5)&&UV.y<.5){vec3 c=ALBEDO;float lu=dot(c,vec3(.3,.59,.11)),mx=max(c.r,max(c.g,c.b)),mn=min(c.r,min(c.g,c.b)),sa=smoothstep(.25,.6,(mx-mn)/max(mx,.004));
		if(fit<1.5){float C=cos(dye.w),S=sin(dye.w);vec3 k=vec3(.57735);vec3 h=max(c*C+cross(k,c)*S+k*dot(k,c)*(1.-C),0.);h*=lu/max(dot(h,vec3(.3,.59,.11)),.01);vec3 t=c*dye.rgb+dye.rgb*dye.rgb*.055*(1.-smoothstep(.0,.09,lu));ALBEDO=mix(mix(t,h,sa),c,gold);}
		else{float b=smoothstep(.16,.42,lu);if(fit>2.5)b=1.-smoothstep(.05,.2,lu);gb=b;ALBEDO=mix(mix(vec3(.016,.015,.018)+c*.08,vec3(.7,.44,.12)*(.5+min(lu,.6)),b),c,gold);}}
	ROUGHNESS=clamp(UV.x,.03,1.);SPECULAR=L<2.5?.12:.32;METALLIC=clamp(UV.y,0.,1.);if(pf>.5){METALLIC=max(METALLIC,gold*.75);ROUGHNESS=mix(ROUGHNESS,.42,gold);SPECULAR=mix(SPECULAR,.5,gold);}METALLIC=max(METALLIC,gb*.72);ROUGHNESS=mix(ROUGHNESS,.4,gb);bool mt=L>3.5&&L<4.5;
	if(L<7.5)ALBEDO*=mix(1.,.62+.76*d,mt?.12:.8);ROUGHNESS=clamp(ROUGHNESS+(d-.5)*(mt?.22:-.18),.04,1.);ALBEDO*=mix(.5,1.,smoothstep(.12,.8,ao));
	if(L<7.5){vec3 q=rest*.55;q+=.7*sin(q.yzx*1.9+vec3(.4,2.,4.));q+=.35*sin(q.zxy*4.1);float wr=.5+.25*sin(q.x*1.7+q.y)+.25*sin(q.z*2.3-q.y*1.4),lu=dot(ALBEDO,vec3(.3,.59,.11));if(!mt){ALBEDO=mix(vec3(lu),ALBEDO,.8)*mix(.8,1.04,wr);ROUGHNESS=clamp(ROUGHNESS+.1*(wr-.4),.04,1.);}else{ALBEDO*=mix(.86,1.08,wr);ROUGHNESS=clamp(ROUGHNESS+.12*(1.-wr),.04,1.);}}
	if(dmg>.01&&L<7.5){float g=nz3(rest*.7+2.),g2=nz3(rest*2.3+5.);float m=smoothstep(1.-dmg*.6,1.12-dmg*.42,g*.7+g2*.38)+.5*dmg*smoothstep(yr.x+7.,yr.x,rest.y);m=clamp(m,0.,1.);ALBEDO=mix(ALBEDO,mix(ALBEDO*.45,vec3(.17,.135,.1),.45),m*.8);ROUGHNESS=mix(ROUGHNESS,.88,m*(mt?.6:.9));if(mt)METALLIC*=1.-.55*m;}
	if(L<7.5&&!mt)ALBEDO+=vec3(.021,.02,.023)*(.5+d)*(1.-smoothstep(0.,.09,dot(ALBEDO,vec3(.3,.59,.11))));
	if(L<7.5&&!mt){RIM=L>4.5?.35:.22;RIM_TINT=.85;}
#include "stone.gdshaderinc"
	AO=clamp(ao,0.,1.);AO_LIGHT_AFFECT=.4;float nv=clamp(dot(NORMAL,VIEW),0.,1.);EMISSION=ge+vec3(1.,.86,.66)*flash*(.03+1.5*pow(1.-nv,3.));}
