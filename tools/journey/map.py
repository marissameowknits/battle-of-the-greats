import json,math,numpy as np,cv2,cairocffi as cairo
T=json.load(open('wa/package/land-50m.json'));sx,sy=T['transform']['scale'];tx,ty=T['transform']['translate'];A=[]
for a in T['arcs']:
    x=y=0;o=[]
    for d in a:x+=d[0];y+=d[1];o.append((x*sx+tx,y*sy+ty))
    A.append(o)
def ring(r):
    o=[]
    for i in r:a=A[i] if i>=0 else A[~i][::-1];o+=a if not o else a[1:]
    z=[o[0]]
    for x,y in o[1:]:
        while x-z[-1][0]>180:x-=360
        while x-z[-1][0]<-180:x+=360
        z.append((x,y))
    k=360*round(sum(a for a,_ in z)/len(z)/360);return [(a-k,b) for a,b in z]
P=[]
for g in T['objects']['land']['geometries']:
    for p in (g['arcs'] if g['type']=='MultiPolygon' else [g['arcs']]):P.append([ring(r) for r in p])
W,H=3072,1536;LO0,LO1=-100,150;mer=lambda la:math.degrees(math.log(math.tan(math.pi/4+math.radians(max(-80,min(80,la)))/2)))
# a gentle projection: longitude straight, latitude a little stretched, so Europe has room
K=W/(LO1-LO0);YT=68;f=lambda la:mer(la)*.82+la*.18
def pt(lo,la):return (lo-LO0)*K,(f(YT)-f(la))*K
def warp(lo,la):
    """Europe is widened, the empty oceans are squeezed"""
    x=lo;c=[(-260,-220),(-180,-140),(-100,-100),(-60,-52),(-20,-22),(-10,-14),(40,64),(70,82),(100,104),(150,150),(180,178),(260,258)];return float(np.interp(x,[a for a,_ in c],[b for _,b in c])),la
def XY(lo,la):
    lo,la=warp(lo,la);c=[(-60,-30),(-35,-19),(0,2),(20,17),(36,31),(60,62),(72,69),(85,75)];la=float(np.interp(la,[a for a,_ in c],[b for _,b in c]));return (lo-LO0)*K,(74-la)*K*1.0+9
if __name__=='__main__':
    rng=np.random.default_rng(4)
    def fb(w,h,s,o=5):
        z=np.zeros((h,w),'f4')
        for i in range(o):q=max(2,int(s*2**i));z+=cv2.resize(rng.random((max(2,q*h//w),q)).astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)/2**i
        z-=z.min();return z/z.max()
    def mask(lw=0,fill=True):
        s=cairo.ImageSurface(cairo.FORMAT_A8,W,H);c=cairo.Context(s);c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
        for p in P:
            for r in p:
                q=[XY(*v) for v in r]
                if max(v[1] for v in r)<-58:continue
                c.move_to(*q[0]);[c.line_to(*v) for v in q[1:]];c.close_path()
        c.set_line_join(cairo.LINE_JOIN_ROUND);c.set_line_width((lw or 1)*1.4)
        c.fill() if fill else c.stroke()
        return np.frombuffer(bytes(s.get_data()),'u1').reshape(H,s.get_stride())[:,:W].astype('f4')/255
    land=mask();line=mask(2.4,False);n=fb(W,H,5);n2=fb(W,H,60,4)
    pap=np.array([214,190,146.])[None,None]*(.80+.26*n+.10*(n2-.5))[...,None]
    sea=np.array([150,158,140.])[None,None]*(.72+.3*n+.08*(n2-.5))[...,None]
    d=cv2.distanceTransform((land<.5).astype('u1'),cv2.DIST_L2,5);wv=np.zeros((H,W),'f4')
    for k in(13,27,42):wv+=np.exp(-((d-k)/1.9)**2)*(.42-.1*(k//13))
    di=cv2.distanceTransform((land>=.5).astype('u1'),cv2.DIST_L2,5);ed=np.exp(-di/24)*.34
    im=pap*(1-ed[...,None])*land[...,None]+sea*(1-.55*wv[...,None])*(1-land[...,None])
    im=im*(1-.78*np.clip(line,0,1)[...,None])+np.array([46,30,18.])*.78*np.clip(line,0,1)[...,None]
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H);c=cairo.Context(s);c.set_source_rgba(.2,.12,.06,.5);c.set_line_width(1.5)
    c.scale(1.5,1.5)
    def mt(lo,la,k=1.):
        x,y=[q/1.5 for q in XY(lo,la)]
        for i in range(5):
            a=x+rng.normal(0,15)*k;b=y+rng.normal(0,7)*k;h=rng.uniform(9,16)*k;c.move_to(a-h*.8,b+h*.6);c.line_to(a,b-h*.6);c.line_to(a+h*.8,b+h*.6);c.move_to(a+h*.1,b-h*.35);c.line_to(a+h*.25,b+h*.35);c.stroke()
    for q in((10,46),(85,31),(92,33),(78,36),(-72,-15),(-70,-30),(43,42),(-105,40),(38,9),(100,28)):mt(*q)
    def dune(lo,la):
        x,y=[q/1.5 for q in XY(lo,la)]
        for i in range(6):a=x+rng.normal(0,40);b=y+rng.normal(0,14);c.arc(a,b,9,math.pi*1.1,math.pi*1.9);c.stroke()
    for q in((0,24),(18,23),(48,21),(28,25),(104,42)):dune(*q)
    def tree(lo,la):
        x,y=[q/1.5 for q in XY(lo,la)]
        for i in range(7):a=x+rng.normal(0,30);b=y+rng.normal(0,11);c.move_to(a,b+6);c.line_to(a,b);c.stroke();c.arc(a,b-4,5,0,6.3);c.stroke()
    for q in((22,0),(-62,-5),(40,61),(90,60),(118,60),(-85,52),(-92,45)):tree(*q)
    # compass
    x,y=[q/1.5 for q in XY(-38,-19)]
    for r in(62,56,20):c.arc(x,y,r,0,6.3);c.stroke()
    for i in range(16):
        a=i/16*2*math.pi;r=78 if i%4==0 else(56 if i%2==0 else 34);w=.16
        c.move_to(x,y);c.line_to(x+math.cos(a-w)*18,y+math.sin(a-w)*18);c.line_to(x+math.cos(a)*r,y+math.sin(a)*r);c.close_path();c.set_source_rgba(.2,.12,.06,.75);c.fill();c.move_to(x,y);c.line_to(x+math.cos(a+w)*18,y+math.sin(a+w)*18);c.line_to(x+math.cos(a)*r,y+math.sin(a)*r);c.close_path();c.set_source_rgba(.2,.12,.06,.5);c.stroke()
    o=np.frombuffer(bytes(s.get_data()),'u1').reshape(H,W,4).astype('f4');al=o[...,3:]/255;im=im*(1-al)+o[...,2::-1]*1
    yy,xx=np.mgrid[0:H,0:W];v=np.minimum(np.minimum(xx,W-xx),np.minimum(yy,H-yy)).astype('f4');im*=(1-.5*np.exp(-(v+30*(n-.5))/34))[...,None]
    cv2.imwrite('map.jpg',np.clip(im,0,255).astype('u1')[...,::-1],[1,80])
