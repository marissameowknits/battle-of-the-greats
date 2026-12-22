shader_type spatial;
render_mode cull_disabled;
uniform sampler2D dt : filter_nearest; uniform int rows=1; uniform float uCh=0.; uniform float uW=0.;
varying flat vec3 vS; varying flat vec3 vC; varying flat vec3 vD; varying flat vec3 vH; varying vec3 vL; varying flat vec4 vR; varying vec2 vQ; varying float vJ;
mat2 ro(float a){float s=sin(a),c=cos(a);return mat2(vec2(c,s),vec2(-s,c));}
float el(vec2 p,vec2 r){return 1.-smoothstep(.75,1.25,length(p/r));}
void vertex(){ivec2 id=ivec2(INSTANCE_ID%128,INSTANCE_ID/128);vS=texelFetch(dt,id,0).rgb;vC=texelFetch(dt,id+ivec2(0,rows),0).rgb;vD=texelFetch(dt,id+ivec2(0,rows*2),0).rgb;vH=texelFetch(dt,id+ivec2(0,rows*3),0).rgb;vR=texelFetch(dt,id+ivec2(0,rows*4),0);vQ=UV;
vec3 q_=VERTEX,p0=VERTEX;float ph=vR.x,on=smoothstep(0.,1.,clamp(uCh*2.4-vR.y*.7,0.,1.)),idl=smoothstep(.93,1.,sin(TIME*.23+ph*7.));float e_=max(on,idl*.7);vJ=e_;float ar=vQ.y;
   if(ar!=0.){float hi=vR.w<.75?1.:0.,sh=sin(TIME*(9.+vR.w*4.)+ph+ar*vR.y*2.);
    float bend=ar*(.12+e_*(hi>.5?mix(.35,.95,vR.w)+.22*sh:-1.15)),fold=e_*(hi>.5?.15:1.5+.3*sin(TIME*15.+ph))+.18;
    if(q_.y<-1.45){vec3 el=vec3(0.,-1.45,0.);q_-=el;q_.xy=ro(bend)*q_.xy;NORMAL.xy=ro(bend)*NORMAL.xy;q_.yz=ro(-fold)*q_.yz;NORMAL.yz=ro(-fold)*NORMAL.yz;q_+=el;}
    float up=ar*(.17+e_*(hi>.5?mix(1.75,2.35,vR.y)+.18*sh:.3));float fw=-(.06+e_*.35);q_.xy=ro(up)*q_.xy;NORMAL.xy=ro(up)*NORMAL.xy;q_.yz=ro(fw)*q_.yz;NORMAL.yz=ro(fw)*NORMAL.yz;
    q_+=vec3(ar*1.3,1.86,0.);}
   if(vQ.x==6.&&vR.y<.5)q_=vec3(0.,3.6,-.2);if(vQ.x==7.&&vR.z<.5)q_=vec3(0.,4.,-.2);if(vQ.x==5.&&vR.w>.93)q_=mix(vec3(0.,3.9,-.05),q_,.9);
   float tr=.035*sin(TIME*(.7+vR.y)+ph)*(1.+e_);if(vQ.x==2.||vQ.x>=5.||(vQ.x==1.&&p0.y>3.2)){float ty=.22*sin(TIME*.5+ph*3.);vec2 o2=q_.xz;q_.xz=ro(ty)*o2;NORMAL.xz=ro(ty)*NORMAL.xz;}q_.x+=q_.y*tr;q_.y+=e_*abs(sin(TIME*(5.+vR.w*2.)+ph))*.5*(on>.01?1.:0.);vL=p0;VERTEX=q_;}
void fragment(){vec3 c_=vC;float ao=mix(.62,1.,smoothstep(-3.,1.5,vL.y));float k_=vQ.x,an=atan(vL.x,vL.z);float fold=.86+.14*sin(an*11.+vL.y*1.4+vR.x*3.)*smoothstep(2.2,.2,vL.y);
   if(k_<.5){c_=vC;if(uW<.5){if(abs(vL.y+.25)<.17)c_=vec3(.09,.05,.03);if(vL.y>2.05)c_=vD;}else if(uW<1.5){float d=vL.x*.9+vL.y-.35;c_=mix(vC,vD,smoothstep(.0,.1,d)*step(vL.y,2.5));if(abs(d-.04)<.09)c_=mix(vD,vec3(.45,.05,.06),.7);fold=.74+.26*pow(.5+.5*sin(d*(5.+vR.y*3.)+vL.x*2.+vR.x),1.5);}else if(uW<2.5){float s1=step(.5,fract(vL.y*1.15+vR.x)),s2=step(.55,fract(an*2.4+s1*.5));c_=vR.y<.6?mix(vC,vD,s1*s2):mix(vC,vD,step(.72,fract(vL.y*.8+vR.x)));if(vL.x*.8+vL.y>1.6&&vR.w<.6)c_=vD;}else if(uW<3.5){float v=.62*smoothstep(-.6,2.4,vL.y);if(vL.z>0.&&abs(vL.x)<v)c_=vec3(.74,.7,.62);if(vL.z>0.&&abs(vL.x)<.13&&vL.y>.4&&vL.y<2.5)c_=vD;if(vL.z>0.&&abs(abs(vL.x)-v)<.07)c_=vC*.55;}else{if(vL.y>2.12)c_=vec3(.8,.77,.7)*(.75+.25*sin(an*26.));else if(vL.z>0.&&abs(vL.x)<.07)c_=vec3(.6,.42,.14);else c_=mix(vC,vD,.55*step(.8,fract(an*3.)));}c_*=fold;}
   else if(k_<1.5)c_=vS;else if(k_<2.5){vec2 f=vec2(vL.x,vL.y-3.85);float fr=smoothstep(.1,.35,vL.z);c_=vS;c_=mix(c_,vS*vec3(1.12,.82,.76),.5*fr*el(vec2(abs(f.x)-.36,f.y+.2),vec2(.2,.17)));c_*=1.-.5*fr*el(vec2(abs(f.x)-.24,f.y-.1),vec2(.17,.1));c_*=1.-.3*fr*el(vec2(abs(f.x)-.13,f.y+.12),vec2(.045,.2));c_*=1.-.22*smoothstep(.3,.62,abs(f.x));vec2 ey=vec2(abs(f.x)-.25,f.y-.08);float bl=step(.985,sin(TIME*1.1+vR.x*9.));c_=mix(c_,vec3(.42,.38,.34),.8*fr*el(ey,vec2(.078,.03))*(1.-bl));c_=mix(c_,vec3(.02,.014,.01),fr*el(ey,vec2(.042,.036)));c_=mix(c_,vS*.3,fr*el(vec2(ey.x,ey.y-.035),vec2(.095,.014)));c_=mix(c_,vH*.8,fr*el(vec2(ey.x*.9,ey.y-.15-.06*vJ+.05*ey.x),vec2(.14,.034)));c_*=1.-.35*fr*el(vec2(abs(f.x)-.07,f.y+.27),vec2(.04,.03));float op=vJ*(.6+.4*abs(sin(TIME*6.+vR.x)));c_=mix(c_,vS*vec3(.78,.42,.38),fr*el(vec2(f.x,f.y+.46),vec2(.17,.045+.09*op)));c_=mix(c_,vec3(.05,.01,.01),fr*el(vec2(f.x,f.y+.47),vec2(.13,.012+.075*op)));if(vR.y<.32){float bd=smoothstep(-.3,-.42,f.y+.12*abs(f.x)*0.)*(1.-el(vec2(f.x,f.y+.46),vec2(.16,.06+.08*op)));c_=mix(c_,vH,.85*fr*bd);}c_=mix(c_,vH,smoothstep(.46,.56,f.y+.12*abs(f.x)));}
   else if(k_<3.5){c_=uW>.5&&uW<1.5&&vL.y<-1.15?vS:uW>1.5&&uW<2.5&&vL.y<-.7?vS:vC*(.88+.12*sin(vL.y*7.));if(uW>2.5&&vL.y<-2.6)c_=vec3(.78,.75,.68);}
   else if(k_<4.5)c_=vS;else if(k_<6.5)c_=vH*(.72+.5*pow(.5+.5*sin(an*34.+vL.y*2.),2.));else c_=uW>1.5&&uW<2.5?vD*(.8+.2*sin(vL.y*30.)):vC*.42;
   ALBEDO=c_*(k_<.5||(k_>2.5&&k_<4.5)?ao:1.);
ROUGHNESS=.88;SPECULAR=.3;}
