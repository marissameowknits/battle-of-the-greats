"""growing, falling and flying things. sizes are already in game units"""
import sys;from beasts import *;from craft import grid,GOLD,G,STEEL,ST,WOOD,IRON,IR,R0
def ball(r,n=26,m=18,f=None):
    a=np.linspace(0,2*np.pi,n+1);b=np.linspace(0,np.pi,m);P=np.array([[[np.sin(q)*np.cos(p),np.cos(q),np.sin(q)*np.sin(p)] for p in a] for q in b]);d=P.reshape(-1,3);k=r*(1+(f(d) if f else 0*d[:,0]));return (d*k[:,None]).reshape(P.shape)
def leaf(fig,p,d,L,w,col,bone=0,up=(0,1,0),curl=.25,sw=.5,n=7):
    d=np.array(d,float);d/=np.linalg.norm(d);s=np.cross(d,up);s/=np.linalg.norm(s)+1e-9;u=np.cross(s,d);t=np.linspace(0,1,n);P=np.array([[np.array(p)+d*L*q-u*curl*L*q*q+s*w*k*np.sin(np.pi*min(1,q*.93+.07))**.8+u*w*.35*abs(k) for k in(-1,0,1)] for q in t]);c=np.array([[np.array(col)*(.7+.5*q)*(1.25 if k==0 else 1) for k in(-1,0,1)] for q in t]).reshape(-1,3);grid(fig,P,c,(.6,0,0,0),bone,sway=np.repeat(t*sw,3))
def tree():
    fig=Fig(1);bark=(.12,.075,.045)
    def limb(p,d,L,r,k):
        q=[p];dd=np.array(d,float)
        for i in range(4):dd=dd/np.linalg.norm(dd)+R0.normal(0,.16,3)+[0,.05,0];q.append(q[-1]+dd/np.linalg.norm(dd)*L/4)
        fig.tube(q,np.linspace(r,r*.62,5),np.array(bark)*(.8+.4*R0.random()),(.95,0,.0 if k>2 else .1,0),k=12 if k>2 else 6)
        if k<=1:
            for i in range(58):
                e=q[R0.integers(1,5)]+R0.normal(0,.85,3);v=R0.normal(0,1,3)+[0,.2,0];leaf(fig,e,v,R0.uniform(.9,1.6),R0.uniform(.28,.46),np.array([(.05,.16,.025),(.09,.24,.04),(.16,.3,.05),(.03,.11,.03)][R0.integers(4)]),n=4,sw=.8)
            return
        for i in range(3 if k>2 else 3):a=i/3*6.28+R0.uniform(0,1.5);s=R0.uniform(.55,.95);limb(q[4 if i<2 else 3],dd*.8/np.linalg.norm(dd)+np.array([np.cos(a)*s,.25,np.sin(a)*s]),L*R0.uniform(.62,.8),r*.6,k-1)
    limb(np.array([0,-.3,0]),(0.05,1,0),5.6,.78,3)
    for i in range(8):a=i/8*6.28+.3;d=np.array([np.cos(a),0,np.sin(a)]);fig.tube([[0,1.6,0]+d*.4,d*1.1+[0,.35,0],d*R0.uniform(1.9,2.8)+[0,-.2,0]],[.42,.3,.08],bark,(.95,0,0,0),k=7)
    # torn earth round the foot and broken chains on the trunk
    for i in range(16):a=R0.uniform(0,6.28);r=R0.uniform(1.1,2.9);fig.box((np.cos(a)*r,.1,np.sin(a)*r),R0.uniform(.4,1.1,3),(.09,.055,.03),(1,0,0,0),R=ry(a)@rz(R0.uniform(-.6,.6)))
    for i in range(9):
        a=i*.8;c=np.array([np.cos(a)*.86,3.2+.05*i,np.sin(a)*.86]) if i<7 else np.array([.9+.1*(i-6),2.9-.42*(i-6),.55]);g=np.linspace(0,6.28,11)[:-1];u=np.array([-np.sin(a),0,np.cos(a)]);v=np.array([0,1,0]) if i%2 else np.array([np.cos(a),0,np.sin(a)]);fig.tube([c+u*.34*np.cos(q)+v*.2*np.sin(q) for q in g],.065,(.3,.29,.28),(.4,1,0,0),k=5,closed=True)
    return fig,[[I4]]
def flora():
    fig=Fig(1);C=[((.75,.03,.12),(.95,.35,.1)),((.95,.32,.02),(.7,.1,.02)),((.8,.05,.4),(1,.75,.2)),((.9,.6,.05),(.6,.12,.03)),((.5,.04,.35),(.95,.5,.6))]
    def bloom(c,ax,R,col,n=3):
        ax=np.array(ax,float);ax/=np.linalg.norm(ax);s=np.cross(ax,[.3,.2,1.]);s/=np.linalg.norm(s);u=np.cross(ax,s)
        for l in range(n):
            m=13-l*2
            for i in range(m):a=(i+l*.5)/m*6.283;r=s*np.cos(a)+u*np.sin(a);f=l/n;leaf(fig,c+ax*.12*l,r*(1-f*.75)+ax*(.15+f*1.1),R*(1-f*.42),R*.24,np.array(col[0])*(1-f)+np.array(col[1])*f,up=ax,curl=.22-.3*f,sw=.25,n=6)
        fig.lathe([(-.05,0),(0,R*.2),(R*.1,R*.17),(R*.16,0)],c+ax*.3,ax,(.75,.4,.03),(.9,0,0,0),k=12)
        for i in range(16):a=i*2.4;q=R*.18*np.sqrt(i/16);fig.lathe([(0,.0),(.0,.05),(.16,.05),(.2,0)],c+ax*.38+s*q*np.cos(a)+u*q*np.sin(a),ax,(1,.65,.1),(.8,0,0,.15),k=5)
    for i in range(6):
        a=i/6*6.28+R0.uniform(-.3,.3);h=R0.uniform(5.5,10.5) if i else 11.5;b=np.array([np.cos(a)*.8,-.2,np.sin(a)*.7]);t=b+[np.cos(a)*(3.0 if i else .3),h,np.sin(a)*1.7+.7];P=[b,b*.7+t*.3+[-np.cos(a)*.7,.5,0],b*.35+t*.65+[-np.cos(a)*.5,.5,0],t];fig.tube(P,[.24,.2,.16,.12],(.07,.2,.05),(.7,0,.0,0),k=8);bloom(t,(np.cos(a)*.5,.45,1.0),R0.uniform(1.5,2.1) if i else 2.4,C[i%5])
        for q in(.25,.42,.6,.78):v=b+(t-b)*q;a2=R0.uniform(0,6.28);leaf(fig,v,(np.cos(a2),.6,np.sin(a2)),R0.uniform(1.3,2.2),R0.uniform(.3,.5),(.04,.17,.05),curl=.4,sw=.3)
    for i in range(16):a=i/16*6.28;leaf(fig,(np.cos(a)*.6,0,np.sin(a)*.6),(np.cos(a),1.1+R0.uniform(-.4,.7),np.sin(a)),R0.uniform(3,5.2),R0.uniform(.45,.8),np.array((.03,.13,.045))*R0.uniform(.8,1.6),curl=.55,sw=.2,n=10)
    return fig,[[I4]]
def swallow():
    fig=Fig(3);bl=(.018,.03,.095)
    t=np.linspace(0,1,12);r=.42*np.sin(np.pi*np.clip(t*.92+.05,0,1))**.75;a=np.linspace(0,6.283,15);P=np.array([[[-1.1+2.1*q,.0+rr*np.cos(w)*.95+.1*q,rr*np.sin(w)] for w in a] for q,rr in zip(t,r)]);c=np.array([[((.45,.1,.04) if q>.74 else (.6,.5,.38)) if np.cos(w)<-.15 else bl for w in a] for q in t]).reshape(-1,3);grid(fig,P[:,::-1],c.reshape(12,15,3)[:,::-1].reshape(-1,3),(.35,.15,0,0),two=False)
    fig.lathe([(0,.1),(.1,.07),(.24,0)],(.98,.08,0),(1,-.1,0),(.02,.018,.016),(.4,0,0,0),k=8)
    for s in(-1,1):
        fig.lathe([(0,.05),(.03,.04),(.045,0)],(.72,.2,.27*s),(.3,.2,s),(.004,.004,.004),(.08,0,0,0),k=8)
        P=[]
        for i in range(12):
            u=i/11;x=.35+.25*np.sin(u*2.4)-1.25*u**2.2;w=.62*(1-u)**.55+.03;P.append([[x+.2-w*k*(1.35 if k>.5 else 1),.16+.06*(1-k)*k*4*(1-u),s*(.28+2.5*u)] for k in(0,.35,.7,1)])
        grid(fig,np.array(P) if s<0 else np.array(P)[:,::-1],np.array([[np.array(bl)*(1.3 if k<2 else .55)*(1+.35*((i*3)%2)) for k in range(4)] for i in range(12)]).reshape(-1,3),(.35,.15,0,0),1 if s<0 else 2)
        leaf(fig,(-1.0,.0,.06*s),(-1,.05,.22*s),2.0,.12,bl,curl=-.05,sw=.1,n=8);leaf(fig,(-.95,.0,.0),(-1,.0,.1*s),1.1,.16,bl,curl=0,sw=.1)
    N=12;fr=[]
    for k in range(N):
        w=np.sin(k/N*6.283);y=[I4 if 0 else M(np.eye(3),(0,-.12*w,0),(0,0,0))]
        for s in(-1,1):y.append(mul(y[0],M(rx(-s*(.2+.75*w))@ry(s*.18*np.cos(k/N*6.283)),(0,.14,.25*s),(0,.14,.25*s))))
        fr.append(y)
    return fig,fr
def rocks():
    """slabs heaved out of the ground"""
    fig=Fig(1)
    for i in range(24):
        a=R0.uniform(0,6.28);r=R0.uniform(0,1)**.7*4.4;big=1-r/5.2;h=(1.6+7.5*big**1.3)*R0.uniform(.75,1.15);w=.7+1.0*big;c=np.array([np.cos(a)*r,0,np.sin(a)*r*.62]);lean=np.array([np.cos(a)*r*.17+R0.normal(0,.12),1,np.sin(a)*r*.1]);n=R0.integers(5,8);g=np.sort(R0.uniform(0,6.28,n));P=[]
        for y,s in((-1.2,1.15),(h*.45,.92),(h*.82,.6),(h,.18)):j=R0.uniform(.78,1.22,n);P.append([c+lean*y+[np.cos(q)*w*s*k,R0.normal(0,.12)*(y>0),np.sin(q)*w*s*k*.8] for q,k in zip(g,j)])
        P=np.array(P);v=[];f=[];nn=[];cc=[];b0=np.array((.2,.17,.14))*R0.uniform(.65,1.3)
        def tri(x,y,z,k):
            m=np.cross(y-x,z-x);l=np.linalg.norm(m)
            if l<1e-6:return
            m/=l
            if m@((x+y+z)/3-(c+lean*h*.4))<0:y,z=z,y;m=-m
            f.append([len(v),len(v)+1,len(v)+2]);v.extend([x,y,z]);nn.extend([m]*3);cc.extend([b0*k*np.clip(.45+.16*max(0,q[1]),.35,1.15) for q in(x,y,z)])
        for l in range(3):
            for k in range(n):q=(k+1)%n;e=R0.uniform(.8,1.2);tri(P[l,k],P[l,q],P[l+1,q],e);tri(P[l,k],P[l+1,q],P[l+1,k],e*1.05)
        for k in range(1,n-1):tri(P[3,0],P[3,k],P[3,k+1],1.2)
        fig.add(v,f,nn,np.array(cc),None,(.95,0,0,0))
    for i in range(30):a=R0.uniform(0,6.28);r=R0.uniform(2.5,5.6);fig.box((np.cos(a)*r,R0.uniform(-.05,.25),np.sin(a)*r*.7),R0.uniform(.3,1.0,3),np.array((.12,.085,.055))*R0.uniform(.7,1.4),(1,0,0,0),R=ry(a)@rz(R0.uniform(-1,1)))
    return fig,[[I4]]
def plinth():
    fig=Fig(1);mb=(.62,.58,.52);m=(.35,0,0,0);v0=lambda y,s,h:fig.box((0,y,0),(s,h,s),np.array(mb)*R0.uniform(.92,1.05),m,bev=.08)
    v0(-2.7,5.0,.6);v0(-2.2,4.4,.45);v0(2.3,4.4,.4);v0(2.7,5.0,.5);fig.lathe([(-2.0,2.0),(-1.7,2.05),(-1.55,1.85),(1.7,1.72),(1.85,1.95),(2.1,2.0)],(0,0,0),(0,1,0),mb,m,k=40)
    for i in range(20):a=i/20*6.283;fig.tube([[np.cos(a)*1.84,-1.5,np.sin(a)*1.84],[np.cos(a)*1.72,1.65,np.sin(a)*1.72]],.13,np.array(mb)*1.02,m,k=6)
    fig.box((0,-2.7,2.53),(3.0,.42,.08),GOLD,G);fig.box((0,-2.7,-2.53),(3.0,.42,.08),GOLD,G)
    for q in fig.P:n=noise(q[0],1.1);q[3][:]=q[3]*np.where((abs(n)<.045)[:,None],.45,1)*(.9+.2*n[:,None])
    return fig,[[I4]]
def book():
    """a leather book thrown open, pages beating. joints: covers 0 1, page blocks 2-5"""
    fig=Fig(7);le=(.2,.035,.02);pa=(.68,.6,.45)
    for b,s in((0,1),(1,-1)):
        fig.box((1.35*s,-.06,0),(2.6,.12,3.7),le,(.45,0,0,0),bone=b,bev=.03)
        for a in(.12,.5):
            for z in(-1,1):fig.box((1.35*s,-.13,z*(1.75-a*.5)),(2.4-a,.02,.05),GOLD,G,bone=b)
            for x in(-1,1):fig.box((1.35*s+x*(1.2-a*.5),-.13,0),(.05,.02,3.5-a),GOLD,G,bone=b)
        fig.lathe([(0,.0),(0,.34),(.03,.3),(.05,0)],(1.35*s,-.12,0),(0,-1,0),GOLD,G,bone=b,k=20)
        P=np.array([[[s*x,.02+.42*np.sin(min(1,x/2.45*1.1)*np.pi)**.6*(1-.35*x/2.45),z] for z in(-1.65,1.65)] for x in np.linspace(.02,2.45,12)]);grid(fig,P if s<0 else P[:,::-1],pa,(.9,0,0,0),b)
        for z in(-1,1):
            Q=np.array([[[s*x,y*(.42*np.sin(min(1,x/2.45*1.1)*np.pi)**.6*(1-.35*x/2.45)),1.65*z] for y in(0,1)] for x in np.linspace(.02,2.45,12)]);grid(fig,Q,np.array(pa)*.75,(.9,0,0,0),b)
        for r in range(15):x0=.4;fig.box((s*1.25,.05,0),(0,0,0),pa) if 0 else None
    fig.tube([[0,-.1,-1.85],[0,-.1,1.85]],.17,le,(.45,0,0,0),bone=6,k=10,flat=.7);fig.tube([[.05,.3,1.6],[.2,.2,2.3],[.1,-.3,2.9]],.07,(.6,.03,.03),(.6,0,.4,0),bone=6,k=6,flat=.3)
    for i in range(4):
        P=np.array([[[2.35*x,.35*np.sin(x*2.6)*(.6+.2*i),z] for z in np.linspace(-1.55,1.55,24)] for x in np.linspace(0,1,14)]);c=np.array([[(.12,.08,.05) if (.1<x<.9 and abs(z)<.88 and int((z+1)*13)%2 and (int(x*31+i*3+int((z+1)*13)*2)%5)) else pa for z in np.linspace(-1,1,24)] for x in np.linspace(0,1,14)]).reshape(-1,3);grid(fig,P,c,(.9,0,0,0),2+i,sway=np.repeat(np.linspace(0,.5,14),24))
    N=16;fr=[]
    for k in range(N):
        u=k/N*6.283;o=.18+.1*np.sin(u);R=[M(rz(o),(0,0,0),(0,0,0)),M(rz(-o),(0,0,0),(0,0,0))]
        for i in range(4):p=(k/N+i/4)%1;R.append(M(rz(o+.2+(np.pi-2*o-.4)*(p**1.3)),(0,.12,0),(0,0,0)))
        fr.append(R+[I4])
    return fig,fr
def icicle():
    fig=Fig(1)
    for i in range(9):
        a=i*2.4;r=0 if i==0 else R0.uniform(.35,.8);L=7.4 if i==0 else R0.uniform(2.2,4.6);w=.78 if i==0 else R0.uniform(.24,.42);t=np.array([np.cos(a)*r,3.0-(0 if i==0 else R0.uniform(0,.6)),np.sin(a)*r]);d=np.array([np.cos(a)*r*.14,-1,np.sin(a)*r*.14]);g=np.linspace(0,6.283,7)[:-1]+a;v=[];f=[];nn=[];cc=[]
        Q=[[t+d*y+np.array([np.cos(q),0,np.sin(q)])*w*s for q in g] for y,s in((-.5,.35),(0,1),(L*.35,.82),(L*.7,.42),(L,.02))]
        for l in range(4):
            for k in range(6):
                q=(k+1)%6;x,y,z,o=Q[l][k],Q[l][q],Q[l+1][q],Q[l+1][k];m=np.cross(y-x,o-x);m/=np.linalg.norm(m)+1e-9;b=len(v);v+=[x,y,z,o];nn+=[m if m@(x-t-d*L*.3)>0 else -m]*4;ff=[[b,b+1,b+2],[b,b+2,b+3]];f+=ff if m@(x-t-d*L*.3)>0 else [w_[::-1] for w_ in ff];c=np.array((.32,.58,.78))*R0.uniform(.7,1.35);cc+=[c*1.25,c*1.25,c*.85,c*.85]
        fig.add(v,f,nn,np.array(cc),None,(.05,.1,0,.16))
    return fig,[[I4]]
def apple():
    fig=Fig(1);t=np.linspace(0,1,24);from scipy.interpolate import CubicSpline as CS;Q_=np.array([(-1.3,0),(-1.42,.3),(-1.2,.75),(-.6,1.32),(.1,1.56),(.75,1.45),(1.12,1.0),(1.16,.6),(.95,.25),(.8,0)]);P=[tuple(q) for q in CS(np.linspace(0,1,10),Q_)(t)];P=[(a,max(0,b)) for a,b in P];fig.lathe(P,(0,0,0),(0,1,0),(.5,.015,.012),(.16,.0,0,0),k=40)
    q=fig.P[-1];n=noise(q[0]*[1,.12,1],3.);a=np.arctan2(q[0][:,2],q[0][:,0]);k=np.clip(.25+n*.9+.45*np.cos(a+.6),0,1)[:,None];q[3][:]=np.array((.5,.012,.012))*k+np.array((.62,.33,.05))*(1-k);q[0][:,1]+=.05*np.cos(5*a)*(q[0][:,1]<-1)
    fig.tube([[0,.6,0],[.05,1.4,0],[.25,2.0,.05]],[.07,.06,.09],(.12,.06,.03),k=7);leaf(fig,(.1,1.5,0),(1,.5,.35),1.5,.42,(.05,.2,.03),curl=.3,sw=.4,n=9);return fig,[[I4]]
def iron():
    fig=Fig(1);grid(fig,ball(1.5,28,20,lambda d:.02*noise(d,5.))[:, ::-1],IRON,(.42,.85,0,0),two=False);fig.tube([[0,1.4,0],[0,1.75,0]],.32,IRON,IR,k=12);fig.tube([[0,1.7,0],[.12,2.1,0],[.45,2.35,0]],.07,(.4,.3,.18),k=6);fig.lathe([(-.12,0),(0,.13),(.12,0)],(.47,2.4,0),(0,1,0),(1.,.55,.15),(.5,0,0,1.),k=8);return fig,[[I4]]
def lava():
    fig=Fig(1);P=ball(1.75,40,28,lambda d:.26*noise(d,1.4)+.12*noise(d,3.2));q=P.reshape(-1,3);d=q/np.linalg.norm(q,axis=1)[:,None];n=abs(np.minimum(abs(noise(d+.7,2.1)),abs(noise(d-3.7,2.6))) if 0 else np.minimum(abs(noise(d+.7,2.1)),abs(noise(d-3.7,2.6))));h=np.clip(1-n*8,0,1)**1.3;c=np.array((.035,.028,.026))+h[:,None]*np.array((1.,.26,.02));grid(fig,P[:,::-1],c.reshape(P.shape)[:,::-1].reshape(-1,3),(.95,0,0,0),two=False);fig.P[-1][5][:,3]=h.reshape(P.shape[:2])[:,::-1].ravel();return fig,[[I4]]
def arrow():
    """points +x, the game turns it into its flight"""
    fig=Fig(1);fig.tube([[-3.2,0,0],[2.6,0,0]],.075,(.36,.22,.1),k=7);fig.lathe([(2.4,.1),(2.6,.12),(2.75,.3),(3.7,0)],(0,0,0),(1,0,0),STEEL,ST,k=4);fig.tube([[2.2,0,0],[2.62,0,0]],.11,(.5,.36,.2),k=7)
    for i in range(3):a=i/3*6.28+.5;d=np.array([0,np.cos(a),np.sin(a)]);P=np.array([[np.array([x,0,0])+d*h*k for k in(.1,1)] for x,h in((-3.15,.5),(-2.8,.55),(-2.2,.42),(-1.6,.08))]);grid(fig,P,np.array([(.7,.65,.55),(.55,.05,.04)]*4),(.9,0,0,0))
    return fig,[[I4]]
def note():
    fig=Fig(1);g=GOLD;m=(.2,1,0,.25)
    for x in(-1.25,1.25):
        P=ball(1,22,14)*np.array([1.05,.72,.5]);P=P@rz(.45).T+[x-.75,-2.0,0];grid(fig,P[:,::-1],g,m,two=False);fig.tube([[x+.12,-1.8,0],[x+.12,2.6,0]],.15,g,m,k=10)
    for y in(2.35,1.55):fig.box((.12,y+.0,0),(2.75,.5,.32),g,m,R=rz(.1),bev=.05)
    return fig,[[I4]]
if __name__=='__main__':
    J=dict(libtree=(tree,24,18),flora=(flora,24,18),swallow=(swallow,7,5),crack=(rocks,18,13),plinth=(plinth,12,9),book=(book,10,7),icicle=(icicle,14,10),apple=(apple,7,5),ball=(iron,7,5),lava=(lava,7,5),rain=(arrow,9,6),note=(note,9,7));T=[]
    for k in sys.argv[1:] or J:
        fn,w,h=J[k];fig,fr=fn();R=fig.save(OUT+k+'.sup',np.array(fr),1);sheet.w,sheet.h=w,h;V=R[0].copy();sheet.cx=float(V[:,0].min()+V[:,0].max())/2;lo=V[:,1].min();R=(R[0]-[0,min(0,lo)+.3 if lo<-.5 else 0,0],*R[1:])
        try:sheet(f'/tmp/v_{k}.png',R,(0,len(fr)//3),yaw=25,size=(480,360))
        except Exception as e:print(k,e);continue
        T.append(f'/tmp/v_{k}.png')
    import subprocess;subprocess.run(['montage']+T+['-tile','3x','-geometry','640x240','/tmp/v.png'])
