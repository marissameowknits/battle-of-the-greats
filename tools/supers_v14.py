"""1.4: a war galley, painted ships of the line, racing chariots, the night watch, keys and pedestals"""
import sys;import craft,cast,horse;from craft import *;from cast import *;from people import person,put,frames
import rig
def galley(col=(.30,.03,.05),name='egypt'):
    """a low Roman-age warship. joints: hull, oars"""
    NO=11;fig=Fig(1+NO*2);R=np.random.default_rng(3);dk=lambda t:1.25+.9*max(0,.16-t)/.16+.35*max(0,t-.86)/.14
    hull(fig,11.6,1.0,dk,-.3,.9,.3,(.16,.075,.035),12,lambda u:(.5,.32,.08) if .78<u<.86 else((.30,.03,.03) if .5<u<.78 else((.03,.025,.02) if u<.3 else None)))
    grid(fig,[[[x,dk((x+5.8)/11.6)-.2,z*.92] for z in(1,-1)] for x in np.linspace(-5.2,5,16)],np.array(WOOD)*1.4)
    # bronze ram with three blades, painted eyes, curled stern
    for y in(.05,.25,.45):fig.tube([[5.3,y,0],[7.4,y*.6+.12,0]],[.28,.05],(.62,.4,.13),(.3,1,0,0),k=8,flat=.35)
    fig.lathe([(0,.34),(1.1,.2),(1.5,.12)],(5.2,.25,0),(1,0,0),(.62,.4,.13),(.3,1,0,0),k=12)
    for s in(-1,1):
        fig.lathe([(0,.24),(.03,.23),(.05,0)],(4.75,1.0,.62*s),(.35,0,s),(.85,.8,.68),(.5,0,0,0),k=16);fig.lathe([(.04,.11),(.07,.1),(.08,0)],(4.78,1.0,.63*s),(.35,0,s),(.03,.08,.25),(.4,0,0,0),k=12)
        fig.tube([[-5.75+11.6*t+(.9*max(0,t-.8)/.2),dk(t)+.04,s*1.0*np.clip(1-abs(2*t-.86)**3.2/(1.5 if t>.43 else .9),0,1)**.55*.88] for t in np.linspace(0,.995,26)],.05,(.5,.32,.08),k=6)
        for i in range(15):x=-3.9+i*.55;fig.lathe([(0,.33),(.05,.3),(.1,.1),(.17,.08),(.19,0)],(x,1.42,1.03*s),(0,.1,s),[(.4,.03,.03),(.55,.36,.1),(.06,.12,.3)][i%3],(.45,.2,0,0),k=16)
    t=np.linspace(0,1,14);fig.tube(np.stack([-5.8-.9*np.sin(t*2.6)-.0*t,2.0+2.3*t,0*t],1)+np.stack([1.5*t**3,0*t,0*t],1),.2*(1-t*.75),(.5,.32,.08),(.4,.6,0,0),k=8,flat=.5)
    for a in range(5):fig.tube([[-5.6+.25*a,3.6,0],[-5.1+.3*a,4.4-.12*a,.0]],[.07,.02],(.5,.32,.08),(.4,.6,0,0),k=5)
    # tent for the captain
    P=[[[x,dk(.12)+1.25-.35*abs(z)**1.6,z*.85] for z in np.linspace(-1,1,9)] for x in np.linspace(-5.1,-3.6,6)];grid(fig,P,col,(.9,0,0,0),sway=.15*np.ones(54))
    for x in(-5.1,-3.6):
        for z in(-.8,.8):fig.tube([[x,1.2,z],[x,dk(.12)+.95,z]],.03,WOOD,k=5)
    # mast and one wide sail
    fig.tube([[.2,1,0],[.2,7.3,0]],[.12,.06],WOOD,k=8);n,m=17,13;P=[];c=[];sw=[]
    for i in range(n):
        for j in range(m):
            u=i/(n-1)-.5;v=j/(m-1);b=np.cos(u*np.pi)*np.sin(np.pi*(v*.8+.12));P.append([.35+.75*b,6.9-3.9*v,u*4.6*(.94+.06*v)]);sw.append(.25*b);gold=j in(0,1,m-2,m-1) or i in(0,n-1);rays=False;c.append(np.array((.62,.42,.1) if gold or rays else col)*(.8+.3*noise([[u*3,v*3,1]],2.)[0]))
    grid(fig,np.array(P).reshape(n,m,3),np.array(c),(.92,0,0,0),sway=np.array(sw));fig.tube([[.3,6.95,-2.4],[.3,7.0,0],[.3,6.95,2.4]],[.04,.07,.04],WOOD,k=6)
    for z in(-1,1):
        for x in(-3.4,4.2):fig.tube([[.2,7.1,0],[x,dk((x+5.8)/11.6),.75*z]],.012,(.05,.04,.03),k=3,cap=False)
    # helmsman and soldiers as simple shapes behind the shields
    for i in range(7):x=-2.8+i*.95;z=.35*(-1)**i;fig.tube([[x,1.2,z],[x,1.75,z],[x,2.05,z]],[.17,.22,.09],[(.45,.04,.03),(.6,.55,.45)][i%2],(.8,0,0,0),k=8);fig.lathe([(-.14,.0),(-.1,.1),(.03,.13),(.13,.08),(.17,0)],(x,2.2,z),(0,1,0),(.6,.38,.12),(.3,1,0,0),k=10);fig.tube([[x+.2,1.1,z],[x+.25,3.1,z]],.016,WOOD,k=4)
    k=1
    for i in range(NO):
        for s in(-1,1):
            x=-3.6+i*.68;b=1.0;fig.tube([[x,.95,s*b*.9],[x,-.05,s*(b+2.2)]],.03,(.4,.24,.1),bone=k,k=5);fig.tube([[x,.02,s*(b+2.05)],[x,-.35,s*(b+2.9)]],[.04,.11],(.5,.33,.14),bone=k,k=6,flat=.25);k+=1
    N=12;fr=[]
    for q in range(N):
        a=q/N*2*np.pi;h=M(rz(.02*np.sin(a)),(0,.07*np.sin(a-1),0),(0,0,0));F=[h]
        for i in range(NO):
            for s in(-1,1):pv=(-3.6+i*.68,.95,s*.95);F.append(mul(h,M(ry(.42*np.cos(a))@rx(-s*(.14+.16*np.sin(a))),pv,pv)))
        fr.append(F)
    return fig,fr
def man(kind):
    """a two-decker. spain: red crosses on the sails. france: 1805"""
    o_s,o_f=craft.sail,craft.flag
    if kind=='spain':
        def sail2(fig,x,y,w,h,z0,rgb,bul=.35,bone=0,tear=0,n=21,m=17):
            P=[];sw=[];c=[]
            for i in range(n):
                for j in range(m):
                    u=i/(n-1)-.5;t=j/(m-1);b=np.cos(u*np.pi)*np.sin(np.pi*(t*.8+.12));P.append([x+bul*b,y-h*t+(.07*h*(4*u*u) if j==m-1 else 0),u*w*(.88+.12*t)]);sw.append(.25*b);r=w>2.7 and (abs(u*w)<.17*(1+abs(t-.5)) and .12<t<.88 or abs(t-.45)*h<.17*(1+abs(u)) and abs(u*w)<.95);c.append(np.array((.5,.02,.02) if r else (.6,.53,.4))*(.75+.35*noise([[u*3,t*3,x]],2.)[0]))
            grid(fig,np.array(P).reshape(n,m,3),np.array(c),(.92,0,0,0),bone,sway=np.array(sw));fig.tube([[x-.02,y+.03,-w*.5],[x-.02,y+.05,0],[x-.02,y+.03,w*.5]],[.028,.045,.028],WOOD,bone=bone,k=6)
        fl=lambda u,v:(.55,.02,.02) if abs(abs((u-.5)*1.4)-abs(v-.5))<.09 and int(u*40)%6<4 else (.72,.68,.58)
    else:
        def sail2(fig,x,y,w,h,z0,rgb,*a,**k):o_s(fig,x,y,w,h,z0,(.55,.5,.4),*a,**k)
        fl=lambda u,v:(.02,.04,.22) if u<.34 else((.72,.7,.64) if u<.67 else (.45,.02,.02))
    craft.sail=sail2;craft.flag=lambda fig,p,w,h,paint,**k:o_f(fig,p,w,h,fl,**k)
    try:return ship(kind=='spain')
    finally:craft.sail,craft.flag=o_s,o_f
def racer(i):
    """a light racing car and two horses. the driver stands in it later"""
    C=[(.03,.1,.42),(.02,.26,.09),(.45,.03,.025)][i];coats=[(bay,coat((.33,.3,.28),(.14,.12,.12),(.14,.12,.11),(.42,.4,.38))),(coat((.055,.03,.018),(.012,.01,.01),(.02,.015,.012)),)*2,(coat((.36,.16,.05),(.3,.14,.05),(.12,.06,.03)),bay)][i]
    NB=51;fig=Fig(NB);A=gallop(horse.J,off=(0,.14,.36,.52));B_=np.roll(gallop(horse.J,bob=.045),5,axis=0);dx=1.75;frs=[]
    for q,(z,Fr) in enumerate(((-.62,A),(.62,B_))):
        t=Fig(24);b=body(t,horse.build(),6500,coats[q]);hair(t,(.03,.024,.02),n=60);tack(t,b,saddle=False,rein=False,leather=np.array(C)*1.0);t.shell(b,lambda v:.05-abs(v[:,0]-.27+(v[:,1]-1.3)*.1),.03,C,(.7,0,0,0))
        for a in range(7):t.tube([[1.02,2.0,(a-3)*.014],[1.0,2.2,(a-3)*.035],[.92-abs(a-3)*.02,2.44-abs(a-3)*.03,(a-3)*.06]],[.012,.032,.008],C if a%2 else (.7,.62,.5),(.8,0,.5,0),bone=4,k=5,flat=.4)
        for p in t.P:W=np.zeros((len(p[0]),NB));W[:,q*24:q*24+24]=p[6];fig.add(p[0]+[dx,0,z],p[2],p[1],p[3],p[4],p[5],W)
        g=Fr.copy();g[...,3]+=np.array([dx,0,z])-np.einsum('fbij,j->fbi',g[...,:3],np.array([dx,0,z]));frs.append(g)
    cb=48;R0=.5
    fig.tube([[-.5,.56,0],[.4,.6,0],[1.3,.95,0],[2.0,1.42,0]],.045,WOOD,bone=cb,k=8);fig.tube([[2.0,1.45,-.95],[2.02,1.58,-.62],[2.0,1.46,-.3],[2.0,1.46,.3],[2.02,1.58,.62],[2.0,1.45,.95]],.04,GOLD,G,bone=cb,k=8);fig.box((-.72,.6,0),(1.15,.06,1.1),WOOD,bone=cb);fig.tube([[-.62,.52,-.85],[-.62,.52,.85]],.05,(.12,.06,.03),bone=cb,k=8)
    n,m=27,8;v=[];f=[];c=[]
    for a_ in range(n):
        a=(a_/(n-1)-.5)*np.pi*1.1
        for j in range(m):h=j/(m-1);top=.92-.42*max(0,abs(a)-.8)/.93;v.append([-.62+.64*np.cos(a),.62+top*h,.56*np.sin(a)]);c.append(GOLD if j in(0,m-1) or (a_%13==0 and 1<j<6) else C)
    for a_ in range(n-1):
        for j in range(m-1):a=a_*m+j;f+=[[a,a+m,a+m+1],[a,a+m+1,a+1],[a+m+1,a+m,a],[a+1,a+m+1,a]]
    V=np.array(v);nn=(V-[-.62,0,0])*[1,0,1];nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-6;fig.add(V,f,nn,np.array(c),None,(.4,.35,0,0),bone=cb);fig.tube(V.reshape(n,m,3)[:,-1],.03,GOLD,G,bone=cb,k=7)
    for z in(-.62,.62):fig.tube([[.05,1.62,z*.3],[.7,1.55,z*.6],[1.9,1.6,z],[dx+1.25,1.5,z*.95]],.009,LEA,bone=cb,k=4)
    for s in(-1,1):wheel(fig,(-.62,R0,.78*s),R0-.05,cb+(1 if s<0 else 2),GOLD if i!=1 else WOOD,GOLD,8)
    NF=len(A);w=np.zeros((NF,3,3,4))
    for k in range(NF):
        h=M(rz(.012*np.sin(k/NF*4*np.pi)),(0,.015*np.sin(k/NF*4*np.pi),0),(-.62,.5,0));w[k,0]=h
        for s,q in((-1,1),(1,2)):p=(-.62,R0,.78*s);w[k,q]=mul(h,M(rz(-k/NF*2*np.pi*2),p,p))
    return fig,np.concatenate([frs[0],frs[1],w],1)
def watch(night):
    """a guard who marches with a lamp. night: the museum's own men, all in stone gray with brass keys"""
    i='nixo';t=(lambda P,c,W:np.where((W[:,[4,3]].sum(1)<.5)[:,None],np.array((.05,.075,.065))*(1+2.2*c.mean(1)[:,None]),c)) if night else (lambda P,c,W:np.where((W[:,[4,3]].sum(1)<.5)[:,None],np.array((.03,.031,.036))*(1+1.6*c.mean(1)[:,None]),c))
    h,p=person(i,tint=t,drop=(20,21));fig=Fig(27);put(fig,p);hm=helmet(fig,i,4,'fedora') if not night else [];J=h['j']
    if night:
        e=np.array(h['e'],float);c=np.array([0,e[1]+.1,e[2]-1.12]);T=Fig(27);T.lathe([(.35,1.36),(.42,1.42),(.9,1.45),(1.5,1.2),(1.62,1.1),(1.62,0)],c,(0,1,.05),(.03,.05,.045),(.8,0,0,0),k=24);T.lathe([(.42,1.44),(.6,1.46),(.6,1.4)],c,(0,1,.05),GOLD,G,k=24);T.tube([c+[-1.0,.42,1.0],c+[0,.3,1.75],c+[1.0,.42,1.0]],[.1,.42,.1],(.01,.01,.012),(.2,0,0,0),k=8,flat=.22);T.lathe([(0,.26),(.08,.22),(.1,0)],c+[0,.95,1.4],(0,.1,1),GOLD,G,k=12)
        # dark glass over the eyes
        for s in(-1,1):T.box((.4*s,e[1]-.02,e[2]+.42),(.62,.4,.1),(.006,.006,.008),(.08,.3,0,0))
        hm=[(q[0],q[2],q[1],dict(c=q[3],ao=q[4],m=q[5],W=np.eye(27)[np.full(len(q[0]),4)])) for q in T.P]
    put(fig,hm)
    # the lamp hangs from the front hand
    b=10;w=np.array(J['haL'],float)+[0,-1.2,.2];L=Fig(27)
    L.tube([w+[0,.5,0],w+[0,-.6,0]],.07,IRON,IR,bone=b,k=5);L.lathe([(-.6,0),(-.62,.62),(-.75,.66),(-.8,.5)],w,(0,1,0),GOLD if night else IRON,G if night else IR,bone=b,k=12);L.lathe([(-.8,.42),(-1.9,.46)],w,(0,1,0),(1.,.72,.32),(.2,0,0,1.),bone=b,k=12);L.lathe([(-1.9,.6),(-2.05,.62),(-2.1,0)],w,(0,1,0),GOLD if night else IRON,G if night else IR,bone=b,k=12)
    for a in range(4):d=np.array([np.cos(a*np.pi/2+.4),0,np.sin(a*np.pi/2+.4)])*.5;L.tube([w+d+[0,-.78,0],w+d+[0,-1.95,0]],.05,IRON,IR,bone=b,k=4)
    fig.P+=L.P;return fig,frames('legion')
def key():
    fig=Fig(1);t=np.linspace(0,2*np.pi,25)[:-1]
    for a in range(3):d=np.array([np.cos(a*2.094+np.pi/2),np.sin(a*2.094+np.pi/2)])*.62;fig.tube(np.stack([d[0]+.55*np.cos(t),1.7+d[1]+.55*np.sin(t),0*t],1),.17,GOLD,G,k=8,closed=True)
    fig.tube([[0,1.2,0],[0,-2.6,0]],.2,GOLD,G,k=10);fig.lathe([(-.2,.2),(-.1,.36),(.1,.36),(.2,.2)],(0,.75,0),(0,1,0),GOLD,G,k=14)
    for y,w in((-2.4,.95),(-1.9,.7),(-1.4,.95)):fig.box((w/2,y,0),(w,.3,.24),GOLD,G,bev=.04)
    return fig,[[I4]]
def ped():
    """an empty pedestal, tall enough to stand out, low enough to hop on"""
    fig=Fig(1);S=(.62,.58,.5);m=(.55,0,0,0);v=lambda y,h,w,d,b=.06:fig.box((0,y+h/2,0),(w,h,d),np.array(S)*(.9+.2*((y*7)%1)),m,bev=b)
    v(0,.7,9.4,7.4);v(.7,.35,8.9,6.9);v(1.05,3.3,8.2,6.2,.05);v(4.35,.35,8.8,6.8);v(4.7,.5,9.4,7.4)
    fig.box((0,2.7,3.13),(4.2,1.3,.12),(.5,.32,.1),(.3,1,0,0),bev=.03)
    for s in(-1,1):fig.box((s*1.85,2.7,3.2),(.12,.12,.08),(.2,.12,.04),(.3,1,0,0))
    return fig,[[I4]]
J=dict(galley=(galley,2.1,34,24),spain=(lambda:man('spain'),2.1,34,28),france=(lambda:man('france'),2.1,34,28),racer0=(lambda:racer(0),8.2,40,26),racer1=(lambda:racer(1),8.2,40,26),racer2=(lambda:racer(2),8.2,40,26),agent=(lambda:watch(False),1,30,25),watch=(lambda:watch(True),1,30,25),key=(key,1,8,7),ped=(ped,1,12,9))
if __name__=='__main__':
    T=[]
    for k in sys.argv[1:] or J:
        fn,s,w,h=J[k]
        try:
            f,fr=fn();R=f.save(OUT+k+'.sup',np.array(fr),s);sheet.w,sheet.h=w,h;V=R[0];sheet.cx=float(V[:,0].min()+V[:,0].max())/2;sheet(f'/tmp/v_{k}.png',R,(0,len(fr)//3) if len(fr)>1 else (0,),yaw=30,size=(480,360));T.append(f'/tmp/v_{k}.png')
        except Exception:import traceback;traceback.print_exc();print('BAD',k)
    import subprocess;subprocess.run(['montage']+T+['-tile','3x','-geometry','640x240','/tmp/v.png'])
